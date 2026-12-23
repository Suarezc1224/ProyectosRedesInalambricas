"""Recuperar solo las anotaciones de COCO-Stuff de la validación local del piloto."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import time
import zipfile

from PIL import Image

from preparar_coco import ROOT, RemoteZip, write_json

URL = "https://calvin-vision.net/wp-content/uploads/data/cocostuffdataset/stuffthingmaps_trainval2017.zip"
PILOT = ROOT / "datos" / "coco_piloto"


def prepare(destination, local_zip=None):
    manifest = json.loads((PILOT / "manifiesto.json").read_text(encoding="utf-8"))
    images = [item for item in manifest["items"] if item["split"] == "val"]
    if not images or any(item["official_split"] != "train2017" for item in images):
        raise ValueError("Se esperaba la validación del piloto procedente de train2017.")
    destination = Path(destination)
    index = destination / "manifiesto.json"
    if index.exists():
        raise FileExistsError(f"Ya existe {index}. Usa otro destino para conservarlo.")
    folder = destination / "mascaras"
    folder.mkdir(parents=True, exist_ok=True)
    items = []
    # El buffer agrupa la lectura de la cabecera y el PNG. ZipFile verifica el CRC.
    source = (open(local_zip, "rb") if local_zip else io.BufferedReader(
        RemoteZip(URL, headers={"User-Agent": "CNN-JSCC-COCO/1.0", "Accept": "*/*"}), 32768))
    with source, zipfile.ZipFile(source) as archive:
        for number, item in enumerate(images, 1):
            rgb = PILOT / item["path"]
            name = f"{int(item['id']):012d}"
            if rgb.stem != name or hashlib.sha256(rgb.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError(f"Imagen distinta del manifiesto del piloto: {rgb}")
            member = f"train2017/{name}.png"
            target = folder / f"{name}.png"
            for attempt in range(3):
                try:
                    data = archive.read(member)
                    break
                except OSError:
                    if attempt == 2:
                        raise
                    time.sleep(2 ** attempt)
            with Image.open(io.BytesIO(data)) as mask, Image.open(rgb) as original:
                if mask.format != "PNG" or mask.mode not in ("P", "L") or mask.size != original.size:
                    raise ValueError(f"Formato o tamaño incorrecto en {member}.")
                if any(181 < value < 255 for _, value in mask.getcolors()):
                    raise ValueError(f"Etiqueta desconocida en {member}.")
            if target.exists():
                if target.read_bytes() != data:
                    raise FileExistsError(f"Se conservará el archivo diferente: {target}")
            else:
                with target.open("xb") as output:
                    output.write(data)
            items.append({"id": item["id"], "split": item["split"], "image": item["path"],
                          "image_sha256": item["sha256"], "member": member,
                          "mask": target.relative_to(destination).as_posix(),
                          "mask_sha256": hashlib.sha256(data).hexdigest()})
            print(f"{number}/{len(images)}  {member}", flush=True)
    write_json(index, {"dataset": "COCO-Stuff 164K", "url": URL, "items": items})
    print(index)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, default=ROOT / "datos" / "coco_regiones")
    parser.add_argument("--zip", type=Path, help="ZIP de mapas de COCO-Stuff ya descargado.")
    args = parser.parse_args()
    prepare(args.destino, args.zip)
