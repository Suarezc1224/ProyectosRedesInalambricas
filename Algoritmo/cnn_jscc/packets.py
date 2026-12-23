"""Paquetes de tamaño fijo y recepción por identificador, no por orden de llegada."""

from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np
from .config import ModelConfig
from .bitstream import pack_codes, unpack_codes


def payload_format(config):
    """Tipo y elementos por paquete en el canal y en el archivo de intercambio."""
    return (np.uint8, config.payload_bytes) if config.detail else (np.float32, config.latent_dim)


@dataclass(frozen=True)
class Packet:
    packet_id: int
    row: int
    col: int
    payload: np.ndarray


@dataclass(frozen=True)
class PacketBundle:
    image_id: str
    config: ModelConfig
    packets: tuple[Packet, ...]

    @property
    def payload_bytes_per_packet(self):
        return self.config.payload_bytes

    def validate(self, *, complete=False):
        seen = set()
        c = self.config
        dtype, length = payload_format(c)
        if not isinstance(self.image_id, str) or not self.image_id:
            raise ValueError("Se requiere un identificador de imagen.")
        for packet in self.packets:
            for value in (packet.packet_id, packet.row, packet.col):
                if type(value) is not int:
                    raise ValueError("Los identificadores y coordenadas deben ser enteros.")
            if not (0 <= packet.row < c.grid_height and 0 <= packet.col < c.grid_width):
                raise ValueError("Coordenadas fuera de la cuadrícula.")
            if packet.packet_id != packet.row * c.grid_width + packet.col:
                raise ValueError("El identificador del paquete no coincide con su posición.")
            if packet.packet_id in seen:
                raise ValueError("Paquete duplicado.")
            seen.add(packet.packet_id)
            if packet.payload.dtype != dtype or packet.payload.shape != (length,):
                raise ValueError("Tipo o longitud de la carga útil incompatible con el formato.")
            if not np.isfinite(packet.payload).all():
                raise ValueError("La carga útil contiene valores no finitos.")
        if complete and len(seen) != c.packet_count:
            raise ValueError("El emisor debe entregar una cuadrícula completa.")

    def save(self, path: Path):
        """NPZ es un contenedor de intercambio; su tamaño incluye cabeceras propias."""
        self.validate()
        headers = np.asarray([
            (p.packet_id, p.row, p.col) for p in self.packets
        ], dtype=np.uint32).reshape(-1, 3)
        dtype, length = payload_format(self.config)
        payloads = np.asarray([p.payload for p in self.packets], dtype=dtype).reshape(len(self.packets), length)
        np.savez(
            path, headers=headers, payloads=payloads,
            image_id=np.asarray(self.image_id),
            config_json=np.asarray(json.dumps(self.config.to_dict())),
        )

    @classmethod
    def load(cls, path: Path):
        with np.load(path, allow_pickle=False) as data:
            config = ModelConfig(**json.loads(str(data["config_json"].item())))
            image_id = str(data["image_id"].item())
            headers, payloads = data["headers"], data["payloads"]
            if headers.dtype != np.uint32 or headers.ndim != 2 or headers.shape[1] != 3:
                raise ValueError("Cabeceras inválidas: se requieren tres enteros uint32.")
            dtype, length = payload_format(config)
            if payloads.dtype != dtype or payloads.shape != (len(headers), length):
                raise ValueError("Cargas útiles incompatibles con las cabeceras.")
            packets = tuple(
                Packet(int(h[0]), int(h[1]), int(h[2]), z.copy())
                for h, z in zip(headers, payloads)
            )
        bundle = cls(image_id, config, packets)
        bundle.validate()
        return bundle


def packetize(latents: np.ndarray, config: ModelConfig, image_id: str) -> PacketBundle:
    if latents.shape != (config.packet_count, config.latent_dim) or latents.dtype != np.float32:
        raise ValueError("Se espera una matriz float32 de tamaño [N,D].")
    payloads = pack_codes(latents) if config.detail else latents
    bundle = PacketBundle(image_id, config, tuple(
        Packet(i, i // config.grid_width, i % config.grid_width, z.copy())
        for i, z in enumerate(payloads)
    ))
    bundle.validate(complete=True)
    return bundle


def receive(bundle: PacketBundle) -> tuple[np.ndarray, np.ndarray]:
    """Reconstruye la cuadrícula; los ausentes valen cero y tienen máscara cero."""
    bundle.validate()
    c = bundle.config
    dtype, length = payload_format(c)
    payloads = np.zeros((c.packet_count, length), dtype=dtype)
    mask = np.zeros(c.packet_count, dtype=np.float32)
    for packet in bundle.packets:
        payloads[packet.packet_id] = packet.payload
        mask[packet.packet_id] = 1.0
    return (unpack_codes(payloads) if c.detail else payloads), mask
