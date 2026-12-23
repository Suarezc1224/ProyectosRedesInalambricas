"""Panel de entrenamiento que mantiene el proceso de cálculo fuera de la interfaz."""

from datetime import datetime
import json
from pathlib import Path
import sys
import uuid
from PySide6.QtCore import QProcess, QProcessEnvironment
from PySide6.QtWidgets import (
    QDialog, QDoubleSpinBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton,
    QSpinBox, QVBoxLayout, QWidget,
)
from .gui import ROOT, STYLE


class TrainingDialog(QDialog):
    def __init__(self, parent, output_root=None):
        super().__init__(parent)
        self.setWindowTitle("CNN-JSCC · Entrenamiento")
        self.setStyleSheet(STYLE)
        self.resize(760, 700)
        self.process = None
        self.output_path = None
        self.output_root = Path(output_root) if output_root is not None else ROOT / "modelos"
        self.cancelled = False
        self.buffer = ""
        layout = QVBoxLayout(self)
        heading = QLabel("Entrenar codificador y decodificador")
        heading.setObjectName("section")
        layout.addWidget(heading)
        description = QLabel("Dos etapas: reconstrucción sin pérdidas y después borrados aleatorios. Se utilizan train y val; test permanece reservado.")
        description.setWordWrap(True)
        layout.addWidget(description)
        self.settings = QWidget()
        form = QFormLayout(self.settings)
        self.manifest = QLineEdit(str(ROOT / "datos/coco_piloto/manifiesto.json"))
        config = "configuracion_detalle.json" if parent.config.detail else "configuracion.json"
        self.config = QLineEdit(str(ROOT / config))
        for title, field in (("Manifiesto de datos", self.manifest), ("Configuración de la CNN", self.config)):
            row = QHBoxLayout()
            row.addWidget(field, 1)
            button = QPushButton("Elegir…")
            button.clicked.connect(lambda checked=False, target=field: self.choose_json(target))
            row.addWidget(button)
            form.addRow(title, row)
        self.warmup = QSpinBox()
        self.warmup.setRange(1, 500)
        self.warmup.setValue(8 if parent.config.detail else 10)
        self.loss_epochs = QSpinBox()
        self.loss_epochs.setRange(1, 500)
        self.loss_epochs.setValue(10 if parent.config.detail else 20)
        self.batch = QSpinBox()
        self.batch.setRange(1, 64)
        self.batch.setValue(8)
        self.maximum_loss = QDoubleSpinBox()
        self.maximum_loss.setRange(1, 100)
        self.maximum_loss.setValue(30)
        self.maximum_loss.setSuffix(" %")
        self.seed = QLineEdit("2026")
        form.addRow("Épocas sin pérdidas", self.warmup)
        form.addRow("Épocas con borrados", self.loss_epochs)
        form.addRow("Imágenes por lote", self.batch)
        form.addRow("Pérdida máxima de entrenamiento", self.maximum_loss)
        form.addRow("Semilla", self.seed)
        layout.addWidget(self.settings)
        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.status = QLabel("Cada entrenamiento crea una carpeta nueva dentro de Algoritmo/modelos.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log, 1)
        row = QHBoxLayout()
        self.start_button = QPushButton("Iniciar entrenamiento")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(self.start_training)
        row.addWidget(self.start_button)
        self.cancel_button = QPushButton("Detener")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_training)
        row.addWidget(self.cancel_button)
        self.close_button = QPushButton("Cerrar")
        self.close_button.clicked.connect(self.close)
        row.addWidget(self.close_button)
        layout.addLayout(row)

    @property
    def busy(self):
        return self.process is not None and self.process.state() != QProcess.ProcessState.NotRunning

    def choose_json(self, target):
        path, _ = QFileDialog.getOpenFileName(self, "Seleccionar archivo", str(ROOT), "JSON (*.json)")
        if path:
            target.setText(path)

    def start_training(self):
        if self.busy:
            return
        seed = self.seed.text().strip()
        if not seed.isascii() or not seed.isdecimal() or not 0 <= int(seed) <= 2**32 - 1:
            QMessageBox.warning(self, "Semilla inválida", "Introduce un entero entre 0 y 4 294 967 295.")
            return
        if not Path(self.manifest.text()).is_file() or not Path(self.config.text()).is_file():
            QMessageBox.warning(self, "Faltan los datos", "Selecciona un manifiesto y una configuración JSON existentes.")
            return
        self.output_path = self.output_root / (datetime.now().strftime("entrenamiento_%Y%m%d_%H%M%S_") + uuid.uuid4().hex[:6])
        python = Path(sys.executable)
        if sys.platform == "win32":
            python = python.with_name("python.exe")
        args = [str(ROOT / "entrenar.py"), "--datos", self.manifest.text(), "--config", self.config.text(),
                "--salida", str(self.output_path), "--epocas-sin-perdidas", str(self.warmup.value()),
                "--epocas-con-perdidas", str(self.loss_epochs.value()), "--lote", str(self.batch.value()),
                "--perdida-maxima", str(self.maximum_loss.value() / 100), "--semilla", seed]
        if self.process is not None:
            self.process.deleteLater()
        self.process = QProcess(self)
        env = QProcessEnvironment.systemEnvironment()
        env.insert("PYTHONIOENCODING", "utf-8")
        env.insert("PYTHONUNBUFFERED", "1")
        self.process.setProcessEnvironment(env)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.setWorkingDirectory(str(ROOT))
        self.process.readyReadStandardOutput.connect(self.read_progress)
        self.process.finished.connect(self.finished_training)
        self.process.errorOccurred.connect(self.process_error)
        self.cancelled, self.buffer = False, ""
        self.log.clear()
        self.settings.setEnabled(False)
        self.start_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.progress.setRange(0, self.warmup.value() + self.loss_epochs.value())
        self.progress.setValue(0)
        self.status.setText("Preparando el entrenamiento…")
        self.process.start(str(python), args)

    def read_progress(self):
        text = bytes(self.process.readAllStandardOutput()).decode("utf-8", errors="replace")
        self.buffer += text
        while "\n" in self.buffer:
            line, self.buffer = self.buffer.split("\n", 1)
            self.log.appendPlainText(line)
            try:
                data = json.loads(line)
            except ValueError:
                continue
            if data.get("event") == "epoch":
                self.progress.setValue(data["epoch"])
                stage = "sin pérdidas" if data["stage"] == "sin_perdidas" else "con borrados"
                self.status.setText(f"Época {data['epoch']}/{data['total']} · {stage} · MSE de validación: {data['val_score']:.5f}")

    def restore(self):
        self.settings.setEnabled(True)
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)

    def process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.restore()
            self.status.setText("No se pudo iniciar Python.")
            self.log.appendPlainText(self.process.errorString())

    def finished_training(self, exit_code, _status):
        self.read_progress()
        self.restore()
        if self.cancelled:
            self.status.setText("Entrenamiento detenido. Se conservan los registros parciales; no se carga un modelo incompleto.")
            return
        if exit_code != 0:
            self.status.setText("El entrenamiento no terminó. Consulta el Registro de esta ventana.")
            return
        try:
            self.parent().set_checkpoint(self.output_path / "modelo_entrenado.pt")
        except (OSError, ValueError, RuntimeError, KeyError) as exc:
            self.status.setText(f"No se pudo cargar el modelo: {exc}")
            return
        self.status.setText(f"Entrenamiento completado. Modelo cargado en la ventana principal. Guardado en {self.output_path.name}.")

    def cancel_training(self):
        if self.busy:
            self.cancelled = True
            self.cancel_button.setEnabled(False)
            self.process.kill()

    def closeEvent(self, event):
        if self.busy:
            answer = QMessageBox.question(self, "Entrenamiento en curso", "¿Detener el entrenamiento y cerrar este panel?")
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            self.cancelled = True
            self.process.kill()
            self.process.waitForFinished(2000)
        event.accept()
