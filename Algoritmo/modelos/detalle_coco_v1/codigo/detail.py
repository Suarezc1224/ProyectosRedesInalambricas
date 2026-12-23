"""Análisis convolucional por bloques y síntesis residual con máscara explícita."""

import math
import torch
from torch import nn
from torch.nn import functional as F
from .bitstream import BITS


def initial_filters():
    """Base coseno separable y espacio de color YCoCg para iniciar las dos convoluciones."""
    x = torch.arange(4, dtype=torch.float64) + 0.5
    basis = torch.cos(torch.arange(4, dtype=x.dtype)[:, None] * x * math.pi / 4) / math.sqrt(2)
    basis[0] = 0.5
    color = torch.tensor([[0.25, 0.5, 0.25], [0.5, 0., -0.5], [-0.25, 0.5, -0.25]], dtype=x.dtype)
    inverse = torch.linalg.inv(color)
    analysis, synthesis = [], []
    for channel, side in enumerate((4, 2, 2)):
        for y in range(side):
            for x in range(side):
                kernel = torch.outer(basis[y], basis[x])
                analysis.append(color[channel, :, None, None] * kernel / 4)
                synthesis.append(inverse[:, channel, None, None] * kernel * 4)
    return torch.stack(analysis).float(), torch.stack(synthesis).float()


class Quantizer(nn.Module):
    """Más resolución cerca del cero para coeficientes de contraste pequeños."""

    def __init__(self):
        super().__init__()
        # Los tres canales de media local usan una escala lineal.
        ac = torch.ones(1, 24, 1, 1, dtype=torch.bool)
        ac[:, [0, 16, 20]] = False
        half = torch.tensor([(1 << (b - 1)) - 1 for b in BITS], dtype=torch.float32)
        half[0] = 127.5
        self.register_buffer("ac", ac)
        self.register_buffer("levels", half.view(1, -1, 1, 1))
        self.scale = 0.012
        self.bound = math.asinh(0.5 / self.scale)

    def encode(self, z):
        norm = torch.where(self.ac, torch.asinh(z / self.scale) / self.bound, z * 2)
        raw = (norm.clamp(-1, 1) + 1) * self.levels
        # El paso directo siempre emplea índices discretos. La derivada atraviesa el redondeo.
        return raw.round().detach() + (raw - raw.detach())

    def decode(self, codes):
        norm = codes / self.levels - 1
        return torch.where(self.ac, torch.sinh(norm * self.bound) * self.scale, norm * 0.5)


class DetailEncoder(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.quantizer = Quantizer()
        self.register_buffer("basis", initial_filters()[0])
        self.adjustment = nn.Parameter(torch.zeros_like(self.basis))

    def forward(self, images):
        c = self.config
        if images.ndim != 4 or tuple(images.shape[1:]) != (3, c.image_height, c.image_width):
            raise ValueError("Se espera un lote RGB con las dimensiones configuradas.")
        # Núcleo y paso iguales, alineados con el parche. No se cruza ningún borde de paquete.
        features = F.conv2d(images - 0.5, self.basis + 0.01 * self.adjustment, stride=4)
        codes = self.quantizer.encode(features)
        b = len(images)
        return codes.reshape(b, 24, c.grid_height, 4, c.grid_width, 4).permute(
            0, 2, 4, 3, 5, 1).reshape(b, c.packet_count, c.latent_dim)


def interpolate_means(means, mask):
    """Difusión normalizada en bloques ausentes. Sin vecinos queda el valor neutro."""
    if torch.all(mask == 1):
        return means
    available = mask
    for _ in range(5):
        total = F.avg_pool2d(torch.cat((means, available), 1), 5, stride=1, padding=2)
        estimates = total[:, :3] / total[:, 3:].clamp_min(1e-6)
        means = torch.where(mask.bool(), means, estimates)
        available = (total[:, 3:] > 0).to(mask.dtype)
    return means


class DetailDecoder(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.quantizer = Quantizer()
        # Una convolución 1x1 genera los 48 valores RGB para PixelShuffle(4).
        self.synthesis = nn.Conv2d(24, 48, 1, bias=False)
        self.refine = nn.Sequential(
            nn.Conv2d(25, 40, 3, padding=1), nn.LeakyReLU(0.1),
            nn.Conv2d(40, 40, 3, padding=1), nn.LeakyReLU(0.1),
            nn.Conv2d(40, 48, 3, padding=1),
        )
        with torch.no_grad():
            self.synthesis.weight.copy_(initial_filters()[1].reshape(24, 48).T[:, :, None, None])
            self.refine[-1].weight.zero_()
            self.refine[-1].bias.zero_()

    def forward(self, latents, received_mask):
        c = self.config
        if latents.ndim != 3 or tuple(latents.shape[1:]) != (c.packet_count, c.latent_dim):
            raise ValueError("Latentes incompatibles con detail_v1.")
        if tuple(received_mask.shape) != tuple(latents.shape[:2]) or not torch.all(
                (received_mask == 0) | (received_mask == 1)):
            raise ValueError("Máscara de recepción inválida.")
        b = len(latents)
        h, w = c.grid_height, c.grid_width
        mask = received_mask.to(latents).reshape(b, 1, h, w)
        mask = mask.repeat_interleave(4, 2).repeat_interleave(4, 3)
        codes = latents.reshape(b, h, w, 4, 4, 24).permute(0, 5, 1, 3, 2, 4).reshape(b, 24, 4*h, 4*w)
        z = self.quantizer.decode(torch.where(mask.bool(), codes, 0.0)) * mask
        means = interpolate_means(z[:, [0, 16, 20]], mask)
        z = torch.cat((means[:, 0:1], z[:, 1:16], means[:, 1:2], z[:, 17:20], means[:, 2:3], z[:, 21:]), 1)
        residual = self.refine(torch.cat((z, mask), 1))
        rgb = F.pixel_shuffle(self.synthesis(z) + residual, 4)
        return (rgb + 0.5).clamp(0, 1)
