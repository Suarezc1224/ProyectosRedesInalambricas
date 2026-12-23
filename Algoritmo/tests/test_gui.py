"""Pruebas de la interfaz real de Qt, sin ocupar la pantalla del usuario."""

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time
import unittest

AVAILABLE = importlib.util.find_spec("PySide6") is not None

if AVAILABLE:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QColor, QImage
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from cnn_jscc.gui import MainWindow


@unittest.skipUnless(AVAILABLE, "Interfaz opcional: instala requirements-gui.txt.")
class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.window = MainWindow(output_root=Path(self.temp.name) / "resultados", auto_load_model=False)
        self.window.show()
        self.app.processEvents()

    def tearDown(self):
        if self.window.busy:
            self.window.cancel_simulation()
            self.window.process.waitForFinished(3000)
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()
        self.temp.cleanup()

    def wait_for_run(self, timeout=120):
        deadline = time.monotonic() + timeout
        while self.window.busy and time.monotonic() < deadline:
            QTest.qWait(30)
        self.app.processEvents()
        self.assertFalse(self.window.busy, "La simulación excedió el tiempo de prueba.")

    def test_initial_state_and_exact_loss_estimate(self):
        self.assertIsNone(self.window.source)
        self.assertTrue(self.window.run_button.isEnabled())
        self.assertFalse(self.window.folder_button.isEnabled())
        self.assertIn("64 de 256", self.window.estimate.text())
        self.window.loss_spin.setValue(10)
        self.assertIn("26 de 256", self.window.estimate.text())
        self.window.loss_spin.setValue(0)
        self.assertIn("0 de 256", self.window.estimate.text())
        self.window.loss_spin.setValue(100)
        self.assertIn("256 de 256", self.window.estimate.text())
        self.window.loss_spin.setValue(10.25)
        self.assertEqual(self.window.loss_spin.value(), 10.25)

    def test_seed_validation_rejects_invalid_values(self):
        for value in ("", "abc", "-1", "1.5", "4294967296", "１２"):
            self.window.seed_input.setText(value)
            with self.assertRaises(ValueError):
                self.window._validate_seed()
        self.window.seed_input.setText("4294967295")
        self.assertEqual(self.window._validate_seed(), 2**32 - 1)

    def test_selection_checks_image_and_can_restore_pattern(self):
        image = QImage(50, 80, QImage.Format.Format_RGB32)
        image.fill(QColor("#34a6b5"))
        path = Path(self.temp.name) / "imagen con espacios.png"
        self.assertTrue(image.save(str(path)))
        self.window.set_source(path)
        self.assertEqual(self.window.source, path.resolve())
        self.assertIsNotNone(self.window.panels[0].pixmap)
        with self.assertRaises(ValueError):
            self.window.set_source(Path(self.temp.name) / "no_existe.png")
        self.assertEqual(self.window.source, path.resolve())
        self.window.synthetic_button.click()
        self.assertIsNone(self.window.source)

    def test_custom_mask_activates_comparison_and_is_reset_with_source(self):
        from PIL import Image
        root = Path(self.temp.name)
        photo = root / "imagen de usuario.png"
        mask = root / "etiquetas.png"
        Image.new("RGB", (128, 64), "navy").save(photo)
        binary = Image.new("L", (128, 64), 0)
        binary.paste(255, (0, 0, 32, 64))
        binary.save(mask)
        w = self.window
        w.set_source(photo)
        self.assertFalse(w.scenario_combo.isEnabled())
        w.set_source(photo, mask)
        self.assertTrue(w.tabs.isTabEnabled(w.region_tab))
        self.assertTrue(w.scenario_combo.isEnabled())
        w.scenario_combo.setCurrentIndex(w.scenario_combo.findData("fondo"))
        w.loss_spin.setValue(26)
        self.assertFalse(w.run_button.isEnabled())
        self.assertIn("ambas regiones", w.eligibility.text())
        w.loss_spin.setValue(25)
        self.assertTrue(w.run_button.isEnabled())
        w.run_button.click()
        self.wait_for_run()
        self.assertIsNotNone(w.report, w.log.toPlainText())
        self.assertEqual(w.report["escenario"], "fondo")
        self.assertTrue(w.tabs.isTabEnabled(w.compare_tab))
        self.assertTrue((w.last_output / "comparacion" / "vista.png").is_file())
        self.assertEqual(w.packet_table.item(0, 7).text(), "Objeto")
        self.assertEqual(w.packet_table.item(4, 7).text(), "Fondo")
        cases = w.report["comparacion"]
        self.assertEqual(cases["fondo"]["indices_borrados"], w.report["indices_borrados"])
        self.assertEqual(set(cases), {"general", "objeto", "fondo"})
        for scenario, detail in cases.items():
            self.assertEqual(len(set(detail["indices_borrados"])), 64)
            if scenario != "general":
                self.assertTrue(all(w.regions.labels[i] == scenario for i in detail["indices_borrados"]))
        w.tabs.setCurrentIndex(w.compare_tab)
        w.comparison_mode.setCurrentIndex(1)
        self.assertTrue(w.compare_panels["objeto"][1].isHidden())
        w.use_synthetic()
        self.assertFalse(w.tabs.isTabEnabled(w.compare_tab))
        self.assertFalse(w.tabs.isTabEnabled(w.region_tab))
        self.assertIsNone(w.regions)
        self.assertIsNone(w.custom_mask)
        self.assertEqual(w.scenario_combo.currentData(), "general")

    def test_end_to_end_synthetic_run_keeps_interface_responsive(self):
        # Al ejecutar unittest sin verificar.py, las capturas son temporales.
        evidence = Path(os.environ.get("CNN_JSCC_TEST_OUTPUT", self.temp.name))
        ticks = []
        timer = QTimer()
        timer.setInterval(20)
        timer.timeout.connect(lambda: ticks.append(1))
        timer.start()
        self.window.run_button.click()
        self.assertFalse(self.window.run_button.isEnabled())
        self.assertFalse(self.window.controls.isEnabled())
        self.wait_for_run()
        timer.stop()
        self.assertGreater(len(ticks), 1)
        self.assertIsNotNone(self.window.report, self.window.log.toPlainText())
        self.assertEqual(self.window.report["paquetes_borrados"], 64)
        self.assertEqual([v.text() for v in self.window.metric_values], ["256", "192", "64", "25.00 %"])
        self.assertEqual(self.window.packet_table.rowCount(), 256)
        states = [self.window.packet_table.item(i, 6).text() for i in range(256)]
        self.assertEqual(states.count("Perdido"), 64)
        self.assertEqual(states.count("Recibido"), 192)
        self.assertTrue(self.window.folder_button.isEnabled())
        self.assertTrue(self.window.run_button.isEnabled())
        self.assertTrue(all(panel.pixmap is not None for panel in self.window.panels))
        self.assertFalse(self.window.report["entrenamiento_realizado"])
        screenshot = evidence / "interfaz.png"
        self.assertTrue(self.window.grab().save(str(screenshot)))
        self.window.tabs.setCurrentIndex(1)
        self.app.processEvents()
        self.assertTrue(self.window.grab().save(str(screenshot.with_name("interfaz_paquetes.png"))))
        self.window.loss_spin.setValue(50)
        self.assertIsNone(self.window.report)
        self.assertFalse(self.window.folder_button.isEnabled())
        self.assertEqual(self.window.metric_values[0].text(), "—")
        self.assertIsNone(self.window.panels[1].pixmap)

    def test_image_file_run_and_rounding_are_reflected_in_saved_results(self):
        image = QImage(64, 48, QImage.Format.Format_RGB32)
        image.fill(QColor("#e6b955"))
        path = Path(self.temp.name) / "entrada con espacios.png"
        image.save(str(path))
        self.window.set_source(path)
        self.window.loss_spin.setValue(10)
        self.window.run_button.click()
        self.wait_for_run()
        self.assertIsNotNone(self.window.report, self.window.log.toPlainText())
        self.assertEqual(self.window.report["paquetes_borrados"], 26)
        self.assertEqual(self.window.metric_values[3].text(), "10.16 %")
        saved = self.window.last_output / "registro_ejecucion.json"
        self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["imagen_origen"], str(path.resolve()))

    def test_cancelling_does_not_report_partial_output_as_success(self):
        self.window.run_button.click()
        self.assertTrue(self.window.process.waitForStarted(5000))
        self.window.cancel_button.click()
        self.wait_for_run()
        self.assertIsNone(self.window.report)
        self.assertIsNone(self.window.last_output)
        self.assertIn("detenida", self.window.status.text())
        self.assertTrue(self.window.run_button.isEnabled())
        self.assertFalse(self.window.folder_button.isEnabled())

    def test_trained_checkpoint_is_used_by_simulation_and_can_be_removed(self):
        import contextlib
        import io
        from cnn_jscc.config import ModelConfig
        from cnn_jscc.training import train
        from tests.training_fixture import create_manifest
        root = Path(self.temp.name)
        manifest = create_manifest(root / "datos")
        with contextlib.redirect_stdout(io.StringIO()):
            train(manifest, root / "pesos", ModelConfig(32, 32, 8, 8),
                  warmup_epochs=1, loss_epochs=1, batch_size=2, threads=1, scope="prueba de interfaz")
        self.window.set_checkpoint(root / "pesos/modelo_entrenado.pt")
        self.assertFalse(self.window.config_button.isEnabled())
        self.assertIn("entrenado", self.window.notice.text())
        self.window.run_button.click()
        self.wait_for_run()
        self.assertIsNotNone(self.window.report, self.window.log.toPlainText())
        self.assertTrue(self.window.report["entrenamiento_realizado"])
        self.assertEqual(self.window.report["configuracion"]["image_height"], 32)
        self.assertEqual(self.window.report["total_paquetes"], 16)
        self.window.initial_button.click()
        self.assertIsNone(self.window.checkpoint_path)
        self.assertTrue(self.window.config_button.isEnabled())
        self.assertEqual(self.window.config.image_height, 256)

    def test_training_dialog_runs_both_stages_and_loads_completed_model(self):
        from cnn_jscc.training_gui import TrainingDialog
        from tests.training_fixture import create_manifest
        root = Path(self.temp.name)
        manifest = create_manifest(root / "datos")
        config = root / "config.json"
        config.write_text(json.dumps({"image_height": 32, "image_width": 32,
                                      "patch_size": 8, "latent_dim": 8}), encoding="utf-8")
        dialog = TrainingDialog(self.window, output_root=root / "modelos")
        dialog.manifest.setText(str(manifest))
        dialog.config.setText(str(config))
        dialog.warmup.setValue(1)
        dialog.loss_epochs.setValue(1)
        dialog.batch.setValue(2)
        dialog.start_button.click()
        deadline = time.monotonic() + 120
        while dialog.busy and time.monotonic() < deadline:
            QTest.qWait(30)
        self.app.processEvents()
        self.assertFalse(dialog.busy)
        self.assertIn("completado", dialog.status.text(), dialog.log.toPlainText())
        self.assertIsNotNone(self.window.checkpoint_path)
        self.assertEqual(dialog.progress.value(), 2)
        self.assertTrue((dialog.output_path / "resumen_entrenamiento.json").is_file())
        dialog.close()
        dialog.deleteLater()


if __name__ == "__main__":
    unittest.main(verbosity=2)
