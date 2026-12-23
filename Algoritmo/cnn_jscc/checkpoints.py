"""Formato de pesos entrenados con configuración y procedencia verificables."""

from pathlib import Path
import pickle
import torch
from .config import ModelConfig
from .model import CNNJSCC


def load_checkpoint(path):
    # weights_only evita la deserialización de objetos Python arbitrarios.
    try:
        value = torch.load(Path(path), map_location="cpu", weights_only=True)
    except (OSError, RuntimeError, ValueError, EOFError, pickle.UnpicklingError) as exc:
        raise ValueError(f"No se pudo leer el modelo: {exc}") from exc
    if not isinstance(value, dict) or value.get("format_version") != 1:
        raise ValueError("El archivo no es un modelo entrenado compatible con el entregable 1.2 o Detalle.")
    if not isinstance(value.get("model_config"), dict) or not isinstance(value.get("training"), dict):
        raise ValueError("El archivo no contiene la configuración y procedencia del modelo.")
    config = ModelConfig(**value["model_config"])
    metadata = value["training"]
    if not metadata.get("completed") or not metadata.get("trained"):
        raise ValueError("El entrenamiento de este archivo está incompleto.")
    model = CNNJSCC(config)
    if "model_state_dict" not in value:
        raise ValueError("Faltan los pesos del modelo.")
    model.load_state_dict(value["model_state_dict"], strict=True)
    if not all(torch.isfinite(parameter).all() for parameter in model.parameters()):
        raise ValueError("Los pesos contienen valores no finitos.")
    return model.eval(), metadata
