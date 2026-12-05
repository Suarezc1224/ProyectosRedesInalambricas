"""PEC: selección uniforme sin reemplazo y borrado exacto de K paquetes."""

from dataclasses import dataclass
import math
import numpy as np
from .packets import PacketBundle


@dataclass(frozen=True)
class ChannelResult:
    received: PacketBundle
    lost_ids: tuple[int, ...]
    target_rate: float
    effective_rate: float
    seed: int


def erase_packets(bundle: PacketBundle, loss_rate: float, seed: int) -> ChannelResult:
    bundle.validate(complete=True)
    if isinstance(loss_rate, bool) or not math.isfinite(loss_rate) or not 0 <= loss_rate <= 1:
        raise ValueError("La tasa de pérdida debe estar entre 0 y 1.")
    if type(seed) is not int or seed < 0:
        raise ValueError("La semilla debe ser un entero no negativo.")
    n = bundle.config.packet_count
    # Convención explícita: redondeo al entero más próximo, empates hacia arriba.
    k = int(math.floor(n * loss_rate + 0.5))
    rng = np.random.default_rng(seed)
    # IDs ordenados: resultado independiente del orden de llegada al canal.
    lost = tuple(sorted(int(i) for i in rng.choice(n, size=k, replace=False)))
    lost_set = set(lost)
    received = PacketBundle(bundle.image_id, bundle.config, tuple(
        p for p in bundle.packets if p.packet_id not in lost_set
    ))
    return ChannelResult(received, lost, float(loss_rate), k / n, seed)
