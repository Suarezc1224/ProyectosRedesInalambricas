"""Configuración inicial de ingeniería; pendiente de validación experimental."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class ModelConfig:
    image_height: int = 256
    image_width: int = 256
    patch_size: int = 16
    latent_dim: int = 64
    architecture: str = "pilot"

    def __post_init__(self):
        for name in ("image_height", "image_width", "patch_size", "latent_dim"):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} debe ser un entero positivo.")
        if self.patch_size < 4 or self.patch_size & (self.patch_size - 1):
            raise ValueError("patch_size debe ser una potencia de dos, al menos 4.")
        if self.image_height % self.patch_size or self.image_width % self.patch_size:
            raise ValueError("Las dimensiones de imagen deben ser divisibles por patch_size.")
        if self.architecture not in ("pilot", "detail_v1"):
            raise ValueError("Arquitectura de reconstrucción desconocida.")
        if self.detail and (self.patch_size, self.latent_dim) != (16, 384):
            raise ValueError("detail_v1 requiere parches de 16 y 384 coeficientes.")

    @property
    def detail(self):
        return self.architecture == "detail_v1"

    @property
    def payload_bytes(self):
        return 256 if self.detail else 4 * self.latent_dim

    @property
    def grid_height(self):
        return self.image_height // self.patch_size

    @property
    def grid_width(self):
        return self.image_width // self.patch_size

    @property
    def packet_count(self):
        return self.grid_height * self.grid_width

    def to_dict(self):
        values = asdict(self)
        if not self.detail:  # Respetar la representación de los modelos y NPZ de 1.1 y 1.2.
            del values["architecture"]
        return values

    @classmethod
    def from_json(cls, path: Path):
        return cls(**json.loads(Path(path).read_text(encoding="utf-8-sig")))
