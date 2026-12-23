"""Formato detail_v1. Cada bloque de 4 × 4 usa exactamente 128 bits, MSB primero."""

import numpy as np

# Canales de brillo, diferencia rojo-azul y diferencia verde-magenta.
BITS = (8, 7, 6, 5, 7, 6, 5, 4, 6, 5, 4, 4, 5, 4, 4, 4, 8, 5, 5, 4, 8, 5, 5, 4)
_FIELDS = np.repeat(np.arange(len(BITS)), BITS)
_SHIFTS = np.array([i for b in BITS for i in reversed(range(b))], dtype=np.uint8)
_STARTS = np.cumsum((0,) + BITS[:-1])
_LIMITS = np.left_shift(1, np.array(BITS))


def pack_codes(latents):
    """[N,384] índices enteros del cuantizador -> [N,256] bytes reales."""
    fields = latents.reshape(-1, len(BITS))
    if not (np.all(fields >= 0) and np.all(fields < _LIMITS) and np.all(fields == np.floor(fields))):
        raise ValueError("Índices no enteros o fuera del rango asignado en detail_v1.")
    bits = (fields.astype(np.uint8)[:, _FIELDS] >> _SHIFTS) & 1
    return np.packbits(bits, axis=1, bitorder="big").reshape(len(latents), 256)


def unpack_codes(payloads):
    """[N,256] bytes -> [N,384] índices en float32 para la red."""
    bits = np.unpackbits(payloads.reshape(-1, 16), axis=1, bitorder="big")
    codes = np.add.reduceat(bits << _SHIFTS, _STARTS, axis=1, dtype=np.uint8)
    return codes.reshape(len(payloads), 384).astype(np.float32)
