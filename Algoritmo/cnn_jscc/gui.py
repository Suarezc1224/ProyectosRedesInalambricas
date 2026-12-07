"""Interfaz Qt local: ejecuta el mismo demo.py en un proceso independiente."""

import csv
from datetime import datetime
import json
import math
import os
from pathlib import Path
import sys
import uuid

from PySide6.QtCore import QEvent, QProcess, QProcessEnvironment, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QFont, QFontDatabase, QPixmap
from PySide6.QtWidgets import (
    QApplication, QDoubleSpinBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit,
    QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSlider, QTableWidget,
    QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget, QAbstractItemView,
)

from .config import ModelConfig

ROOT = Path(__file__).resolve().parents[1]

STYLE = """
QMainWindow, QWidget#surface { background: #f3f6fa; color: #20334a; }
QWidget { font-family: 'Segoe UI'; font-size: 13px; color: #20334a; }
QFrame#header { background: #142b43; border-radius: 12px; }
QLabel#heading { color: white; font-size: 25px; font-weight: 700; }
QLabel#subtitle { color: #bdd1e3; font-size: 13px; }
QLabel#badge { background: #28445d; color: #d7efed; padding: 7px 12px; border-radius: 7px; font-weight: 600; }
QFrame#card { background: white; border: 1px solid #dce4ed; border-radius: 10px; }
QWidget#settings, QScrollArea { background: white; border: none; }
QLabel#section { font-size: 15px; font-weight: 700; }
QLabel#muted { color: #62758a; }
QLabel#notice { background: #fff3d8; color: #735313; padding: 10px 14px; border-radius: 8px; }
QLabel#metricValue { font-size: 26px; font-weight: 700; color: #163f57; }
QLabel#imageArea { background: #f6f8fb; color: #7a8b9e; border-radius: 6px; }
QPushButton { background: white; border: 1px solid #c9d6e3; border-radius: 6px; padding: 9px 12px; font-weight: 600; }
QPushButton:hover { background: #eef6f8; border-color: #57a4a5; }
QPushButton:disabled { color: #8f9cac; background: #f0f3f6; border-color: #e0e5eb; }
QPushButton#primary { background: #087e80; color: white; border: none; padding: 12px; }
QPushButton#primary:hover { background: #06686b; }
QPushButton#primary:disabled { background: #abc3c7; color: white; }
QLineEdit, QDoubleSpinBox { background: white; border: 1px solid #c9d6e3; border-radius: 6px; padding: 8px; }
QSlider::groove:horizontal { height: 5px; background: #dce7ed; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #087e80; border-radius: 2px; }
QSlider::handle:horizontal { width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; background: #087e80; }
QTabWidget::pane { border: 1px solid #dce4ed; background: white; border-radius: 8px; }
QTabBar::tab { padding: 10px 18px; color: #62758a; border-bottom: 3px solid transparent; }
QTabBar::tab:selected { color: #087e80; border-bottom: 3px solid #087e80; font-weight: 700; }
QTableWidget { border: none; background: white; alternate-background-color: #f4f8fb; gridline-color: #e5ecf2; }
QHeaderView::section { background: #edf3f7; padding: 8px; border: none; font-weight: 600; }
QPlainTextEdit { border: none; padding: 8px; background: #f8fafc; font-family: Consolas; font-size: 12px; }
QProgressBar { background: #dce7ed; border: none; border-radius: 3px; max-height: 6px; }
QProgressBar::chunk { background: #087e80; border-radius: 3px; }
"""


def label(text, name=None, wrap=False):
    widget = QLabel(text)
    if name:
        widget.setObjectName(name)
    widget.setWordWrap(wrap)
    return widget


def configure_fonts():
    # La plataforma Qt de pruebas no enumera las fuentes de Windows automáticamente.
    # Se leen las fuentes instaladas, sin copiarlas ni distribuirlas con el proyecto.
    if sys.platform == "win32":
        fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        families = QFontDatabase.families()
        if "Segoe UI" not in families:
            for name in ("segoeui.ttf", "segoeuib.ttf"):
                QFontDatabase.addApplicationFont(str(fonts / name))
        if "Consolas" not in families:
            QFontDatabase.addApplicationFont(str(fonts / "consola.ttf"))
    QApplication.instance().setFont(QFont("Segoe UI", 10))


class ImagePanel(QFrame):
    def __init__(self, title, subtitle):
        super().__init__()
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(5)
        layout.addWidget(label(title, "section"))
        layout.addWidget(label(subtitle, "muted"))
        self.image = label("Ejecuta una simulación", "imageArea")
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setMinimumSize(100, 64)
        self.image.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.image.installEventFilter(self)
        layout.addWidget(self.image, 1)
        self.pixmap = None
        self.nearest = False

    def set_image(self, path, nearest=False):
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            raise ValueError(f"No se pudo leer la imagen: {path}")
        self.pixmap = pixmap
        self.nearest = nearest
        self._fit()

    def clear(self, text="Ejecuta una simulación"):
        self.pixmap = None
        self.image.clear()
        self.image.setText(text)

    def _fit(self):
        if self.pixmap is not None:
            mode = Qt.TransformationMode.FastTransformation if self.nearest else Qt.TransformationMode.SmoothTransformation
            self.image.setPixmap(self.pixmap.scaled(
                self.image.size(), Qt.AspectRatioMode.KeepAspectRatio, mode,
            ))

    def eventFilter(self, watched, event):
        if watched is self.image and event.type() == QEvent.Type.Resize:
            self._fit()
        return super().eventFilter(watched, event)


class MainWindow(QMainWindow):
    def __init__(self, output_root=None, auto_load_model=True):
        super().__init__()
        configure_fonts()
        self.output_root = Path(output_root) if output_root is not None else ROOT / "resultados" / "interfaz"
        self.config_path = ROOT / "configuracion.json"
        self.config = ModelConfig.from_json(self.config_path)
        self.checkpoint_path = None
        self.model_info = None
        self.source = None
        self.last_output = None
        self.report = None
        self.process = None
        self.run_output = None
        self.cancelled = False
        self.setWindowTitle("Laboratorio CNN-JSCC · Entregables 1.1 y 1.2")
        self.resize(1320, 880)
        self.setMinimumSize(1000, 720)
        self.setStyleSheet(STYLE)
        self._build()
        self._parameters_changed()
        self._show_source()
        recommended = ROOT / "modelos" / "entregable_1_2"
        if auto_load_model and (recommended / "resumen_entrenamiento.json").is_file():
            try:
                self.set_checkpoint(recommended / "modelo_entrenado.pt")
            except (OSError, ValueError, RuntimeError, KeyError) as exc:
                self.log.appendPlainText(f"No se cargó el modelo recomendado: {exc}")

    @property
    def busy(self):
        return self.process is not None and self.process.state() != QProcess.ProcessState.NotRunning

    def _build(self):
        surface = QWidget()
        surface.setObjectName("surface")
        self.setCentralWidget(surface)
        page = QVBoxLayout(surface)
        page.setContentsMargins(20, 18, 20, 14)
        page.setSpacing(12)
        header = QFrame()
        header.setObjectName("header")
        row = QHBoxLayout(header)
        row.setContentsMargins(20, 16, 20, 16)
        titles = QVBoxLayout()
        titles.addWidget(label("Laboratorio de transmisión", "heading"))
        titles.addWidget(label("CNN-JSCC por parches  ·  Canal de borrado de paquetes", "subtitle"))
        row.addLayout(titles, 1)
        row.addWidget(label("CNN-JSCC · 1.2", "badge"))
        page.addWidget(header)
        self.notice = label(
            "Modelo sin entrenar: las reconstrucciones muestran el flujo del sistema. La calidad se evaluará después del entrenamiento.",
            "notice", True,
        )
        page.addWidget(self.notice)
        body = QHBoxLayout()
        body.setSpacing(16)
        page.addLayout(body, 1)

        sidebar = QFrame()
        sidebar.setObjectName("card")
        sidebar.setFixedWidth(278)
        left = QVBoxLayout(sidebar)
        left.setContentsMargins(18, 18, 18, 18)
        left.setSpacing(10)
        self.controls = QWidget()
        self.controls.setObjectName("settings")
        controls = QVBoxLayout(self.controls)
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(10)
        controls.addWidget(label("01  Imagen de entrada", "section"))
        self.source_label = label("Patrón geométrico de prueba", "muted", True)
        controls.addWidget(self.source_label)
        self.choose_button = QPushButton("Cargar imagen…")
        self.choose_button.clicked.connect(self.choose_image)
        controls.addWidget(self.choose_button)
        self.synthetic_button = QPushButton("Usar patrón de prueba")
        self.synthetic_button.clicked.connect(self.use_synthetic)
        controls.addWidget(self.synthetic_button)
        controls.addSpacing(12)
        controls.addWidget(label("02  Pérdida de paquetes", "section"))
        self.loss_spin = QDoubleSpinBox()
        self.loss_spin.setRange(0, 100)
        self.loss_spin.setDecimals(2)
        self.loss_spin.setSuffix(" %")
        self.loss_spin.setValue(25)
        self.loss_spin.setSingleStep(1)
        self.loss_spin.setObjectName("lossPercent")
        controls.addWidget(self.loss_spin)
        self.loss_slider = QSlider(Qt.Orientation.Horizontal)
        self.loss_slider.setRange(0, 100)
        self.loss_slider.setValue(25)
        self.loss_slider.valueChanged.connect(self.loss_spin.setValue)
        self.loss_spin.valueChanged.connect(self._parameters_changed)
        controls.addWidget(self.loss_slider)
        self.estimate = label("", "muted", True)
        controls.addWidget(self.estimate)
        controls.addSpacing(10)
        controls.addWidget(label("03  Reproducibilidad", "section"))
        controls.addWidget(label("Semilla", "muted"))
        self.seed_input = QLineEdit("2026")
        self.seed_input.setMaxLength(10)
        self.seed_input.setObjectName("seed")
        self.seed_input.setToolTip("Entero de 0 a 4 294 967 295. Misma semilla: mismos pesos iniciales y pérdidas.")
        self.seed_input.textEdited.connect(self._invalidate)
        controls.addWidget(self.seed_input)
        self.config_label = label("", "muted", True)
        controls.addWidget(self.config_label)
        self.config_button = QPushButton("Cambiar configuración…")
        self.config_button.clicked.connect(self.choose_config)
        controls.addWidget(self.config_button)
        controls.addSpacing(10)
        controls.addWidget(label("04  Modelo de reconstrucción", "section"))
        self.model_label = label("Pesos iniciales sin entrenar", "muted", True)
        controls.addWidget(self.model_label)
        self.model_button = QPushButton("Cargar modelo entrenado…")
        self.model_button.clicked.connect(self.choose_checkpoint)
        controls.addWidget(self.model_button)
        self.initial_button = QPushButton("Usar pesos iniciales")
        self.initial_button.clicked.connect(self.use_initial_weights)
        controls.addWidget(self.initial_button)
        self.training_button = QPushButton("Entrenar modelo…")
        self.training_button.clicked.connect(self.open_training)
        controls.addWidget(self.training_button)
        controls.addStretch()
        settings_scroll = QScrollArea()
        settings_scroll.setFrameShape(QFrame.Shape.NoFrame)
        settings_scroll.setWidgetResizable(True)
        settings_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        settings_scroll.setWidget(self.controls)
        left.addWidget(settings_scroll, 1)
        self.run_button = QPushButton("Ejecutar simulación")
        self.run_button.setObjectName("primary")
        self.run_button.clicked.connect(self.start_simulation)
        left.addWidget(self.run_button)
        self.cancel_button = QPushButton("Detener simulación")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_simulation)
        left.addWidget(self.cancel_button)
        left.addWidget(label("Las ejecuciones se guardan dentro de Algoritmo/resultados/interfaz.", "muted", True))
        body.addWidget(sidebar)

        right = QVBoxLayout()
        right.setSpacing(12)
        body.addLayout(right, 1)
        metrics = QHBoxLayout()
        metrics.setSpacing(10)
        self.metric_values = []
        for title in ("Paquetes emitidos", "Recibidos", "Perdidos", "Pérdida efectiva"):
            card = QFrame()
            card.setObjectName("card")
            layout = QVBoxLayout(card)
            layout.setContentsMargins(14, 10, 14, 10)
            layout.addWidget(label(title, "muted"))
            value = label("—", "metricValue")
            layout.addWidget(value)
            self.metric_values.append(value)
            metrics.addWidget(card, 1)
        right.addLayout(metrics)
        self.tabs = QTabWidget()
        right.addWidget(self.tabs, 1)
        images = QWidget()
        grid = QGridLayout(images)
        grid.setContentsMargins(12, 12, 12, 12)
        grid.setSpacing(12)
        self.panels = []
        for i, (title, subtitle) in enumerate((
            ("Entrada", "Imagen RGB procesada"),
            ("Reconstrucción sin pérdidas", "Referencia · pesos iniciales"),
            ("Reconstrucción con pérdidas", "Salida del receptor · pesos iniciales"),
            ("Mapa de recepción", "Blanco: recibido · negro: perdido"),
        )):
            panel = ImagePanel(title, subtitle)
            grid.addWidget(panel, i // 2, i % 2)
            self.panels.append(panel)
        for i in range(2):
            grid.setRowStretch(i, 1)
            grid.setColumnStretch(i, 1)
        self.tabs.addTab(images, "Reconstrucción")
        self.packet_table = QTableWidget(0, 7)
        self.packet_table.setHorizontalHeaderLabels(["ID", "Fila", "Columna", "Y origen", "X origen", "Bytes", "Estado"])
        self.packet_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.packet_table.verticalHeader().hide()
        self.packet_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.packet_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.packet_table.setAlternatingRowColors(True)
        self.tabs.addTab(self.packet_table, "Paquetes")
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.tabs.addTab(self.log, "Registro")
        actions = QHBoxLayout()
        self.saved_label = label("Las imágenes aparecerán al terminar la simulación.", "muted", True)
        actions.addWidget(self.saved_label, 1)
        self.folder_button = QPushButton("Abrir resultados")
        self.folder_button.setEnabled(False)
        self.folder_button.clicked.connect(self.open_results)
        actions.addWidget(self.folder_button)
        self.csv_button = QPushButton("Abrir CSV")
        self.csv_button.setEnabled(False)
        self.csv_button.clicked.connect(self.open_csv)
        actions.addWidget(self.csv_button)
        right.addLayout(actions)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        page.addWidget(self.progress)
        self.status = label("Listo para simular.", "muted", True)
        page.addWidget(self.status)

    def _parameters_changed(self, *_):
        self.loss_slider.blockSignals(True)
        self.loss_slider.setValue(round(self.loss_spin.value()))
        self.loss_slider.blockSignals(False)
        c = self.config
        k = math.floor(c.packet_count * self.loss_spin.value() / 100 + 0.5)
        self.estimate.setText(f"Se borrarán {k} de {c.packet_count} paquetes.\nPérdida efectiva: {100 * k / c.packet_count:.2f} %.")
        self.config_label.setText(f"{c.image_width} × {c.image_height} px · parches de {c.patch_size} × {c.patch_size}\n{c.latent_dim} valores latentes por paquete")
        self._invalidate()

    def _invalidate(self, *_):
        if self.busy:
            return
        self.last_output = None
        self.report = None
        self.folder_button.setEnabled(False)
        self.csv_button.setEnabled(False)
        self.packet_table.setRowCount(0)
        for value in self.metric_values:
            value.setText("—")
        for panel in self.panels[1:]:
            panel.clear()
        self.saved_label.setText("Las imágenes aparecerán al terminar la simulación.")
        self.progress.setValue(0)
        self.status.setText("Listo para simular con los parámetros seleccionados.")

    def _show_source(self):
        source = self.source if self.source is not None else ROOT / "resultados" / "demo" / "entrada_sintetica.png"
        if source.is_file():
            self.panels[0].set_image(source)
        else:
            self.panels[0].clear("Se generará un patrón de prueba al ejecutar")
        self.source_label.setText(self.source.name if self.source is not None else "Patrón geométrico de prueba")
        self.source_label.setToolTip(str(self.source) if self.source is not None else "Entrada sintética incluida; no requiere una imagen externa.")

    def set_source(self, path):
        """Carga y verifica una selección antes de cambiar el estado visible."""
        if self.busy:
            return
        candidate = Path(path).resolve()
        if QPixmap(str(candidate)).isNull():
            raise ValueError("No se pudo abrir la imagen. Selecciona un archivo PNG, JPG, BMP o TIFF válido.")
        self.source = candidate
        self._invalidate()
        self._show_source()

    def choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Seleccionar imagen", str(ROOT),
                                             "Imágenes (*.png *.jpg *.jpeg *.bmp *.tif *.tiff *.webp);;Todos los archivos (*)")
        if path:
            try:
                self.set_source(path)
            except ValueError as exc:
                QMessageBox.warning(self, "Imagen no válida", str(exc))

    def use_synthetic(self):
        if not self.busy:
            self.source = None
            self._invalidate()
            self._show_source()

    def choose_config(self):
        path, _ = QFileDialog.getOpenFileName(self, "Seleccionar configuración", str(ROOT), "Configuración JSON (*.json)")
        if path:
            try:
                config = ModelConfig.from_json(Path(path))
            except (OSError, ValueError, TypeError) as exc:
                QMessageBox.warning(self, "Configuración no válida", str(exc))
                return
            self.config_path = Path(path).resolve()
            self.config = config
            self._parameters_changed()

    def set_checkpoint(self, path):
        if self.busy:
            return
        from .checkpoints import load_checkpoint
        model, info = load_checkpoint(Path(path))
        self.config = model.config
        self.checkpoint_path = Path(path).resolve()
        self.model_info = info
        self.model_label.setText(f"Modelo entrenado · época {info['epoch']}\n{info['scope']}")
        self.model_label.setToolTip(str(self.checkpoint_path))
        self.notice.setText(f"Modelo entrenado: {info['scope']}. Las conclusiones experimentales requieren la evaluación posterior.")
        self.panels[1].layout().itemAt(1).widget().setText("Referencia · modelo entrenado")
        self.panels[2].layout().itemAt(1).widget().setText("Salida del receptor · modelo entrenado")
        self.config_button.setEnabled(False)
        self.seed_input.setToolTip("Semilla del canal. Los pesos del modelo entrenado permanecen fijos.")
        self._parameters_changed()

    def choose_checkpoint(self):
        path, _ = QFileDialog.getOpenFileName(self, "Seleccionar modelo entrenado", str(ROOT / "modelos"), "Modelo PyTorch (*.pt)")
        if path:
            try:
                self.set_checkpoint(path)
            except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
                QMessageBox.warning(self, "Modelo no válido", str(exc))

    def use_initial_weights(self):
        if self.busy:
            return
        self.checkpoint_path = None
        self.model_info = None
        self.config = ModelConfig.from_json(self.config_path)
        self.model_label.setText("Pesos iniciales sin entrenar")
        self.config_button.setEnabled(True)
        self.notice.setText("Modelo sin entrenar: las reconstrucciones muestran el flujo del sistema. La calidad se evaluará después del entrenamiento.")
        self.panels[1].layout().itemAt(1).widget().setText("Referencia · pesos iniciales")
        self.panels[2].layout().itemAt(1).widget().setText("Salida del receptor · pesos iniciales")
        self._parameters_changed()

    def open_training(self):
        from .training_gui import TrainingDialog
        dialog = TrainingDialog(self)
        dialog.exec()

    def _validate_seed(self):
        text = self.seed_input.text().strip()
        if not text.isascii() or not text.isdecimal() or not 0 <= int(text) <= 2**32 - 1:
            raise ValueError("La semilla debe ser un entero entre 0 y 4 294 967 295.")
        return int(text)

    def start_simulation(self):
        if self.busy:
            return
        try:
            seed = self._validate_seed()
            # Vuelve a leer el archivo: evita mostrar una configuración desactualizada.
            if self.checkpoint_path is None:
                self.config = ModelConfig.from_json(self.config_path)
            self._parameters_changed()
            self.output_root.mkdir(parents=True, exist_ok=True)
        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Revisa los parámetros", str(exc))
            return
        self.run_output = self.output_root / (datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6])
        python = Path(sys.executable)
        if sys.platform == "win32":
            python = python.with_name("python.exe")  # Salida capturable aunque la GUI use pythonw.exe.
        arguments = [str(ROOT / "demo.py"),
                     "--tasa-perdida", str(self.loss_spin.value() / 100), "--semilla", str(seed),
                     "--salida", str(self.run_output)]
        if self.checkpoint_path is not None:
            arguments += ["--checkpoint", str(self.checkpoint_path)]
        else:
            arguments += ["--config", str(self.config_path)]
        if self.source is not None:
            arguments += ["--imagen", str(self.source)]
        self.log.clear()
        status = "modelo entrenado" if self.checkpoint_path else "pesos iniciales sin entrenar"
        self.log.appendPlainText(f"Iniciando el sistema CNN-JSCC con {status}.\n")
        self.cancelled = False
        if self.process is not None:
            self.process.deleteLater()
        self.process = QProcess(self)
        self.process.setWorkingDirectory(str(ROOT))
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        environment = QProcessEnvironment.systemEnvironment()
        environment.insert("PYTHONIOENCODING", "utf-8")
        environment.insert("PYTHONUNBUFFERED", "1")
        self.process.setProcessEnvironment(environment)
        self.process.readyReadStandardOutput.connect(self._read_log)
        self.process.finished.connect(self._finished)
        self.process.errorOccurred.connect(self._process_error)
        self.controls.setEnabled(False)
        self.run_button.setEnabled(False)
        self.run_button.setText("Simulando…")
        self.cancel_button.setEnabled(True)
        self.progress.setRange(0, 0)
        self.status.setText("Procesando imagen y paquetes. Puedes consultar la pestaña Registro.")
        self.process.start(str(python), arguments)

    def _read_log(self):
        if self.process is not None:
            text = bytes(self.process.readAllStandardOutput()).decode("utf-8", errors="replace")
            if text:
                cursor = self.log.textCursor()
                cursor.movePosition(cursor.MoveOperation.End)
                cursor.insertText(text)
                self.log.setTextCursor(cursor)
                self.log.ensureCursorVisible()

    def _restore_controls(self):
        self.controls.setEnabled(True)
        self.config_button.setEnabled(self.checkpoint_path is None)
        self.run_button.setEnabled(True)
        self.run_button.setText("Ejecutar simulación")
        self.cancel_button.setEnabled(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)

    def _process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self._restore_controls()
            self.status.setText("No se pudo iniciar Python. Consulta el Registro.")
            self.log.appendPlainText(self.process.errorString())
            self.tabs.setCurrentIndex(2)

    def _finished(self, exit_code, _exit_status):
        self._read_log()
        self._restore_controls()
        if self.cancelled:
            self.status.setText("Simulación detenida. La carpeta de esta ejecución puede contener archivos parciales.")
            return
        if exit_code != 0:
            self.status.setText("La simulación no terminó. Consulta el error en la pestaña Registro.")
            self.tabs.setCurrentIndex(2)
            return
        try:
            self.load_results(self.run_output)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.status.setText("No se pudieron cargar los resultados. Consulta el Registro.")
            self.log.appendPlainText(str(exc))
            self.tabs.setCurrentIndex(2)

    def load_results(self, directory):
        directory = Path(directory)
        report = json.loads((directory / "registro_ejecucion.json").read_text(encoding="utf-8"))
        if not all(report["verificaciones"].values()):
            raise ValueError("La ejecución contiene verificaciones fallidas.")
        names = ["entrada_procesada.png", "reconstruccion_sin_perdidas.png",
                 "reconstruccion_con_perdidas.png", "mascara_recepcion.png"]
        for i, name in enumerate(names):
            self.panels[i].set_image(directory / name, nearest=i == 3)
        for widget, value in zip(self.metric_values, (
            report["total_paquetes"], report["paquetes_recibidos"], report["paquetes_borrados"],
            f'{100 * report["tasa_efectiva"]:.2f} %',
        )):
            widget.setText(str(value))
        with (directory / "trazabilidad_paquetes.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        self.packet_table.setRowCount(len(rows))
        for row_index, packet in enumerate(rows):
            received = packet["recibido"] == "1"
            values = [packet[k] for k in ("packet_id", "fila", "columna", "y_inicio", "x_inicio", "payload_bytes")]
            values.append("Recibido" if received else "Perdido")
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if column == 6:
                    item.setForeground(QColor("#087e80" if received else "#b34536"))
                self.packet_table.setItem(row_index, column, item)
        self.report = report
        self.last_output = directory
        self.saved_label.setText(f"Guardado en: {directory.name}")
        self.saved_label.setToolTip(str(directory))
        self.folder_button.setEnabled(True)
        self.csv_button.setEnabled(True)
        self.progress.setValue(1)
        checks = len(report["verificaciones"])
        status = "modelo entrenado" if report.get("entrenamiento_realizado") else "pesos iniciales sin entrenar"
        self.status.setText(f"Simulación completada · {checks}/{checks} verificaciones correctas · {status}.")
        self.tabs.setCurrentIndex(0)

    def cancel_simulation(self):
        if self.busy:
            self.cancelled = True
            self.cancel_button.setEnabled(False)
            self.status.setText("Deteniendo la simulación…")
            self.process.kill()

    def open_results(self):
        if self.last_output is not None:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.last_output)))

    def open_csv(self):
        if self.last_output is not None:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.last_output / "trazabilidad_paquetes.csv")))

    def closeEvent(self, event):
        if self.busy:
            answer = QMessageBox.question(self, "Simulación en curso", "¿Detener la simulación y cerrar la ventana?")
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            self.cancelled = True
            self.process.kill()
            self.process.waitForFinished(2000)
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Laboratorio CNN-JSCC")
    app.setFont(QFont("Segoe UI", 10))
    window = MainWindow()
    available = app.primaryScreen().availableGeometry()
    window.resize(min(window.width(), available.width() - 40), min(window.height(), available.height() - 60))
    window.show()
    return app.exec()
