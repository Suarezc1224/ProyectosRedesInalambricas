"""Entregable 1.3. Validación funcional del piloto en la partición interna val."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import PIL
from PIL import Image
import torch

from cnn_jscc.channel import erase_packets
from cnn_jscc.checkpoints import load_checkpoint
from cnn_jscc.config import ModelConfig
from cnn_jscc.packets import receive
from cnn_jscc.pipeline import decode_packets, encode_image, load_image, tensor_to_image
from cnn_jscc.training import read_manifest, write_json

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "datos" / "coco_piloto" / "manifiesto.json"
MODEL_DIR = ROOT / "modelos" / "entregable_1_2"
WEIGHTS = MODEL_DIR / "modelo_entrenado.pt"
# Valores de referencia independientes del cálculo de K que implementa el canal.
CASES = {0: 0, 10: 26, 25: 64, 50: 128, 100: 256}
SEED = 2026


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_pilot():
    summary = json.loads((MODEL_DIR / "resumen_entrenamiento.json").read_text(encoding="utf-8"))
    require(digest(WEIGHTS) == summary["model_sha256"], "Cambió el modelo del piloto.")
    model, metadata = load_checkpoint(WEIGHTS)
    require(digest(MANIFEST) == summary["manifest_sha256"] == metadata["manifest_sha256"],
            "El manifiesto difiere del empleado para entrenar.")
    require(metadata["epoch"] == summary["selected_epoch"] and model.config == ModelConfig(256, 256, 16, 64),
            "Época o configuración incompatible con el piloto.")
    require(metadata["test_used"] is False and summary["test_used"] is False,
            "No se puede confirmar la reserva de test.")
    # read_manifest verifica rutas, duplicados y separación entre particiones.
    items = [item for item in read_manifest(MANIFEST)["items"] if item["split"] == "val"]
    require(len(items) == 64 and all(i["official_split"] == "train2017" for i in items),
            "Se necesitan las 64 imágenes de validación interna.")
    return model, summary, items


def save_example(folder, sent, result, mask):
    sent.save(folder / "emitidos.npz")
    result.received.save(folder / "recibidos_25.npz")
    grid = (mask.reshape(16, 16) * 255).astype(np.uint8)
    Image.fromarray(grid).resize((256, 256), Image.Resampling.NEAREST).save(folder / "mascara_25.png")
    with (folder / "paquetes_25.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "fila", "columna", "y_inicio", "x_inicio", "bytes", "recibido", "sha256_carga"])
        for p in sent.packets:
            writer.writerow([p.packet_id, p.row, p.col, p.row * 16, p.col * 16, p.payload.nbytes,
                             int(mask[p.packet_id]), hashlib.sha256(p.payload.tobytes()).hexdigest()])


def run_case(model, sent, latents, direct, percent, seed, example):
    k = CASES[percent]
    rate = percent / 100
    title = f"COCO {sent.image_id}, {percent} %"
    channel = erase_packets(sent, rate, seed)
    lost = channel.lost_ids
    received = channel.received
    require(len(lost) == len(set(lost)) == k and all(0 <= i < 256 for i in lost)
            and len(received.packets) == 256 - k and channel.effective_rate == k / 256,
            f"{title}: recuento o tasa incorrectos.")
    require(lost == erase_packets(sent, rate, seed).lost_ids, f"{title}: patrón no reproducible.")

    expected = np.ones(256, dtype=np.float32)
    expected[list(lost)] = 0
    grid, mask = receive(received)
    decoded, decoder_mask = decode_packets(model, received)
    require(np.array_equal(mask, expected) and np.array_equal(decoder_mask, expected),
            f"{title}: máscara incompatible con los ID borrados.")
    require(np.array_equal(grid[mask == 1], latents[mask == 1]) and np.all(grid[mask == 0] == 0),
            f"{title}: carga alterada o ausencia sin rellenar.")
    require(tuple(decoded.shape) == (1, 3, 256, 256) and torch.isfinite(decoded).all()
            and decoded.min() >= 0 and decoded.max() <= 1, f"{title}: salida no válida.")

    # Ruta de contraste sin canal ni reensamblaje. A 0 % usa la red completa.
    reference = direct if k == 0 else model.decoder(
        torch.from_numpy(latents).unsqueeze(0), torch.from_numpy(expected).unsqueeze(0))
    delta = (reference - decoded).abs().max().item()
    require(delta == 0, f"{title}: discrepancia con la ruta neuronal de referencia ({delta}).")
    if example:
        tensor_to_image(decoded).save(example / f"salida_{percent}.png")
        if percent == 25:
            save_example(example, sent, channel, mask)
    return {
        "id_coco": sent.image_id, "semilla": seed, "objetivo_pct": percent,
        "tasa_efectiva": channel.effective_rate, "emitidos": len(sent.packets),
        "borrados": len(lost), "recibidos": len(received.packets),
        "bytes_perdidos": len(lost) * sent.payload_bytes_per_packet,
        "error_max_ruta": delta, "min_rgb": decoded.min().item(), "max_rgb": decoded.max().item(),
        "sha256_salida_float32": hashlib.sha256(decoded.numpy().tobytes()).hexdigest(),
        "ids_borrados": " ".join(map(str, lost)), "estado": "OK",
    }


@torch.inference_mode()
def validate(out):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    model, summary, items = load_pilot()
    example_dir = out / "ejemplo"
    example_dir.mkdir()
    rows = []
    for index, item in enumerate(items):
        path = MANIFEST.parent / item["path"]
        require(digest(path) == item["sha256"], f"Imagen modificada: {item['id']}")
        image, x = load_image(path, model)
        # El mismo conjunto de paquetes alimenta las cinco condiciones.
        sent = encode_image(model, x, str(item["id"]))
        sent.validate(complete=True)
        require(all(p.packet_id == i and (p.row, p.col) == divmod(i, 16) and p.payload.nbytes == 256
                    for i, p in enumerate(sent.packets)), f"Paquetización incorrecta: {item['id']}")
        latents = np.stack([p.payload for p in sent.packets])
        direct = model(x)
        example = example_dir if index == 0 else None
        if example:
            image.save(example / "entrada.png")
        for percent in CASES:
            rows.append(run_case(model, sent, latents, direct, percent, SEED + index, example))

    empty_outputs = {r["sha256_salida_float32"] for r in rows if r["objetivo_pct"] == 100}
    require(len(empty_outputs) == 1, "La salida sin paquetes depende de la imagen.")
    require(digest(WEIGHTS) == summary["model_sha256"], "Cambió el archivo de pesos durante la prueba.")
    with (out / "casos.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    write_json(out / "resumen.json", {
        "fecha_utc": datetime.now(timezone.utc).isoformat(), "correcto": True,
        "alcance": "Validación funcional de CNN-JSCC y PEC general. Sin ajuste ni inferencia sobre test.",
        "modelo_sha256": summary["model_sha256"], "epoca": summary["selected_epoch"],
        "manifiesto_sha256": summary["manifest_sha256"], "particion": "val", "imagenes": len(items),
        "configuracion": model.config.to_dict(), "semilla_base_mas_indice_desde_cero": SEED,
        "ejemplo_id": items[0]["id"], "casos_correctos": len(rows),
        "por_condicion": [
            {"objetivo_pct": pct, "tasa_efectiva": k / 256, "borrados": k, "recibidos": 256 - k,
             "casos": sum(r["objetivo_pct"] == pct for r in rows)}
            for pct, k in CASES.items()
        ],
        "max_error_absoluto_ruta": max(r["error_max_ruta"] for r in rows),
        "salidas_distintas_con_perdida_total": len(empty_outputs),
        "entorno": {"python": platform.python_version(), "pytorch": torch.__version__,
                    "numpy": np.__version__, "pillow": PIL.__version__, "so": platform.platform(),
                    "dispositivo": "cpu", "hilos": torch.get_num_threads()},
        "codigo_sha256": {p.relative_to(ROOT).as_posix(): digest(p) for p in
                          [Path(__file__).resolve(), *sorted((ROOT / "cnn_jscc").glob("*.py"))]},
    })
    print(f"{len(rows)} casos correctos en {len(items)} imágenes. Evidencias en {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, help="Directorio nuevo de resultados.")
    args = parser.parse_args()
    out = args.salida or ROOT / "resultados" / "validaciones" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("El destino ya existe. Usa una carpeta nueva para conservar las evidencias.")
    try:
        validate(out)
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        write_json(out / "fallo.json", {"correcto": False, "error": str(exc)})
        parser.exit(1, f"Validación interrumpida: {exc}\n")


if __name__ == "__main__":
    main()
