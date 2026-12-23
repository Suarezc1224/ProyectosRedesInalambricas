"""Crea y verifica un respaldo local portable, sin modificar originales ni Git."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "Codex/backups"
INDEX = "_RESPALDO_MANIFIESTO.json"
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".aws", ".ssh", ".pytest_cache"}
SKIP_NAMES = {"auth.json", "credentials.json", "credentials", "cookies", "cookies.sqlite", "id_rsa", "id_ed25519", ".npmrc", ".pypirc", ".netrc"}
SECRET_MARKER = re.compile(rb"(?m)^-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----\r?$")


def sha_file(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def sensitive(name):
    name = name.lower()
    return (name in SKIP_NAMES or name == ".env" or
            name.startswith(".env.") and name != ".env.example" or
            Path(name).suffix in {".pem", ".key", ".p12", ".pfx"})


def project_files():
    files, excluded = [], []
    for folder, dirs, names in os.walk(ROOT, followlinks=False):
        base = Path(folder)
        for directory in list(dirs):
            path = base / directory
            if directory in SKIP_DIRS or path == DEST or path.is_symlink() or path.is_junction():
                dirs.remove(directory)
                excluded.append(path.relative_to(ROOT).as_posix() + "/")
        dirs.sort()
        for name in sorted(names):
            path = base / name
            if path.is_symlink() or sensitive(name) or path.suffix in {".pyc", ".pyo"}:
                excluded.append(path.relative_to(ROOT).as_posix())
            else:
                files.append(path)
    return files, excluded


def check_secrets(path):
    # Barrera adicional de claves privadas; no sustituye una revisión de secretos.
    with path.open("rb") as stream:
        block = stream.read(8192)
    if SECRET_MARKER.search(block):
        raise ValueError(f"Posible clave privada: no se archiva {path.relative_to(ROOT)}")


def verify_archive(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("ZIP con nombres duplicados")
        manifest = json.loads(archive.read(INDEX))
        listed = {entry["path"] for entry in manifest["files"]}
        if set(names) != listed | {INDEX}:
            raise ValueError("El contenido del ZIP difiere del manifiesto")
        for entry in manifest["files"]:
            relative = Path(entry["path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Ruta insegura en ZIP")
            value = hashlib.sha256()
            with archive.open(entry["path"]) as stream:
                size = 0
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    size += len(block)
                    value.update(block)
            if size != entry["bytes"] or value.hexdigest() != entry["sha256"]:
                raise ValueError(f"Contenido alterado: {entry['path']}")
    return {"correcto": True, "archivos_verificados": len(manifest["files"]),
            "zip_sha256": sha_file(path), "bytes": path.stat().st_size}


def create_archive():
    DEST.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = DEST / f"ProyectosRedesInalambricas_{stamp}.zip"
    files, excluded = project_files()
    manifest = {"schema_version": 1, "created_utc": datetime.now(timezone.utc).isoformat(),
                "scope": "Árbol de trabajo, datos y memoria; sin entorno virtual ni credenciales",
                "excluded": excluded, "git": {"included": False}, "files": []}
    for path in files:
        check_secrets(path)
    with tempfile.TemporaryDirectory(prefix="preparacion_", dir=DEST) as scratch:
        bundle = Path(scratch) / "historial.git.bundle"
        if (ROOT / ".git").exists():
            # No guarda .git/config, credenciales, hooks, índice o reflogs.
            version = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True)
            subprocess.run(["git", "bundle", "create", str(bundle), "--all"], cwd=ROOT, check=True, capture_output=True)
            subprocess.run(["git", "bundle", "verify", str(bundle)], cwd=ROOT, check=True, capture_output=True)
            manifest["git"] = {"included": True, "head": version.stdout.strip(), "path": bundle.name}
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path in files + ([bundle] if bundle.exists() else []):
                relative = path.relative_to(ROOT).as_posix() if path != bundle else bundle.name
                # Hash de los bytes que se escriben; evita diferencias entre lectura y copia.
                value = hashlib.sha256()
                size = 0
                with path.open("rb") as source, archive.open(relative, "w", force_zip64=True) as target:
                    for block in iter(lambda: source.read(1024 * 1024), b""):
                        target.write(block)
                        value.update(block)
                        size += len(block)
                manifest["files"].append({"path": relative, "bytes": size, "sha256": value.hexdigest()})
            archive.writestr(INDEX, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    result = verify_archive(output)
    output.with_suffix(".zip.sha256").write_text(result["zip_sha256"] + "  " + output.name + "\n", encoding="ascii")
    result["archivo"] = str(output.relative_to(ROOT))
    result["git"] = manifest["git"]
    result["exclusiones"] = excluded
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", type=Path, help="Solo verificar un ZIP previamente creado; no extrae")
    args = parser.parse_args()
    try:
        result = verify_archive(args.verificar.resolve()) if args.verificar else create_archive()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        print(json.dumps({"correcto": False, "error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
