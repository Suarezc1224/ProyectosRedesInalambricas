"""Contratos de la variante de detalle y compatibilidad del piloto."""

from pathlib import Path
import tempfile
import unittest
import numpy as np
import torch

from cnn_jscc.bitstream import BITS, pack_codes, unpack_codes
from cnn_jscc.channel import erase_packets
from cnn_jscc.config import ModelConfig
from cnn_jscc.model import CNNJSCC
from cnn_jscc.packets import PacketBundle, receive
from cnn_jscc.pipeline import encode_image, decode_packets


class DetailTests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(23)
        self.cfg = ModelConfig(32, 48, 16, 384, "detail_v1")
        self.model = CNNJSCC(self.cfg)
        self.image = torch.rand(1, 3, 32, 48)
        self.sent = encode_image(self.model, self.image, "prueba")

    def test_payload_budget_and_bit_order(self):
        self.assertEqual(sum(BITS), 128)
        limit = np.tile((1 << np.asarray(BITS)) - 1, 16)
        rng = np.random.default_rng(2026)
        values = np.vstack((limit, rng.integers(0, limit + 1, (12, 384)))).astype(np.float32)
        packed = pack_codes(values)
        self.assertEqual(packed.shape, (13, 256))
        self.assertTrue((packed[0] == 255).all())
        expected = "".join(format(int(v), f"0{width}b") for v, width in zip(values[1], BITS * 16))
        self.assertEqual(packed[1].tobytes(), int(expected, 2).to_bytes(256, "big"))
        np.testing.assert_array_equal(unpack_codes(packed), values)
        for bad in [-1, 1.5, 256, np.nan]:
            values[0, 0] = bad
            with self.assertRaises(ValueError):
                pack_codes(values)

    def test_locality_and_unchanged_payload_size(self):
        changed = self.image.clone()
        changed[:, :, 16:32, 16:32] = 0
        other = encode_image(self.model, changed, "prueba")
        self.assertEqual([a.packet_id for a,b in zip(self.sent.packets, other.packets)
                          if not np.array_equal(a.payload, b.payload)], [4])
        self.assertEqual(self.sent.payload_bytes_per_packet, ModelConfig().payload_bytes)
        self.assertTrue(all(p.payload.dtype == np.uint8 and p.payload.nbytes == 256
                            for p in self.sent.packets))

    def test_roundtrip_uses_received_packets_only(self):
        with tempfile.TemporaryDirectory() as folder, torch.no_grad():
            for rate, k in [(0, 0), (0.25, 2), (1, 6)]:
                ch = erase_packets(self.sent, rate, 2026)
                self.assertEqual(len(ch.lost_ids), k)
                path = Path(folder) / f"prueba_{k}.npz"
                ch.received.save(path)
                back = PacketBundle.load(path)
                self.assertEqual(back.config, self.cfg)
                reversed_bundle = PacketBundle("otro_id", self.cfg, tuple(reversed(back.packets)))
                output, mask = decode_packets(self.model, reversed_bundle)
                z, _ = receive(back)
                self.assertEqual(np.flatnonzero(mask == 0).tolist(), list(ch.lost_ids))
                self.assertTrue((z[mask == 0] == 0).all())
                ref = self.model(self.image, torch.from_numpy(mask).unsqueeze(0))
                self.assertTrue(torch.equal(output, ref))
                if k == 0:
                    self.assertTrue(torch.equal(output, self.model(self.image)))
                if k == 6:
                    other = self.model(1 - self.image, torch.zeros(1, 6))
                    self.assertTrue(torch.equal(output, other))
                self.assertTrue(torch.isfinite(output).all() and output.min() >= 0 and output.max() <= 1)

    def test_joint_gradient_with_quantization_and_missing_packets(self):
        self.model.train()
        result = self.model(self.image, torch.tensor([[1, 0, 1, 1, 0, 1]]))
        (result - self.image).square().mean().backward()
        for layer in [self.model.encoder.adjustment, self.model.decoder.synthesis.weight,
                      self.model.decoder.refine[-1].weight]:
            self.assertTrue(torch.isfinite(layer.grad).all() and layer.grad.abs().sum() > 0)

    def test_config_and_legacy_compatibility(self):
        self.assertNotIn("architecture", ModelConfig().to_dict())
        self.assertEqual(ModelConfig(**self.cfg.to_dict()), self.cfg)
        with self.assertRaises(ValueError):
            ModelConfig(architecture="detail_v1")
        with self.assertRaises(ValueError):
            ModelConfig(architecture="unknown")
        with self.assertRaises(ValueError):
            decode_packets(CNNJSCC(ModelConfig(32, 48)), self.sent)


if __name__ == "__main__":
    unittest.main(verbosity=2)
