"""PEC: selección uniforme sin reemplazo y borrado exacto de K paquetes."""

from dataclasses import dataclass
import math
import numpy as np
from .packets import PacketBundle
from .regions import Regions, SCENARIOS


@dataclass(frozen=True)
class ChannelResult:
    received: PacketBundle
    lost_ids: tuple[int, ...]
    target_rate: float
    effective_rate: float
    seed: int


def loss_count(n: int, loss_rate: float) -> int:
    if isinstance(loss_rate, bool) or not math.isfinite(loss_rate) or not 0 <= loss_rate <= 1:
        raise ValueError("La tasa de pérdida debe estar entre 0 y 1.")
    return math.floor(n * loss_rate + 0.5)


def erase_packets(bundle: PacketBundle, loss_rate: float, seed: int, *,
                  scenario: str = "general", regions: Regions | None = None) -> ChannelResult:
    bundle.validate(complete=True)
    n = bundle.config.packet_count
    k = loss_count(n, loss_rate)
    if type(seed) is not int or seed < 0:
        raise ValueError("La semilla debe ser un entero no negativo.")
    if scenario not in SCENARIOS:
        raise ValueError("Escenario desconocido.")
    candidates = n
    if scenario != "general":
        if regions is None:
            raise ValueError("El escenario regional requiere una máscara de etiquetas.")
        if regions.config != bundle.config or len(regions.labels) != n:
            raise ValueError("La cuadrícula de etiquetas no coincide con los paquetes.")
        reason = regions.exclusion(k)
        if reason:
            raise ValueError(reason)
        candidates = [i for i, name in enumerate(regions.labels) if name == scenario]
    rng = np.random.default_rng(seed)
    # IDs ordenados: resultado independiente del orden de llegada al canal.
    lost = tuple(sorted(int(i) for i in rng.choice(candidates, size=k, replace=False)))
    lost_set = set(lost)
    received = PacketBundle(bundle.image_id, bundle.config, tuple(
        p for p in bundle.packets if p.packet_id not in lost_set
    ))
    return ChannelResult(received, lost, float(loss_rate), k / n, seed)
