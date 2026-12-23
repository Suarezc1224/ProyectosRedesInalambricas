"""CNN entrenable: codificación independiente y decodificación espacial con máscara."""

import math
import torch
from torch import nn
from .config import ModelConfig


def split_patches(images: torch.Tensor, config: ModelConfig) -> torch.Tensor:
    """[B,3,H,W] -> [B,N,3,P,P], orden por filas, sin mezclar parches."""
    if images.ndim != 4 or tuple(images.shape[1:]) != (
        3, config.image_height, config.image_width
    ):
        raise ValueError("La imagen debe tener forma [B,3,H,W] según la configuración.")
    p = config.patch_size
    patches = images.unfold(2, p, p).unfold(3, p, p)
    return patches.permute(0, 2, 3, 1, 4, 5).contiguous().reshape(
        images.shape[0], config.packet_count, 3, p, p
    )


class PatchEncoder(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        self.config = config
        self.network = nn.Sequential(
            nn.Conv2d(3, 16, 3, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(16, 32, 3, stride=2, padding=1), nn.ReLU(),
            nn.Flatten(),
            nn.Linear(32 * (config.patch_size // 4) ** 2, config.latent_dim),
        )

    def forward(self, images):
        patches = split_patches(images, self.config)
        b, n, c, p, _ = patches.shape
        z = self.network(patches.reshape(b * n, c, p, p)).reshape(b, n, -1)
        # Potencia media aproximadamente unitaria por paquete; no cuantización.
        return z / torch.sqrt(z.square().mean(dim=-1, keepdim=True) + 1e-8)


class SpatialDecoder(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        self.config = config
        layers = [
            nn.Conv2d(config.latent_dim + 1, 64, 1), nn.ReLU(),
            nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(),
        ]
        stages = int(math.log2(config.patch_size))
        channels = 64
        for stage in range(stages):
            final = stage == stages - 1
            output_channels = 3 if final else max(16, channels // 2)
            layers.append(nn.ConvTranspose2d(channels, output_channels, 4, 2, 1))
            layers.append(nn.Sigmoid() if final else nn.ReLU())
            channels = output_channels
        self.network = nn.Sequential(*layers)

    def forward(self, latents, received_mask):
        c = self.config
        if latents.ndim != 3 or tuple(latents.shape[1:]) != (c.packet_count, c.latent_dim):
            raise ValueError("Latentes incompatibles con la configuración.")
        if tuple(received_mask.shape) != tuple(latents.shape[:2]):
            raise ValueError("La máscara debe tener forma [B,N].")
        if not torch.all((received_mask == 0) | (received_mask == 1)):
            raise ValueError("La máscara de recepción debe ser binaria.")
        b = latents.shape[0]
        mask = received_mask.to(dtype=latents.dtype, device=latents.device)
        # Evita que un latente descartado alcance el decodificador.
        grid = (latents * mask.unsqueeze(-1)).transpose(1, 2).reshape(
            b, c.latent_dim, c.grid_height, c.grid_width
        )
        mask_grid = mask.reshape(b, 1, c.grid_height, c.grid_width)
        return self.network(torch.cat((grid, mask_grid), dim=1))


class CNNJSCC(nn.Module):
    """CNN conjunta con el formato del piloto o la variante cuantizada."""

    def __init__(self, config: ModelConfig):
        super().__init__()
        self.config = config
        if config.detail:
            from .detail import DetailEncoder, DetailDecoder
            self.encoder = DetailEncoder(config)
            self.decoder = DetailDecoder(config)
        else:
            self.encoder = PatchEncoder(config)
            self.decoder = SpatialDecoder(config)

    def forward(self, images, received_mask=None):
        z = self.encoder(images)
        if received_mask is None:
            received_mask = torch.ones(z.shape[:2], device=z.device, dtype=z.dtype)
        return self.decoder(z, received_mask)
