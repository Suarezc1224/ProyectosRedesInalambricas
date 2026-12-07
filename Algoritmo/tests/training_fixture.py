"""Datos artificiales pequeños únicamente para probar el código de entrenamiento."""

import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image


def create_manifest(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    records = []
    for index, split in enumerate(("train", "train", "train", "train", "val", "val", "test")):
        path = directory / f"imagen_{index}.png"
        if split == "test":
            # El entrenamiento debe terminar aunque esta imagen reservada no se pueda decodificar.
            path.write_bytes(b"PRUEBA RESERVADA: NO ABRIR COMO IMAGEN")
        else:
            Image.fromarray(rng.integers(0, 256, (32, 32, 3), dtype=np.uint8)).save(path)
        records.append({"id": str(index), "split": split, "path": path.name,
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest = directory / "manifiesto.json"
    manifest.write_text(json.dumps({"schema_version": 1, "items": records}), encoding="utf-8")
    return manifest
