"""Descarga un subconjunto reproducible de COCO 2017 desde su bucket oficial."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import random
import time
import urllib.request
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parent
BUCKET = "https://s3.amazonaws.com/images.cocodataset.org"
ANNOTATIONS_URL = BUCKET + "/annotations/annotations_trainval2017.zip"


class RemoteZip(io.RawIOBase):
    """Archivo seekable con HTTP Range: lee solo las entradas de metadatos necesarias."""

    def __init__(self, url, headers=None):
        self.url = url
        self.headers = headers or {}
        initial = urllib.request.Request(url, headers={**self.headers, "Range": "bytes=0-0"})
        with urllib.request.urlopen(initial, timeout=60) as r:
            if r.status != 206:
                raise OSError("El servidor no admite HTTP Range. No se descargará el archivo completo.")
            self.size = int(r.headers["Content-Range"].split("/")[-1])
        self.position = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        position = offset if whence == 0 else self.position + offset if whence == 1 else self.size + offset
        if position < 0:
            raise ValueError("Posición negativa.")
        self.position = position
        return position

    def read(self, size=-1):
        size = self.size - self.position if size < 0 else min(size, self.size - self.position)
        if size <= 0:
            return b""
        start = self.position
        request = urllib.request.Request(self.url, headers={**self.headers, "Range": f"bytes={start}-{start + size - 1}"})
        with urllib.request.urlopen(request, timeout=120) as r:
            if r.status != 206 or not r.headers["Content-Range"].startswith(f"bytes {start}-"):
                raise OSError("Respuesta Range incompatible; descarga interrumpida.")
            content = r.read()
        if len(content) != size:
            raise OSError("Descarga incompleta de metadatos.")
        self.position += size
        return content

    def readinto(self, buffer):
        data = self.read(len(buffer))
        buffer[:len(data)] = data
        return len(data)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(destination, train_count=256, val_count=64, test_count=32, seed=2026):
    if min(train_count, val_count, test_count) <= 0 or seed < 0:
        raise ValueError("Los tamaños deben ser positivos y la semilla no negativa.")
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    manifest_path = destination / "manifiesto.json"
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing["selection"] != {"train": train_count, "val": val_count, "test": test_count, "seed": seed}:
            raise ValueError("La carpeta ya contiene otro subconjunto. Utiliza otra carpeta de destino.")
        print(f"Subconjunto existente: {manifest_path}", flush=True)
        return manifest_path
    cache = destination / "fuentes"
    cache.mkdir(exist_ok=True)
    rng = random.Random(seed)
    selections = []
    licenses = {}
    for official_split, counts in (("train2017", (("train", train_count), ("val", val_count))),
                                   ("val2017", (("test", test_count),))):
        index = cache / f"indice_{official_split}.json"
        if index.exists():
            metadata = json.loads(index.read_text(encoding="utf-8"))
        else:
            print(f"Leyendo metadatos oficiales de {official_split} (descarga parcial del ZIP)…", flush=True)
            with zipfile.ZipFile(RemoteZip(ANNOTATIONS_URL)) as archive:
                with archive.open(f"annotations/captions_{official_split}.json") as source:
                    content = json.load(source)
            metadata = {"images": content["images"], "licenses": content["licenses"]}
            del content
            write_json(index, metadata)
        images = sorted(metadata["images"], key=lambda image: image["id"])
        selected = rng.sample(images, sum(count for _, count in counts))
        offset = 0
        for split, count in counts:
            for image in selected[offset:offset + count]:
                selections.append((split, official_split, image))
            offset += count
        licenses.update({str(item["id"]): item for item in metadata["licenses"]})

    def download(selection):
        split, official_split, image = selection
        name = image["file_name"]
        if Path(name).name != name or not name.endswith(".jpg"):
            raise ValueError("Nombre de imagen inesperado en los metadatos.")
        folder = destination / "imagenes" / split
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        url = f"{BUCKET}/{official_split}/{name}"
        for attempt in range(3):
            try:
                if not path.exists():
                    with urllib.request.urlopen(url, timeout=60) as response:
                        payload = response.read()
                    with Image.open(io.BytesIO(payload)) as opened:
                        opened.verify()
                    path.write_bytes(payload)
                with Image.open(path) as opened:
                    opened.verify()
                return {"id": str(image["id"]), "split": split, "official_split": official_split,
                        "path": path.relative_to(destination).as_posix(), "url": url,
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "license_id": image["license"], "flickr_url": image.get("flickr_url", "")}
            except (OSError, ValueError):
                if attempt == 2:
                    raise
                if path.exists():
                    path.unlink()
                time.sleep(0.5)

    records = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i, record in enumerate(pool.map(download, selections), 1):
            records.append(record)
            if i % 16 == 0 or i == len(selections):
                print(f"Imágenes verificadas: {i}/{len(selections)}", flush=True)
    if len({r["id"] for r in records}) != len(records) or len({r["sha256"] for r in records}) != len(records):
        raise ValueError("Se detectaron IDs o archivos duplicados entre particiones.")
    manifest = {
        "schema_version": 1, "dataset": "COCO 2017 - subconjunto piloto",
        "scope": "Entrenamiento piloto; no equivale al entrenamiento sobre COCO completo.",
        "selection": {"train": train_count, "val": val_count, "test": test_count, "seed": seed},
        "partition_rule": "train y val internos: muestra disjunta de train2017; test reservado: muestra de val2017",
        "metadata_url": ANNOTATIONS_URL, "source_documentation": "https://github.com/nightrome/cocostuff",
        "licenses": list(licenses.values()), "items": records,
    }
    write_json(manifest_path, manifest)
    print(f"Manifiesto preparado: {manifest_path}", flush=True)
    return manifest_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=ROOT / "datos" / "coco_piloto")
    parser.add_argument("--entrenamiento", type=int, default=256)
    parser.add_argument("--validacion", type=int, default=64)
    parser.add_argument("--prueba", type=int, default=32)
    parser.add_argument("--semilla", type=int, default=2026)
    args = parser.parse_args()
    prepare(args.salida, args.entrenamiento, args.validacion, args.prueba, args.semilla)
