"""Ejecuta controles técnicos y guarda evidencia legible y JSON en resultados/."""

import argparse
from datetime import datetime
import io
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, help="Carpeta nueva para el registro y las capturas.")
    args = parser.parse_args()
    destination = args.salida or ROOT / "resultados" / "verificacion" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        destination.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("La carpeta de salida ya existe. Elige una nueva para preservar las evidencias.")
    os.environ["CNN_JSCC_TEST_OUTPUT"] = str(destination.resolve())
    print(f"Registros de pruebas: {destination}")
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    output = stream.getvalue()
    print(output, end="")
    (destination / "pruebas.txt").write_text(output, encoding="utf-8")
    (destination / "pruebas.json").write_text(json.dumps({
        "pruebas_ejecutadas": result.testsRun,
        "fallos": len(result.failures), "errores": len(result.errors),
        "omitidas": len(result.skipped), "correcto": result.wasSuccessful(),
        "alcance": "Controles de componentes, entrenamiento sintético e interfaz para la validación funcional.",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() and result.testsRun > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
