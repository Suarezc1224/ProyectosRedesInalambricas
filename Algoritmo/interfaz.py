"""Entrada de la interfaz de escritorio. También funciona con pythonw.exe."""

from pathlib import Path
import sys
import traceback


def main():
    checking = "--comprobar" in sys.argv
    try:
        from cnn_jscc.gui import main as gui_main
        return gui_main(checking=checking)
    except Exception:
        details = traceback.format_exc()
        from datetime import datetime
        name = datetime.now().strftime("error_inicio_%Y%m%d_%H%M%S_%f.log")
        log = Path(__file__).resolve().parent / "resultados" / "interfaz" / name
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(details, encoding="utf-8")
        if sys.stderr is not None:
            print(details, file=sys.stderr)
        if sys.platform == "win32" and not checking:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                None, f"No se pudo abrir la interfaz.\nConsulta el registro:\n{log}",
                "Prototipo CNN-JSCC", 0x10,
            )
        return 1


if __name__ == "__main__":
    sys.exit(main())
