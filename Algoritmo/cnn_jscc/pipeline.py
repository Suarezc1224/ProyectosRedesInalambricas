"""Funciones reutilizables para el emisor y el receptor del prototipo."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
import torch
from .model import CNNJSCC
from .packets import PacketBundle, packetize, receive


def load_image(path: Path, model: CNNJSCC) -> tuple[Image.Image, torch.Tensor]:
    """Corrige EXIF y redimensiona a H,W; el original de comparación es el procesado."""
    c = model.config
    with Image.open(path) as opened:
        image = ImageOps.exif_transpose(opened).convert("RGB").resize(
            (c.image_width, c.image_height), Image.Resampling.BICUBIC
        )
    pixels = np.asarray(image, dtype=np.float32) / 255.0
    tensor = torch.from_numpy(pixels.copy()).permute(2, 0, 1).unsqueeze(0)
    return image, tensor


def encode_image(model: CNNJSCC, image: torch.Tensor, image_id: str) -> PacketBundle:
    """Interfaz de inferencia para UNA imagen; float32 en CPU al paquetizar."""
    if image.ndim != 4 or image.shape[0] != 1:
        raise ValueError("El emisor procesa una imagen por llamada.")
    if not torch.isfinite(image).all() or image.min() < 0 or image.max() > 1:
        raise ValueError("La imagen debe contener valores finitos en [0,1].")
    model.eval()
    device = next(model.parameters()).device
    with torch.no_grad():
        latents = model.encoder(image.to(device=device, dtype=torch.float32))
    return packetize(latents[0].cpu().numpy().astype(np.float32), model.config, image_id)


def decode_packets(model: CNNJSCC, bundle: PacketBundle) -> tuple[torch.Tensor, np.ndarray]:
    if model.config != bundle.config:
        raise ValueError("La configuración del receptor no coincide con la del emisor.")
    latents, mask = receive(bundle)
    device = next(model.parameters()).device
    model.eval()
    with torch.no_grad():
        image = model.decoder(
            torch.from_numpy(latents).unsqueeze(0).to(device),
            torch.from_numpy(mask).unsqueeze(0).to(device),
        )
    return image.cpu(), mask


def tensor_to_image(tensor: torch.Tensor) -> Image.Image:
    pixels = tensor[0].detach().cpu().clamp(0, 1).permute(1, 2, 0).numpy()
    return Image.fromarray(np.rint(pixels * 255).astype(np.uint8))
