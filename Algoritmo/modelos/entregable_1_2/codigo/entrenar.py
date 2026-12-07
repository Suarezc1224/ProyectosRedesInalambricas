"""Entregable 1.2: entrenamiento conjunto del codificador y el decodificador."""

import argparse
from datetime import datetime
from pathlib import Path
import sys
from cnn_jscc.config import ModelConfig
from cnn_jscc.training import train

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, default=ROOT / "datos/coco_piloto/manifiesto.json")
    parser.add_argument("--salida", type=Path, default=ROOT / "modelos" / datetime.now().strftime("entrenamiento_%Y%m%d_%H%M%S"))
    parser.add_argument("--config", type=Path, default=ROOT / "configuracion.json")
    parser.add_argument("--epocas-sin-perdidas", type=int, default=10)
    parser.add_argument("--epocas-con-perdidas", type=int, default=20)
    parser.add_argument("--lote", type=int, default=8)
    parser.add_argument("--lr", type=float, default=0.001)
    parser.add_argument("--perdida-maxima", type=float, default=0.3)
    parser.add_argument("--perdida-validacion", type=float, default=0.25)
    parser.add_argument("--semilla", type=int, default=2026)
    parser.add_argument("--hilos", type=int, default=4)
    parser.add_argument("--dispositivo", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    try:
        train(args.datos, args.salida, ModelConfig.from_json(args.config), args.epocas_sin_perdidas,
              args.epocas_con_perdidas, args.lote, args.lr, args.perdida_maxima,
              args.perdida_validacion, args.semilla, args.hilos, args.dispositivo)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        parser.exit(1, f"Error de entrenamiento: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
