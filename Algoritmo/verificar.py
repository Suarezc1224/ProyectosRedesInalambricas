"""Ejecuta controles técnicos y guarda evidencia legible y JSON en resultados/."""

import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def main():
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    output = stream.getvalue()
    print(output, end="")
    destination = ROOT / "resultados" / "verificacion"
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "pruebas.txt").write_text(output, encoding="utf-8")
    (destination / "pruebas.json").write_text(json.dumps({
        "pruebas_ejecutadas": result.testsRun,
        "fallos": len(result.failures), "errores": len(result.errors),
        "omitidas": len(result.skipped), "correcto": result.wasSuccessful(),
        "alcance": "Controles del prototipo 1.1, entrenamiento 1.2 e interfaz; no evaluación experimental final 1.3.",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() and result.testsRun > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
