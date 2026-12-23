"""Validación RGB pareada de dos modelos fijos con los mismos ID y borrados de paquetes."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean

import numpy as np
import torch
from torch.nn import functional as F

from cnn_jscc.channel import erase_packets
from cnn_jscc.checkpoints import load_checkpoint
from cnn_jscc.packets import receive
from cnn_jscc.pipeline import decode_packets, encode_image, load_image, tensor_to_image
from cnn_jscc.training import read_manifest, write_json

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "datos" / "coco_piloto" / "manifiesto.json"
CONDITIONS = {0: 0, 10: 26, 25: 64, 50: 128, 100: 256}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ssim_rgb(x, y):
    """SSIM RGB promediado en canales y ventanas válidas. Rango unitario."""
    kernel = torch.exp(-torch.arange(-5, 6, device=x.device, dtype=x.dtype).square() / (2 * 1.5**2))
    kernel = (kernel / kernel.sum()).reshape(1, 1, 1, 11)
    values = torch.cat([x, y, x*x, y*y, x*y], dim=0).flatten(0, 1).unsqueeze(1)
    moments = F.conv2d(F.conv2d(values, kernel), kernel.transpose(2, 3))
    a, b, aa, bb, ab = moments.chunk(5)
    c1, c2 = 0.01**2, 0.03**2
    luminance = (2*a*b + c1) / (a*a + b*b + c1)
    structure = (2*(ab - a*b) + c2) / ((aa - a*a) + (bb - b*b) + c2)
    return (luminance * structure).mean().item()


def load_verified(directory):
    folder = ROOT / "modelos" / directory
    checkpoint = folder / "modelo_entrenado.pt"
    summary = json.loads((folder / "resumen_entrenamiento.json").read_text(encoding="utf-8"))
    if digest(checkpoint) != summary["model_sha256"] or not summary["completed"]:
        raise ValueError(f"Modelo incompleto o modificado en {folder}.")
    model, info = load_checkpoint(checkpoint)
    if info["test_used"] or digest(MANIFEST) != info["manifest_sha256"]:
        raise ValueError("Procedencia de datos incompatible.")
    return model, {"sha256": summary["model_sha256"], "epoca": info["epoch"],
                   "configuracion": model.config.to_dict()}


def measure(model, bundle, channel, original):
    # La imagen de entrada solo interviene en las métricas y la prueba de equivalencia.
    output, mask = decode_packets(model, channel.received)
    latents, _ = receive(channel.received)
    if (not np.array_equal(np.flatnonzero(mask == 0), channel.lost_ids)
            or np.any(latents[mask == 0] != 0)
            or not all(np.array_equal(p.payload, bundle.packets[p.packet_id].payload)
                       for p in channel.received.packets)):
        raise ValueError("Discrepancia de recepción.")
    if not (output.shape == original.shape and torch.isfinite(output).all()
            and output.min() >= 0 and output.max() <= 1):
        raise ValueError("Salida fuera de rango.")
    if not channel.lost_ids and not torch.equal(output, model(original)):
        raise ValueError("Desacuerdo entre la CNN directa y los paquetes sin pérdida.")
    mse = (original - output).square().mean().item()
    return output, {"mse": mse, "psnr_db": -10 * math.log10(mse) if mse else math.inf,
                    "ssim": ssim_rgb(original, output)}


@torch.inference_mode()
def compare(destination):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    items = [i for i in read_manifest(MANIFEST)["items"] if i["split"] == "val"]
    if len(items) != 64:
        raise ValueError("Se requiere la validación completa del piloto.")
    pilot, pilot_info = load_verified("entregable_1_2")
    detail, detail_info = load_verified("detalle_coco_v1")
    models = {"piloto": pilot, "detalle": detail}
    example = destination / "ejemplo"
    example.mkdir()
    rows = []
    for i, item in enumerate(items):
        source = MANIFEST.parent / item["path"]
        if digest(source) != item["sha256"]:
            raise ValueError(f"Imagen modificada: {item['id']}")
        image, x = load_image(source, pilot)
        if i == 0:
            image.save(example / "entrada.png")
        bundles = {name: encode_image(model, x, item["id"]) for name, model in models.items()}
        if any(len(b.packets) != 256 or any(p.payload.nbytes != 256 for p in b.packets)
               for b in bundles.values()):
            raise ValueError("N o carga útil distinta a la del piloto.")
        for percent, k in CONDITIONS.items():
            seed = 2026 + i
            channels = {name: erase_packets(b, percent/100, seed) for name, b in bundles.items()}
            lost = channels["piloto"].lost_ids
            if (lost != channels["detalle"].lost_ids or len(set(lost)) != k
                    or any(len(ch.received.packets) != 256-k or ch.effective_rate != k/256
                           for ch in channels.values())):
                raise ValueError("Los patrones de pérdida no son comparables.")
            row = {"id_coco": item["id"], "objetivo_pct": percent, "k": k, "tasa_efectiva": k/256,
                   "semilla": seed, "ids_borrados": " ".join(map(str, lost))}
            for name, model in models.items():
                output, metrics = measure(model, bundles[name], channels[name], x)
                row.update({f"{key}_{name}": value for key, value in metrics.items()})
                if i == 0:
                    tensor_to_image(output).save(example / f"{name}_{percent}.png")
            rows.append(row)
        if (i+1) % 16 == 0:
            print(f"{i+1}/{len(items)} imágenes verificadas.", flush=True)
    with (destination / "por_imagen.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    conditions = []
    for pct, k in CONDITIONS.items():
        group = [r for r in rows if r["objetivo_pct"] == pct]
        avg = {key: fmean(r[key] for r in group) for key in group[0]
               if key.startswith(("psnr_db_", "mse_", "ssim_"))}
        conditions.append({"objetivo_pct": pct, "k": k, "tasa_efectiva": k/256, **avg,
                           "reduccion_mse_pct": 100*(1-avg["mse_detalle"]/avg["mse_piloto"]),
                           "mejora_psnr": sum(r["psnr_db_detalle"] > r["psnr_db_piloto"] for r in group),
                           "mejora_ssim": sum(r["ssim_detalle"] > r["ssim_piloto"] for r in group)})
    result = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "particion": "val",
              "imagenes": len(items), "pares": len(rows), "ejemplo": items[0]["id"],
              "manifiesto_sha256": digest(MANIFEST), "piloto": pilot_info, "detalle": detail_info,
              "paquetes_por_imagen": 256, "bytes_por_paquete": 256, "test_usado": False,
              "metricas": "Media por imagen RGB [0,1] antes de exportar a PNG. SSIM gaussiana 11x11, sigma 1,5, sin borde.",
              "condiciones": conditions}
    write_json(destination / "resumen.json", result)
    print(json.dumps(conditions, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    destination = args.salida or ROOT / "resultados" / "comparaciones" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        destination.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("El destino ya existe. Elige una carpeta nueva.")
    compare(destination)
