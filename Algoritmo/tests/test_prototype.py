import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

from cnn_jscc.config import ModelConfig
from cnn_jscc.model import CNNJSCC, split_patches
from cnn_jscc.packets import Packet, PacketBundle, packetize, receive
from cnn_jscc.channel import erase_packets
from cnn_jscc.pipeline import encode_image, decode_packets


class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def setUp(self):
        torch.manual_seed(123)
        self.config = ModelConfig(image_height=32, image_width=32, patch_size=8, latent_dim=8)
        self.model = CNNJSCC(self.config).eval()
        self.image = torch.rand(1, 3, 32, 32)
        self.bundle = encode_image(self.model, self.image, "prueba")

    def test_patch_coordinates_follow_row_major_order(self):
        image = torch.zeros_like(self.image)
        for i in range(16):
            row, col = divmod(i, 4)
            image[:, :, row * 8:(row + 1) * 8, col * 8:(col + 1) * 8] = i
        patches = split_patches(image, self.config)
        for i in range(16):
            self.assertTrue(torch.all(patches[0, i] == i))

    def test_changing_one_patch_does_not_change_other_encoded_packets(self):
        changed = self.image.clone()
        changed[:, :, 8:16, 16:24] = 0  # fila 1, columna 2 -> paquete 6
        other = encode_image(self.model, changed, "prueba")
        changed_ids = [i for i, (a, b) in enumerate(zip(self.bundle.packets, other.packets))
                       if not np.array_equal(a.payload, b.payload)]
        self.assertEqual(changed_ids, [6])

    def test_packets_have_fixed_float32_payloads(self):
        self.assertEqual(len(self.bundle.packets), 16)
        self.assertEqual({p.payload.nbytes for p in self.bundle.packets}, {8 * 4})
        for i, p in enumerate(self.bundle.packets):
            self.assertEqual((p.packet_id, p.row, p.col), (i, i // 4, i % 4))
            self.assertEqual(p.payload.dtype, np.float32)

    def test_received_order_does_not_change_reassembled_grid(self):
        shuffled = PacketBundle("prueba", self.config, tuple(reversed(self.bundle.packets)))
        z1, m1 = receive(self.bundle)
        z2, m2 = receive(shuffled)
        np.testing.assert_array_equal(z1, z2)
        np.testing.assert_array_equal(m1, m2)
        y1, _ = decode_packets(self.model, self.bundle)
        y2, _ = decode_packets(self.model, shuffled)
        self.assertTrue(torch.equal(y1, y2))

    def test_pec_loses_exact_k_and_does_not_modify_survivors(self):
        result = erase_packets(self.bundle, 0.25, 99)
        self.assertEqual(len(result.lost_ids), 4)
        self.assertEqual(len(set(result.lost_ids)), 4)
        self.assertEqual(result.effective_rate, 0.25)
        z, mask = receive(result.received)
        self.assertEqual(set(np.flatnonzero(mask == 0)), set(result.lost_ids))
        for packet in self.bundle.packets:
            if packet.packet_id in result.lost_ids:
                np.testing.assert_array_equal(z[packet.packet_id], np.zeros(8, dtype=np.float32))
            else:
                np.testing.assert_array_equal(z[packet.packet_id], packet.payload)

    def test_seed_is_reproducible_and_independent_of_packet_order(self):
        a = erase_packets(self.bundle, 0.25, 2026)
        b = erase_packets(self.bundle, 0.25, 2026)
        reverse = PacketBundle("prueba", self.config, tuple(reversed(self.bundle.packets)))
        c = erase_packets(reverse, 0.25, 2026)
        self.assertEqual(a.lost_ids, b.lost_ids)
        self.assertEqual(a.lost_ids, c.lost_ids)

    def test_half_up_rounding_and_effective_rate(self):
        a = erase_packets(self.bundle, 0.03125, 1)  # N*p = 0.5 -> K=1
        self.assertEqual(len(a.lost_ids), 1)
        self.assertEqual(a.effective_rate, 1 / 16)

    def test_no_loss_matches_direct_neural_forward(self):
        result = erase_packets(self.bundle, 0.0, 3)
        decoded, mask = decode_packets(self.model, result.received)
        with torch.no_grad():
            direct = self.model(self.image)
        self.assertEqual(result.lost_ids, ())
        self.assertTrue(np.all(mask == 1))
        torch.testing.assert_close(decoded, direct, rtol=0, atol=0)

    def test_total_loss_is_supported_without_original_image(self):
        result = erase_packets(self.bundle, 1.0, 3)
        # El receptor recibe únicamente el modelo y el bundle vacío con metadatos.
        decoded, mask = decode_packets(self.model, result.received)
        self.assertEqual(result.received.packets, ())
        self.assertTrue(np.all(mask == 0))
        self.assertEqual(tuple(decoded.shape), (1, 3, 32, 32))
        self.assertTrue(torch.isfinite(decoded).all())
        self.assertTrue((decoded >= 0).all() and (decoded <= 1).all())

    def test_npz_roundtrip_preserves_partial_and_empty_bundles(self):
        with tempfile.TemporaryDirectory() as directory:
            for rate in (0.0, 0.25, 1.0):
                bundle = erase_packets(self.bundle, rate, 12).received
                path = Path(directory) / f"paquetes_{rate}.npz"
                bundle.save(path)
                loaded = PacketBundle.load(path)
                self.assertEqual(bundle.config, loaded.config)
                self.assertEqual(bundle.image_id, loaded.image_id)
                self.assertEqual(len(bundle.packets), len(loaded.packets))
                for before, after in zip(bundle.packets, loaded.packets):
                    self.assertEqual((before.packet_id, before.row, before.col),
                                     (after.packet_id, after.row, after.col))
                    np.testing.assert_array_equal(before.payload, after.payload)

    def test_zero_payload_is_distinguished_from_missing_packet(self):
        zeros = packetize(np.zeros((16, 8), dtype=np.float32), self.config, "ceros")
        missing = PacketBundle("ceros", self.config, zeros.packets[1:])
        z_full, m_full = receive(zeros)
        z_missing, m_missing = receive(missing)
        np.testing.assert_array_equal(z_full, z_missing)
        self.assertEqual(m_full[0], 1)
        self.assertEqual(m_missing[0], 0)

    def test_duplicate_or_inconsistent_spatial_headers_are_rejected(self):
        packet = self.bundle.packets[0]
        with self.assertRaisesRegex(ValueError, "duplicado"):
            receive(PacketBundle("prueba", self.config, (packet, packet)))
        wrong = Packet(0, 1, 0, packet.payload)
        with self.assertRaisesRegex(ValueError, "posición"):
            receive(PacketBundle("prueba", self.config, (wrong,)))
        outside = Packet(100, 25, 0, packet.payload)
        with self.assertRaisesRegex(ValueError, "fuera"):
            receive(PacketBundle("prueba", self.config, (outside,)))

    def test_invalid_payloads_are_rejected(self):
        for bad in (np.zeros(7, np.float32), np.zeros(8, np.float64),
                    np.full(8, np.nan, np.float32)):
            with self.assertRaises(ValueError):
                receive(PacketBundle("prueba", self.config, (Packet(0, 0, 0, bad),)))

    def test_invalid_channel_parameters_are_rejected(self):
        for rate in (-0.1, 1.1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                erase_packets(self.bundle, rate, 1)
        with self.assertRaises(ValueError):
            erase_packets(self.bundle, 0.1, -1)

    def test_invalid_configuration_and_mismatched_receiver_are_rejected(self):
        for kwargs in ({"image_height": 255}, {"patch_size": 12}, {"latent_dim": 0},
                       {"patch_size": True}, {"image_width": 32.0}):
            with self.assertRaises(ValueError):
                ModelConfig(**kwargs)
        wrong_model = CNNJSCC(ModelConfig(32, 32, 8, 16))
        with self.assertRaisesRegex(ValueError, "configuración"):
            decode_packets(wrong_model, self.bundle)

    def test_masked_values_never_reach_decoder(self):
        z = torch.randn(1, 16, 8)
        mask = torch.ones(1, 16)
        mask[:, 5] = 0
        other = z.clone()
        other[:, 5] = 1000
        with torch.no_grad():
            self.assertTrue(torch.equal(self.model.decoder(z, mask), self.model.decoder(other, mask)))

    def test_neural_path_supports_joint_encoder_decoder_training(self):
        self.model.train()
        mask = torch.ones(1, 16)
        mask[:, 0] = 0
        output = self.model(self.image, mask)
        loss = torch.nn.functional.mse_loss(output, self.image)
        loss.backward()
        for module in (self.model.encoder, self.model.decoder):
            grads = [p.grad for p in module.parameters()]
            self.assertTrue(all(g is not None and torch.isfinite(g).all() for g in grads))
            self.assertGreater(sum(g.abs().sum().item() for g in grads), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
