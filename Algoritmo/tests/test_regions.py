"""Controles de correspondencia, selección por región y elegibilidad común."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from cnn_jscc.channel import erase_packets
from cnn_jscc.config import ModelConfig
from cnn_jscc.packets import PacketBundle, packetize
from cnn_jscc.regions import REFERENCE_ID, SCENARIOS, catalog, coco_image, load_regions, processed_rgb


class RegionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.mask = root / "labels.png"
        self.source = root / "foto.png"
        self.config = ModelConfig(16, 32, 8, 4)
        self.codes = np.zeros((16, 32), dtype=np.uint8)
        self.codes[:, :16] = 255
        Image.fromarray(self.codes).save(self.mask)
        Image.new("RGB", (32, 16), "#34889e").save(self.source)
        self.regions = load_regions(self.source, self.config, self.mask)
        self.bundle = packetize(np.ones((8, 4), np.float32), self.config, "foto")

    def test_exact_half_up_with_global_denominator_and_reordered_packets(self):
        self.assertEqual(self.regions.labels, ("objeto", "objeto", "fondo", "fondo") * 2)
        reverse = PacketBundle("foto", self.config, tuple(reversed(self.bundle.packets)))
        for scenario in SCENARIOS:
            def run(data):
                return erase_packets(data, 0.3125, 2026, scenario=scenario, regions=self.regions)
            case = run(self.bundle)
            self.assertEqual(case.lost_ids, run(reverse).lost_ids)
            self.assertEqual(len(set(case.lost_ids)), 3)
            self.assertEqual(len(case.received.packets), 5)
            if scenario != "general":
                self.assertTrue(all(self.regions.labels[i] == scenario for i in case.lost_ids))
            else:
                self.assertEqual(case.lost_ids, erase_packets(self.bundle, 0.3125, 2026).lost_ids)

    def test_threshold_mixed_and_ineligible_all_or_nothing(self):
        self.codes[:8, :24] = 0
        self.codes[:6, :8] = 255  # 75 %
        self.codes[:2, 8:16] = 255  # 25 %
        self.codes[:4, 16:24] = 255  # 50 %
        Image.fromarray(self.codes).save(self.mask)
        regions = load_regions(self.source, self.config, self.mask)
        self.assertEqual(regions.labels[:3], ("objeto", "fondo", "mixto"))
        self.assertEqual(regions.limit, 3)
        self.assertFalse(regions.metadata(4)["comparable"])
        for scenario in ("fondo", "objeto"):
            with self.assertRaisesRegex(ValueError, "ambas regiones"):
                erase_packets(self.bundle, 0.50, 1, scenario=scenario, regions=regions)
            case = erase_packets(self.bundle, 0.375, 1, scenario=scenario, regions=regions)
            self.assertNotIn(2, case.lost_ids)
        self.assertEqual(erase_packets(self.bundle, 1, 7, regions=regions).lost_ids, tuple(range(8)))

    def test_no_loss_and_no_eligible_packets(self):
        Image.new("L", (32, 16), 0).save(self.mask)
        regions = load_regions(self.source, self.config, self.mask)
        self.assertEqual(regions.limit, 0)
        for scenario in SCENARIOS:
            case = erase_packets(self.bundle, 0, 42, scenario=scenario, regions=regions)
            self.assertEqual(case.lost_ids, ())

    def test_explicit_binary_mask_validated_before_resampling(self):
        for size, value in [((16, 32), 255), ((32, 16), 128)]:
            Image.new("L", size, value).save(self.mask)
            with self.assertRaises(ValueError):
                load_regions(self.source, self.config, self.mask)
        for scenario in ("fondo", "objeto", "desconocido"):
            with self.assertRaises(ValueError):
                erase_packets(self.bundle, 0.25, 0, scenario=scenario)
        with self.assertRaises(ValueError):
            erase_packets(self.bundle, 0.25, 0, scenario="objeto",
                          regions=load_regions(self.source, ModelConfig(32, 16, 8, 4),
                                               self._write_mask()))

    def _write_mask(self):
        Image.fromarray(self.codes).save(self.mask)
        return self.mask

    def test_exif_alignment_and_nearest_neighbor(self):
        exif = Image.Exif()
        exif[274] = 6
        Image.fromarray(self.codes).convert("RGB").save(self.source, exif=exif)
        config = ModelConfig(64, 32, 8, 4)
        regions = load_regions(self.source, config, self.mask)
        rgb = np.asarray(processed_rgb(self.source, config))
        np.testing.assert_array_equal(rgb[:, :, 0] > 127, regions.pixels == 1)
        self.assertEqual(regions.labels, ("objeto",) * 16 + ("fondo",) * 16)

    def test_coco_indexed_mask_preserves_ids_void_and_hash_pairing(self):
        self.codes[:, :8] = 0
        self.codes[:, 8:16] = 90
        self.codes[:, 16:24] = 91
        self.codes[:, 24:] = 181
        self.codes[0, 0] = 255
        indexed = Image.fromarray(self.codes)
        indexed.putpalette([255, 0, 0] * 256)
        indexed.save(self.mask)
        item = {"id": "42", "image_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
                "mask": str(self.mask), "mask_sha256": hashlib.sha256(self.mask.read_bytes()).hexdigest()}
        with patch("cnn_jscc.regions.catalog", return_value={"42": item}):
            regions = load_regions(self.source, self.config)
            self.assertEqual(regions.labels[:4], ("inválido", "objeto", "fondo", "fondo"))
            self.assertEqual(regions.void_counts[0], 1)
            self.assertEqual(regions.counts["objeto"], 3)
            self.assertNotIn(0, erase_packets(self.bundle, 0.375, 7, scenario="objeto", regions=regions).lost_ids)
            item["mask_sha256"] = "otro"
            with self.assertRaisesRegex(ValueError, "manifiesto"):
                load_regions(self.source, self.config)
            item["image_sha256"] = "otra foto"
            self.assertIsNone(load_regions(self.source, self.config))

    def test_reference_and_catalog_use_only_local_validation(self):
        entries = catalog()
        if not entries or not (Path(__file__).resolve().parents[1] / "datos/coco_piloto/imagenes/val").exists():
            self.skipTest("Datos locales del piloto no disponibles.")
        from cnn_jscc.regions import PILOT
        pilot = json.loads((PILOT / "manifiesto.json").read_text(encoding="utf-8"))
        validation = {i["id"]: i for i in pilot["items"] if i["split"] == "val"}
        self.assertEqual(entries.keys(), validation.keys())
        for key, item in entries.items():
            self.assertEqual(item["image_sha256"], validation[key]["sha256"])
            self.assertEqual(item["image"], validation[key]["path"])
            regions = load_regions(coco_image(key), ModelConfig())
            self.assertEqual(regions.coco_id, key)
            self.assertEqual(sum(regions.counts.values()), 256)
            if key == REFERENCE_ID:
                self.assertGreaterEqual(regions.limit, 64)
        self.assertIn(REFERENCE_ID, validation)
