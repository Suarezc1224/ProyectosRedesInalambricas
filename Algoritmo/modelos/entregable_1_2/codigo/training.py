"""Entrenamiento conjunto en dos etapas, sin utilizar la partición de prueba."""

import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import time

import numpy as np
from PIL import Image, ImageOps, ImageDraw
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader

from .config import ModelConfig
from .model import CNNJSCC


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_manifest(path):
    path = Path(path).resolve()
    content = json.loads(path.read_text(encoding="utf-8"))
    seen_ids, seen_hashes, seen_paths = set(), set(), set()
    for item in content["items"]:
        relative = Path(item["path"])
        file = (path.parent / relative).resolve()
        if relative.is_absolute() or not file.is_relative_to(path.parent):
            raise ValueError("Una ruta del manifiesto sale de la carpeta del conjunto.")
        if item["split"] not in ("train", "val", "test"):
            raise ValueError("Partición desconocida en el manifiesto.")
        if item["id"] in seen_ids or item["sha256"] in seen_hashes or file in seen_paths:
            raise ValueError("Datos duplicados o solapamiento entre particiones.")
        seen_ids.add(item["id"])
        seen_hashes.add(item["sha256"])
        seen_paths.add(file)
    if not all(any(i["split"] == s for i in content["items"]) for s in ("train", "val", "test")):
        raise ValueError("Se requieren particiones train, val y test separadas.")
    return content


class ImageDataset(Dataset):
    def __init__(self, manifest_path, manifest, split, config):
        if split not in ("train", "val"):
            raise ValueError("El entrenamiento no permite cargar la partición de prueba.")
        self.items = [i for i in manifest["items"] if i["split"] == split]
        self.images = []
        for item in self.items:
            path = Path(manifest_path).resolve().parent / item["path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError(f"El archivo cambió respecto al manifiesto: {path.name}")
            with Image.open(path) as opened:
                image = ImageOps.exif_transpose(opened).convert("RGB").resize(
                    (config.image_width, config.image_height), Image.Resampling.BICUBIC)
                array = np.asarray(image, dtype=np.float32) / 255.0
            self.images.append(torch.from_numpy(array.copy()).permute(2, 0, 1))

    def __len__(self):
        return len(self.images)

    def __getitem__(self, index):
        return self.images[index]


def exact_masks(rates, packet_count, generator):
    """Un K exacto por imagen; índices uniformes sin reemplazo, con gradiente intacto."""
    rates = torch.as_tensor(rates, dtype=torch.float32).flatten()
    if not torch.isfinite(rates).all() or (rates < 0).any() or (rates > 1).any():
        raise ValueError("Tasas fuera de [0,1].")
    counts = torch.floor(rates * packet_count + 0.5).to(torch.int64)
    order = torch.rand(len(rates), packet_count, generator=generator).argsort(dim=1)
    mask = torch.ones(len(rates), packet_count)
    selected = torch.arange(packet_count).unsqueeze(0) < counts.unsqueeze(1)
    mask.scatter_(1, order, (~selected).float())
    return mask, counts


def validation(model, dataset, masks, batch_size, device):
    model.eval()
    total = len(dataset)
    scores = []
    with torch.no_grad():
        for mask in masks:
            error = 0.0
            for start in range(0, total, batch_size):
                images = torch.stack(dataset.images[start:start + batch_size]).to(device)
                received = mask[start:start + len(images)].to(device)
                output = model(images, received)
                error += (output - images).square().flatten(1).mean(1).sum().item()
            scores.append(error / total)
    return {"mse_sin_perdidas": scores[0], "mse_con_perdidas": scores[1],
            "criterio_seleccion": (scores[0] + scores[1]) / 2}


def curve_image(history, path):
    """Curva de pérdida MSE; evita añadir dependencias al entorno del prototipo."""
    image = Image.new("RGB", (1000, 540), "white")
    draw = ImageDraw.Draw(image)
    draw.text((62, 20), "Entrenamiento CNN-JSCC | MSE por epoca (menor es mejor)", fill="#20334a")
    left, top, right, bottom = 80, 60, 960, 430
    maximum = max(max(r["train_mse"], r["val_mse_sin_perdidas"], r["val_mse_con_perdidas"]) for r in history) * 1.08
    for i in range(6):
        y = bottom - (bottom - top) * i / 5
        draw.line((left, y, right, y), fill="#e0e6ed")
        draw.text((12, y - 5), f"{maximum * i / 5:.4f}", fill="#52667c")
    colors = [("train_mse", "#087e80", "Entrenamiento"),
              ("val_mse_sin_perdidas", "#285ab6", "Validacion sin perdidas"),
              ("val_mse_con_perdidas", "#cc7134", "Validacion con perdidas")]
    for key, color, name in colors:
        points = [(left + j * (right - left) / max(1, len(history) - 1),
                   bottom - (right - right + r[key]) / maximum * (bottom - top)) for j, r in enumerate(history)]
        if len(points) > 1:
            draw.line(points, fill=color, width=3)
    warmup = sum(r["stage"] == "sin_perdidas" for r in history)
    boundary = left + (warmup - 0.5) / max(1, len(history) - 1) * (right - left)
    draw.line((boundary, top, boundary, bottom), fill="#8a9aab", width=1)
    draw.text((left, bottom + 12), "1", fill="#52667c")
    draw.text((right - 25, bottom + 12), str(len(history)), fill="#52667c")
    for i, (_, color, name) in enumerate(colors):
        x = 80 + i * 300
        draw.line((x, 495, x + 26, 495), fill=color, width=3)
        draw.text((x + 34, 488), name, fill="#20334a")
    image.save(path)


def train(manifest_path, output_dir, config=None, warmup_epochs=10, loss_epochs=20,
          batch_size=8, learning_rate=0.001, max_loss=0.3, validation_loss=0.25,
          seed=2026, threads=4, device="auto", scope="piloto COCO 2017"):
    config = config or ModelConfig()
    if any(type(v) is not int or v <= 0 for v in (warmup_epochs, loss_epochs, batch_size, threads)):
        raise ValueError("Épocas, lote e hilos deben ser enteros positivos.")
    if not math.isfinite(learning_rate) or learning_rate <= 0 or not 0 < max_loss <= 1 or not 0 < validation_loss <= 1:
        raise ValueError("Parámetros de entrenamiento inválidos.")
    if type(seed) is not int or not 0 <= seed <= 2**32 - 1:
        raise ValueError("Semilla inválida.")
    manifest_path, output_dir = Path(manifest_path).resolve(), Path(output_dir).resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError("La carpeta de entrenamiento debe estar vacía para conservar los registros anteriores.")
    manifest = read_manifest(manifest_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device not in ("cpu", "cuda") or device == "cuda" and not torch.cuda.is_available():
        raise ValueError("El dispositivo solicitado no está disponible.")
    # CUDA determinista puede necesitar esta variable antes de inicializar cuBLAS.
    import os
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    started = time.perf_counter()
    print("Verificando y cargando únicamente entrenamiento y validación…", flush=True)
    training_data = ImageDataset(manifest_path, manifest, "train", config)
    validation_data = ImageDataset(manifest_path, manifest, "val", config)
    digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    counts = {s: sum(i["split"] == s for i in manifest["items"]) for s in ("train", "val", "test")}
    settings = {"model_config": config.to_dict(), "manifest": str(manifest_path), "manifest_sha256": digest,
                "data_counts": counts, "warmup_epochs": warmup_epochs, "loss_epochs": loss_epochs,
                "batch_size": batch_size, "learning_rate": learning_rate, "max_loss": max_loss,
                "validation_loss": validation_loss, "seed": seed, "threads": threads,
                "device": device, "scope": scope, "test_used": False,
                "selection": "media de MSE de validación sin pérdidas y con tasa fija; mejor época de la segunda etapa",
                "loss_function": "MSE RGB en [0,1]", "preprocessing": "EXIF, RGB, resize bicúbico, sin aumento",
                "software": {"python": platform.python_version(), "torch": str(torch.__version__),
                             "numpy": np.__version__, "platform": platform.platform()},
                "started_utc": datetime.now(timezone.utc).isoformat()}
    write_json(output_dir / "configuracion_entrenamiento.json", settings)
    write_json(output_dir / "particiones_utilizadas.json", manifest)
    model = CNNJSCC(config).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    generator = torch.Generator().manual_seed(seed + 1)
    shuffle_generator = torch.Generator().manual_seed(seed + 2)
    val_generator = torch.Generator().manual_seed(seed + 3)
    val_mask, _ = exact_masks([validation_loss] * len(validation_data), config.packet_count, val_generator)
    masks = [torch.ones_like(val_mask), val_mask]
    torch.save(val_mask, output_dir / "mascaras_validacion.pt")
    loader = DataLoader(training_data, batch_size=batch_size, shuffle=True, generator=shuffle_generator, num_workers=0)
    initial = validation(model, validation_data, masks, batch_size, device)
    write_json(output_dir / "referencia_sin_entrenar.json", initial)
    initial_state = {name: tensor.detach().cpu().clone() for name, tensor in model.state_dict().items()}
    torch.save(initial_state, output_dir / "pesos_iniciales.pt")
    history, steps = [], 0
    best_warmup, best_score = math.inf, math.inf
    selected_epoch = None
    total_epochs = warmup_epochs + loss_epochs

    def checkpoint(epoch, stage, score, completed=False):
        return {"format_version": 1, "model_config": config.to_dict(),
                "model_state_dict": {k: v.detach().cpu().clone() for k, v in model.state_dict().items()},
                "training": {"trained": True, "completed": completed, "epoch": epoch, "stage": stage,
                             "seed": seed, "steps": steps, "scope": scope, "manifest_sha256": digest,
                             "data_counts": counts, "test_used": False, "validation": score}}

    fields = ["epoch", "stage", "train_mse", "val_mse_sin_perdidas", "val_mse_con_perdidas",
              "selection_score", "mean_lost_packets", "min_lost_packets", "max_lost_packets", "seconds", "learning_rate"]
    with (output_dir / "historial.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for epoch in range(1, total_epochs + 1):
            stage = "sin_perdidas" if epoch <= warmup_epochs else "con_borrados"
            if epoch == warmup_epochs + 1:
                warm = torch.load(output_dir / "modelo_sin_perdidas.pt", map_location=device, weights_only=True)
                model.load_state_dict(warm["model_state_dict"])
                optimizer.load_state_dict(warm["optimizer_state_dict"])
                for group in optimizer.param_groups:
                    group["lr"] = learning_rate / 2
            tick = time.perf_counter()
            model.train()
            total_error, count, losses = 0.0, 0, []
            for images in loader:
                images = images.to(device)
                rates = torch.zeros(len(images)) if stage == "sin_perdidas" else torch.rand(len(images), generator=generator) * max_loss
                mask, discarded = exact_masks(rates, config.packet_count, generator)
                optimizer.zero_grad(set_to_none=True)
                prediction = model(images, mask.to(device))
                loss = nn.functional.mse_loss(prediction, images)
                if not torch.isfinite(loss):
                    raise RuntimeError("Pérdida no finita. Entrenamiento interrumpido.")
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
                optimizer.step()
                total_error += loss.item() * len(images)
                count += len(images)
                losses.extend(discarded.tolist())
                steps += 1
            score = validation(model, validation_data, masks, batch_size, device)
            row = {"epoch": epoch, "stage": stage, "train_mse": total_error / count,
                   "val_mse_sin_perdidas": score["mse_sin_perdidas"], "val_mse_con_perdidas": score["mse_con_perdidas"],
                   "selection_score": score["criterio_seleccion"], "mean_lost_packets": sum(losses) / len(losses),
                   "min_lost_packets": min(losses), "max_lost_packets": max(losses),
                   "seconds": time.perf_counter() - tick, "learning_rate": optimizer.param_groups[0]["lr"]}
            history.append(row)
            writer.writerow(row)
            file.flush()
            state = checkpoint(epoch, stage, score)
            state["optimizer_state_dict"] = optimizer.state_dict()
            torch.save(state, output_dir / "ultimo_estado.pt")
            if stage == "sin_perdidas" and score["mse_sin_perdidas"] < best_warmup:
                best_warmup = score["mse_sin_perdidas"]
                torch.save(state, output_dir / "modelo_sin_perdidas.pt")
            if stage == "con_borrados" and score["criterio_seleccion"] < best_score:
                best_score, selected_epoch = score["criterio_seleccion"], epoch
                state.pop("optimizer_state_dict")
                torch.save(state, output_dir / "modelo_entrenado.pt")
            print(json.dumps({"event": "epoch", "epoch": epoch, "total": total_epochs,
                              "stage": stage, "train_mse": row["train_mse"], "val_score": row["selection_score"]}), flush=True)

    best = torch.load(output_dir / "modelo_entrenado.pt", map_location="cpu", weights_only=True)
    best["training"]["completed"] = True
    torch.save(best, output_dir / "modelo_entrenado.pt")
    for part in ("encoder", "decoder"):
        prefix = part + "."
        torch.save({k[len(prefix):]: v for k, v in best["model_state_dict"].items() if k.startswith(prefix)},
                   output_dir / f"{part}_entrenado.pt")
    final_score = best["training"]["validation"]
    summary = {**settings, "completed": True, "selected_epoch": selected_epoch, "optimizer_steps": steps,
               "duration_seconds": time.perf_counter() - started, "initial_validation": initial,
               "selected_validation": final_score, "relative_mse_improvement": 1 - final_score["criterio_seleccion"] / initial["criterio_seleccion"],
               "model_sha256": hashlib.sha256((output_dir / "modelo_entrenado.pt").read_bytes()).hexdigest(),
               "encoder_changed": any(not torch.equal(initial_state[k], v) for k, v in best["model_state_dict"].items() if k.startswith("encoder.")),
               "decoder_changed": any(not torch.equal(initial_state[k], v) for k, v in best["model_state_dict"].items() if k.startswith("decoder.")),
               "finished_utc": datetime.now(timezone.utc).isoformat(),
               "limitation": "Subconjunto piloto; la pérdida MSE sirve para entrenar y seleccionar, no es la evaluación semántica final."}
    write_json(output_dir / "resumen_entrenamiento.json", summary)
    write_json(output_dir / "historial.json", history)
    curve_image(history, output_dir / "curva_entrenamiento.png")
    print(json.dumps({"event": "complete", "model": str(output_dir / "modelo_entrenado.pt"), "epoch": selected_epoch}), flush=True)
    return summary
