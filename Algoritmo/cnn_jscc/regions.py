"""Etiquetas espaciales del simulador PEC. Nunca se transmiten al receptor."""

from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from .config import ModelConfig

DATA = Path(__file__).resolve().parents[1] / "datos"
PILOT = DATA / "coco_piloto"
REGIONS = DATA / "coco_regiones"
REFERENCE_ID = "257910"
SCENARIOS = ("general", "objeto", "fondo")
CLASSES = ("objeto", "fondo", "mixto", "inválido")
THRESHOLD = 0.75  # Criterio provisional del piloto, sobre el área completa del parche.
COLORS = {"objeto": "#06978a", "fondo": "#3769c9", "mixto": "#ecab34", "inválido": "#788395"}


def catalog():
    index = REGIONS / "manifiesto.json"
    if not index.is_file():
        return {}
    items = json.loads(index.read_text(encoding="utf-8"))["items"]
    return {item["id"]: item for item in items if item["split"] == "val"}


def coco_image(image_id):
    item = catalog().get(str(image_id).lstrip("0"))
    if item is None:
        raise ValueError("ID fuera del catálogo de validación. Revisa preparar_regiones.py.")
    source = PILOT / item["image"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != item["image_sha256"]:
        raise ValueError(f"La foto COCO {image_id} no coincide con su manifiesto.")
    return source


def processed_rgb(source, config):
    with Image.open(source) as image:
        return ImageOps.exif_transpose(image).convert("RGB").resize(
            (config.image_width, config.image_height), Image.Resampling.BICUBIC
        )


@dataclass(frozen=True)
class Regions:
    config: ModelConfig
    path: Path
    digest: str
    coco_id: str | None
    pixels: np.ndarray  # 0 sin etiqueta, 1 objeto, 2 fondo
    labels: tuple[str, ...]  # Orden fila-columna, idéntico a packet_id
    object_counts: tuple[int, ...]
    void_counts: tuple[int, ...]

    @property
    def counts(self):
        return {name: self.labels.count(name) for name in CLASSES}

    @property
    def limit(self):
        return min(self.labels.count("objeto"), self.labels.count("fondo"))

    def exclusion(self, k):
        if k <= self.limit:
            return None
        return (f"Se necesitan {k} paquetes en ambas regiones. Hay {self.labels.count('objeto')} "
                f"de objeto y {self.labels.count('fondo')} de fondo. "
                f"Para comparar, usa como máximo {100 * self.limit / len(self.labels):.2f} % efectivo.")

    def metadata(self, k):
        return {"formato": "COCO-Stuff 164K" if self.coco_id else "PNG binario 0=fondo, 255=objeto",
                "coco_id": self.coco_id, "particion": "val" if self.coco_id else None,
                "mascara": str(self.path), "sha256": self.digest, "remuestreo": "vecino más cercano",
                "umbral_provisional": THRESHOLD, "invalidos": "excluir del muestreo regional si hay píxeles sin etiqueta",
                "paquetes": self.counts, "k_maximo_comun": self.limit, "comparable": k <= self.limit,
                "motivo_exclusion": self.exclusion(k)}

    def segmentation(self, rgb):
        """Superposición para comprobar la alineación de la máscara por píxel."""
        overlay = Image.new("RGB", rgb.size, COLORS["inválido"])
        for code, name in ((1, "objeto"), (2, "fondo")):
            overlay.paste(COLORS[name], (0, 0, *rgb.size), Image.fromarray(self.pixels == code))
        return Image.blend(rgb, overlay, 0.53)

    def grid(self, rgb, lost=()):
        """Colores por paquete y una cruz sobre cada borrado."""
        c = self.config
        scale = max(1, 32 // c.patch_size)
        step = c.patch_size * scale
        size = (c.image_width * scale, c.image_height * scale)
        base = rgb.resize(size, Image.Resampling.BICUBIC)
        overlay = Image.new("RGB", size)
        draw = ImageDraw.Draw(overlay)
        for i, name in enumerate(self.labels):
            x, y = i % c.grid_width * step, i // c.grid_width * step
            draw.rectangle((x, y, x + step - 1, y + step - 1), COLORS[name], outline="#f8fafc")
        result = Image.blend(base, overlay, 0.6)
        draw = ImageDraw.Draw(result)
        for i in lost:
            x, y = i % c.grid_width * step, i // c.grid_width * step
            a, b = step // 4, step - 1 - step // 4
            for color, width in (("#442021", 5), ("#ffffff", 3)):
                draw.line((x + a, y + a, x + b, y + b), fill=color, width=width)
                draw.line((x + a, y + b, x + b, y + a), fill=color, width=width)
        return result


def load_regions(source, config, mask=None):
    """Asocia por contenido la anotación COCO o lee un PNG binario elegido explícitamente."""
    source = Path(source)
    item = None
    if mask is None:
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        item = next((v for v in catalog().values() if v["image_sha256"] == digest), None)
        if item is None:
            return None
        mask = REGIONS / item["mask"]
    mask = Path(mask).resolve()
    data = mask.read_bytes()
    mask_hash = hashlib.sha256(data).hexdigest()
    if item and mask_hash != item["mask_sha256"]:
        raise ValueError("La máscara COCO-Stuff no coincide con el manifiesto.")
    with Image.open(source) as image, Image.open(io.BytesIO(data)) as labels:
        if labels.format != "PNG" or labels.size != image.size:
            raise ValueError("La máscara debe ser un PNG del mismo tamaño que la foto original, antes de aplicar EXIF.")
        if item:
            if labels.mode not in ("P", "L"):
                raise ValueError("Se esperaban índices de COCO-Stuff.")
            ids = np.asarray(labels)
            if np.any((ids > 181) & (ids != 255)):
                raise ValueError("La máscara contiene índices ajenos a COCO-Stuff.")
            codes = np.where(ids == 255, 0, np.where(ids <= 90, 1, 2))
        else:
            # Las máscaras binarias se interpretan por su color, nunca como índices de COCO.
            if labels.mode not in ("1", "L", "RGB", "P", "RGBA"):
                raise ValueError("Se requiere una máscara binaria en blanco y negro.")
            rgba = np.asarray(labels.convert("RGBA"))
            black = (rgba[:, :, :3] == 0).all(axis=2)
            white = (rgba[:, :, :3] == 255).all(axis=2)
            if not np.all((black | white) & (rgba[:, :, 3] == 255)):
                raise ValueError("PNG binario opaco requerido. Blanco puro para objeto y negro puro para fondo.")
            codes = np.where(white, 1, 2)
        indexed = Image.fromarray(codes.astype(np.uint8))
        indexed.getexif()[274] = image.getexif().get(274, 1)
        aligned = ImageOps.exif_transpose(indexed).resize(
            (config.image_width, config.image_height), Image.Resampling.NEAREST)
        pixels = np.asarray(aligned)
    p = config.patch_size
    patches = pixels.reshape(config.grid_height, p, config.grid_width, p)
    objects = (patches == 1).sum(axis=(1, 3)).ravel().tolist()
    void = (patches == 0).sum(axis=(1, 3)).ravel().tolist()
    area = p * p
    classes = tuple("inválido" if v else "objeto" if o >= THRESHOLD * area else
                    "fondo" if area - o >= THRESHOLD * area else "mixto"
                    for o, v in zip(objects, void))
    return Regions(config, mask, mask_hash, item["id"] if item else None, pixels,
                   classes, tuple(objects), tuple(void))
