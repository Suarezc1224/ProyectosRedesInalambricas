import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

import torch
from cnn_jscc.config import ModelConfig
from cnn_jscc.checkpoints import load_checkpoint
from cnn_jscc.training import ImageDataset, exact_masks, read_manifest, train
from tests.training_fixture import create_manifest


class TrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.manifest = create_manifest(cls.root / "datos")
        cls.config = ModelConfig(32, 32, 8, 8)
        cls.output = cls.root / "modelo"
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = train(cls.manifest, cls.output, cls.config, warmup_epochs=1,
                                loss_epochs=2, batch_size=2, seed=7, threads=1, scope="prueba automatizada")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_exact_masks_are_binary_reproducible_and_have_requested_k(self):
        rates = [0, 0.03125, 0.25, 1]
        a, counts = exact_masks(rates, 16, torch.Generator().manual_seed(3))
        b, _ = exact_masks(rates, 16, torch.Generator().manual_seed(3))
        self.assertTrue(torch.equal(a, b))
        self.assertEqual(counts.tolist(), [0, 1, 4, 16])
        self.assertEqual((a == 0).sum(1).tolist(), [0, 1, 4, 16])
        self.assertTrue(((a == 0) | (a == 1)).all())

    def test_training_has_both_stages_and_updates_encoder_and_decoder(self):
        history = json.loads((self.output / "historial.json").read_text(encoding="utf-8"))
        self.assertEqual([row["stage"] for row in history], ["sin_perdidas", "con_borrados", "con_borrados"])
        self.assertEqual(history[0]["max_lost_packets"], 0)
        self.assertGreater(history[1]["max_lost_packets"], 0)
        self.assertTrue(self.summary["encoder_changed"])
        self.assertTrue(self.summary["decoder_changed"])
        self.assertEqual(self.summary["optimizer_steps"], 6)
        self.assertTrue(self.summary["completed"])

    def test_checkpoint_recovers_config_and_same_neural_output(self):
        model, metadata = load_checkpoint(self.output / "modelo_entrenado.pt")
        self.assertEqual(model.config, self.config)
        self.assertTrue(metadata["completed"])
        value = torch.load(self.output / "modelo_entrenado.pt", weights_only=True)
        for key, tensor in model.state_dict().items():
            self.assertTrue(torch.equal(tensor, value["model_state_dict"][key]))
        encoder = torch.load(self.output / "encoder_entrenado.pt", weights_only=True)
        decoder = torch.load(self.output / "decoder_entrenado.pt", weights_only=True)
        model.encoder.load_state_dict(encoder)
        model.decoder.load_state_dict(decoder)
        self.assertEqual(tuple(model(torch.zeros(1, 3, 32, 32)).shape), (1, 3, 32, 32))

    def test_best_epoch_uses_validation_only_from_second_stage(self):
        history = json.loads((self.output / "historial.json").read_text(encoding="utf-8"))
        candidates = [r for r in history if r["stage"] == "con_borrados"]
        expected = min(candidates, key=lambda r: r["selection_score"])
        self.assertEqual(self.summary["selected_epoch"], expected["epoch"])
        self.assertEqual(self.summary["selected_validation"]["criterio_seleccion"], expected["selection_score"])
        masks = torch.load(self.output / "mascaras_validacion.pt", weights_only=True)
        self.assertEqual((masks == 0).sum(1).tolist(), [4, 4])
        self.assertFalse(self.summary["test_used"])
        manifest = read_manifest(self.manifest)
        with self.assertRaisesRegex(ValueError, "prueba"):
            ImageDataset(self.manifest, manifest, "test", self.config)

    def test_partition_overlap_and_changed_inputs_are_rejected(self):
        raw = json.loads(self.manifest.read_text(encoding="utf-8"))
        raw["items"][-1]["sha256"] = raw["items"][0]["sha256"]
        invalid = self.manifest.parent / "solapado.json"
        invalid.write_text(json.dumps(raw), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "solapamiento"):
            read_manifest(invalid)
        raw = read_manifest(self.manifest)
        raw["items"][0]["sha256"] = "incorrecto"
        with self.assertRaisesRegex(ValueError, "cambió"):
            ImageDataset(self.manifest, raw, "train", self.config)

    def test_outputs_are_preserved_and_incomplete_checkpoints_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "vacía"):
            train(self.manifest, self.output, self.config, warmup_epochs=1, loss_epochs=1)
        with self.assertRaisesRegex(ValueError, "incompleto"):
            load_checkpoint(self.output / "ultimo_estado.pt")
        with self.assertRaisesRegex(ValueError, "entregable"):
            load_checkpoint(self.output / "pesos_iniciales.pt")

    def test_same_seed_produces_identical_trained_weights(self):
        second = self.root / "repeticion"
        with contextlib.redirect_stdout(io.StringIO()):
            train(self.manifest, second, self.config, warmup_epochs=1, loss_epochs=2,
                  batch_size=2, seed=7, threads=1, scope="prueba automatizada")
        a = torch.load(self.output / "modelo_entrenado.pt", weights_only=True)
        b = torch.load(second / "modelo_entrenado.pt", weights_only=True)
        for key in a["model_state_dict"]:
            self.assertTrue(torch.equal(a["model_state_dict"][key], b["model_state_dict"][key]), key)


if __name__ == "__main__":
    unittest.main(verbosity=2)
