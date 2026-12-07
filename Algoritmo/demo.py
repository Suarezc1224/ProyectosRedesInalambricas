"""Ejecutar desde Algoritmo: python demo.py --tasa-perdida 0.25 --semilla 2026."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import sys
from datetime import datetime, timezone

import numpy as np
import PIL
from PIL import Image, ImageDraw
import torch

from cnn_jscc import __version__
from cnn_jscc.channel import erase_packets
from cnn_jscc.config import ModelConfig
from cnn_jscc.model import CNNJSCC
from cnn_jscc.packets import PacketBundle, receive
from cnn_jscc.pipeline import decode_packets, encode_image, load_image, tensor_to_image
from cnn_jscc.checkpoints import load_checkpoint

ROOT = Path(__file__).resolve().parent


def write_json(path, content):
    Path(path).write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def synthetic_image(config):
    """Patrón geométrico de prueba; no representa COCO ni resultados experimentales."""
    h, w = config.image_height, config.image_width
    y, x = np.mgrid[0:h, 0:w]
    pixels = np.stack((
        x / max(1, w - 1), y / max(1, h - 1),
        0.25 + 0.5 * ((x // config.patch_size + y // config.patch_size) % 2),
    ), axis=-1)
    image = Image.fromarray(np.rint(pixels * 255).astype(np.uint8))
    draw = ImageDraw.Draw(image)
    draw.rectangle((w // 4, h // 4, 3 * w // 4, 3 * h // 4), fill=(220, 65, 35))
    draw.ellipse((w // 3, h // 3, 2 * w // 3, 2 * h // 3), fill=(245, 225, 65))
    return image


def preview(original, no_loss, with_loss, mask, config, trained=False):
    """Panel de inspección de arquitectura; no es una evaluación de calidad."""
    images = [original, no_loss, with_loss, mask.convert("RGB")]
    status = "CNN entrenada" if trained else "CNN sin entrenar"
    labels = ["Entrada procesada", f"{status}: sin perdidas",
              f"{status}: con perdidas", "Recepcion: blanco=recibido"]
    thumb = (288, 288)
    canvas = Image.new("RGB", (4 * 304 + 16, 360), "white")
    draw = ImageDraw.Draw(canvas)
    heading = "ENTREGABLE 1.2 | Modelo entrenado en subconjunto piloto" if trained else "ENTREGABLE 1.1 | Pesos iniciales SIN ENTRENAR | Prueba de flujo"
    draw.text((16, 10), heading, fill="black")
    for i, (image, label) in enumerate(zip(images, labels)):
        resample = Image.Resampling.NEAREST if i == 3 else Image.Resampling.BICUBIC
        fitted = ImageOps_contain(image, thumb, resample)
        x = 16 + i * 304
        canvas.paste(fitted, (x + (288 - fitted.width) // 2, 40 + (288 - fitted.height) // 2))
        draw.text((x, 338), label, fill="black")
    return canvas


def ImageOps_contain(image, size, resample):
    from PIL import ImageOps
    return ImageOps.contain(image, size, method=resample)


def run(args):
    if args.semilla < 0 or args.semilla > 2**32 - 1:
        raise ValueError("La semilla debe estar entre 0 y 2**32-1.")
    if not np.isfinite(args.tasa_perdida) or not 0 <= args.tasa_perdida <= 1:
        raise ValueError("La tasa de pérdida debe estar entre 0 y 1.")
    checkpoint_path = getattr(args, "checkpoint", None)
    config_path = args.config
    metadata = None
    if checkpoint_path is not None:
        model, metadata = load_checkpoint(checkpoint_path)
        config = model.config
        if config_path is not None and ModelConfig.from_json(config_path) != config:
            raise ValueError("La configuración indicada no coincide con el modelo entrenado.")
    else:
        config = ModelConfig.from_json(config_path or ROOT / "configuracion.json")
        torch.manual_seed(args.semilla)
        model = CNNJSCC(config).cpu().eval()
    out = args.salida.resolve()
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    weights_name = "pesos_utilizados.pt" if metadata else "pesos_iniciales_sin_entrenar.pt"
    torch.save(model.state_dict(), out / weights_name)
    if args.imagen is None:
        source = out / "entrada_sintetica.png"
        synthetic_image(config).save(source)
        source_kind = "patrón geométrico sintético"
    else:
        source = args.imagen.resolve()
        source_kind = "imagen proporcionada por el usuario"
    original, tensor = load_image(source, model)
    original.save(out / "entrada_procesada.png")
    sent = encode_image(model, tensor, source.stem)
    sent.save(out / "paquetes_emitidos.npz")
    # Lee el archivo de intercambio antes del canal y del receptor.
    sent = PacketBundle.load(out / "paquetes_emitidos.npz")
    baseline_tensor, _ = decode_packets(model, sent)
    result = erase_packets(sent, args.tasa_perdida, args.semilla)
    result.received.save(out / "paquetes_recibidos.npz")
    received = PacketBundle.load(out / "paquetes_recibidos.npz")
    output_tensor, mask = decode_packets(model, received)
    no_loss, with_loss = tensor_to_image(baseline_tensor), tensor_to_image(output_tensor)
    no_loss.save(out / "reconstruccion_sin_perdidas.png")
    with_loss.save(out / "reconstruccion_con_perdidas.png")
    grid_mask = (mask.reshape(config.grid_height, config.grid_width) * 255).astype(np.uint8)
    mask_image = Image.fromarray(grid_mask).resize(
        (config.image_width, config.image_height), Image.Resampling.NEAREST
    )
    mask_image.save(out / "mascara_recepcion.png")
    preview(original, no_loss, with_loss, mask_image, config, trained=metadata is not None).save(out / "vista_general.png")
    write_json(out / "configuracion_utilizada.json", config.to_dict())
    write_json(out / "mascara_recepcion.json", mask.astype(int).reshape(
        config.grid_height, config.grid_width).tolist())
    received_latents, _ = receive(received)
    lost = set(result.lost_ids)
    with (out / "trazabilidad_paquetes.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["image_id", "packet_id", "fila", "columna", "y_inicio", "x_inicio",
                         "alto_parche", "ancho_parche", "payload_bytes", "recibido", "sha256_payload"])
        for packet in sent.packets:
            writer.writerow([
                sent.image_id, packet.packet_id, packet.row, packet.col,
                packet.row * config.patch_size, packet.col * config.patch_size,
                config.patch_size, config.patch_size, packet.payload.nbytes,
                int(packet.packet_id not in lost), hashlib.sha256(packet.payload.tobytes()).hexdigest(),
            ])
    unchanged = all(np.array_equal(received_latents[p.packet_id], p.payload)
                    for p in sent.packets if p.packet_id not in lost)
    zero_missing = bool(np.all(received_latents[list(result.lost_ids)] == 0))
    pbytes = sent.payload_bytes_per_packet
    checks = {
        "paquetes_recibidos_sin_modificar": unchanged,
        "posiciones_ausentes_completadas_con_ceros": zero_missing,
        "numero_exacto_de_borrados": len(lost) == config.packet_count - len(received.packets),
        "mascara_coincide_con_borrados": set(np.flatnonzero(mask == 0).tolist()) == lost,
        "salida_forma_correcta": list(output_tensor.shape) == [1, 3, config.image_height, config.image_width],
        "salida_finita_en_rango": bool(torch.isfinite(output_tensor).all()
                                        and output_tensor.min() >= 0 and output_tensor.max() <= 1),
    }
    report = {
        "entregable": "1.2 - Inferencia con modelo entrenado" if metadata else "1.1 - Prototipo del sistema de transmisión y reconstrucción",
        "version_prototipo": __version__,
        "estado_modelo": f"MODELO ENTRENADO; {metadata['scope']}" if metadata else "PESOS INICIALES SIN ENTRENAR; salida ilustrativa del flujo",
        "entrenamiento_realizado": metadata is not None,
        "checkpoint": str(checkpoint_path.resolve()) if checkpoint_path else None,
        "checkpoint_sha256": hashlib.sha256(checkpoint_path.read_bytes()).hexdigest() if checkpoint_path else None,
        "training_metadata": metadata,
        "fecha_ejecucion_utc": datetime.now(timezone.utc).isoformat(),
        "imagen_origen": str(source), "tipo_entrada": source_kind,
        "sha256_entrada": hashlib.sha256(source.read_bytes()).hexdigest(),
        "semilla_modelo": metadata["seed"] if metadata else args.semilla, "semilla_canal": args.semilla,
        "escenario": "general: selección uniforme sin reemplazo sobre todos los paquetes",
        "configuracion": config.to_dict(),
        "total_paquetes": config.packet_count,
        "paquetes_recibidos": len(received.packets), "paquetes_borrados": len(lost),
        "indices_borrados": list(result.lost_ids),
        "tasa_objetivo": result.target_rate, "tasa_efectiva": result.effective_rate,
        "redondeo_K": "floor(N * p + 0.5), empates hacia arriba",
        "formato_payload": "float32, D valores por paquete, sin cuantización adicional",
        "payload_bytes_por_paquete": pbytes,
        "payload_bits_por_paquete": pbytes * 8,
        "payload_bytes_emitidos": config.packet_count * pbytes,
        "payload_bytes_perdidos": len(lost) * pbytes,
        "metadatos_logicos_bytes_por_paquete": 12,
        "metadatos_logicos": "packet_id, fila y columna: tres uint32; configuración e image_id por imagen",
        "archivo_emitido_bytes": (out / "paquetes_emitidos.npz").stat().st_size,
        "nota_tamano": "NPZ incluye estructura del contenedor; no se afirma una tasa de compresión de red.",
        "parametros_entrenables": sum(p.numel() for p in model.parameters()),
        "verificaciones": checks,
        "entorno": {"python": sys.version, "torch": torch.__version__, "numpy": np.__version__,
                    "pillow": PIL.__version__, "plataforma": platform.platform(), "dispositivo": "cpu"},
        "limite": "Modelo piloto; esta ejecución no es una evaluación semántica final." if metadata else "No son resultados de calidad visual ni de conservación semántica; requiere entrenamiento (1.2).",
    }
    write_json(out / "registro_ejecucion.json", report)
    if not all(checks.values()):
        raise RuntimeError("Una verificación del flujo falló; revisar registro_ejecucion.json.")
    print("CNN ejecutada con modelo ENTRENADO." if metadata else "Prototipo 1.1 ejecutado: CNN con pesos iniciales SIN ENTRENAR.")
    print(f"Paquetes: {config.packet_count}; recibidos: {len(received.packets)}; borrados: {len(lost)}.")
    print(f"Tasa objetivo: {args.tasa_perdida:.4f}; efectiva: {result.effective_rate:.4f}.")
    print(f"Verificaciones del flujo: {sum(checks.values())}/{len(checks)} correctas.")
    print(f"Resultados: {out}")


def main():
    parser = argparse.ArgumentParser(description="Prototipo CNN-JSCC con PEC; pesos iniciales sin entrenar.")
    parser.add_argument("--imagen", type=Path, help="Imagen RGB. Si se omite, se genera un patrón de prueba.")
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--checkpoint", type=Path, help="Modelo entrenado del entregable 1.2; incluye su configuración.")
    parser.add_argument("--tasa-perdida", type=float, default=0.25)
    parser.add_argument("--semilla", type=int, default=2026)
    parser.add_argument("--salida", type=Path, default=ROOT / "resultados" / "demo")
    args = parser.parse_args()
    try:
        run(args)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
