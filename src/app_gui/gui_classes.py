"""
Module for classes used in project's gui.
"""
from pathlib import Path

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QWidget, QLineEdit, QPushButton, QDoubleSpinBox, QComboBox, QVBoxLayout, QLabel, \
    QGridLayout, QFileDialog, QMessageBox

from app.api import image_to_gcode
from app.enums import Printer, ImageFittingMode
from app_gui.gui_dt_classes import ApiParams


# Classes

class ConvertationWorker(QObject):
    """
    Class for worker-objects that will be dedicated to convertation in separate thread.
    """
    # Signal
    finished: Signal = Signal(bool, str)  # Worker signal

    def __init__(self, params: ApiParams):

        """
        Constructor for instances of class ConvertationWorker.
        Args:
            params(ApiParams): Parameters for API.
        """
        super().__init__()
        self.params = params

    def start_converting(self) -> None:
        """
        Starts convertation of image to gcode using API.
        Raises:
            Exception: If something went wrong sets signal to False with exception description.
        Returns:
            Returns nothing.
        """
        try:
            image_to_gcode(
                image_path      = self.params.input_image_path,
                output_path     = self.params.output_gcode_path,
                target_duration = self.params.target_duration_s,
                printer         = self.params.printer,
                fitting_mode    = self.params.fitting_mode)
            self.finished.emit(True, self.params.output_gcode_path)
        except Exception as e:
            self.finished.emit(False, f"{type(e).__name__}: {e}")


class ConfigPage(QWidget):
    """
    Staring configuration page class. In PySide6 every parge is a separate class.
    """

    start_requested: Signal = Signal(ApiParams) # Signal

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        Constructor for instances of class ConfigPage.
        Args:
            parent(QWidget | None): Widget.
        Returns:
            Returns nothing.
        """
        super().__init__(parent)

        # Input \ Output paths selection
        self.inp_edit: QLineEdit = QLineEdit()
        self.out_edit: QLineEdit = QLineEdit()

        self.btn_inp: QPushButton = QPushButton("Select")
        self.btn_out: QPushButton = QPushButton("Select")

        # Duration
        self.duration: QDoubleSpinBox = QDoubleSpinBox()
        self.duration.setRange(0.1, 999999.0)
        self.duration.setDecimals(1)
        self.duration.setValue(900.0)
        self.duration.setSuffix(" s")

        # Printer
        self.printer: QComboBox = QComboBox()
        for p in Printer:
            self.printer.addItem(p.value, p)

        # Fitting mode
        self.fitting: QComboBox = QComboBox()
        for fm in ImageFittingMode:
            self.fitting.addItem(fm.value, fm)

        # Start button
        self.btn_start: QPushButton = QPushButton("Start convertation")
        self.btn_start.setMinimumHeight(25)

        # Label
        layout: QVBoxLayout = QVBoxLayout(self)
        title: QLabel = QLabel("<h2>Image to GCode</h2>")
        layout.addWidget(title)

        # Grid
        grid: QGridLayout = QGridLayout()
        num: int = 0

        # Adding widgets to the grid

        # Input widget
        grid.addWidget(QLabel("Input image path:"), num, 0)
        grid.addWidget(self.inp_edit, num, 1)
        grid.addWidget(self.btn_inp, num, 2)
        num += 1

        # Output widget
        grid.addWidget(QLabel("Output .gcode path:"), num, 0)
        grid.addWidget(self.out_edit, num, 1)
        grid.addWidget(self.btn_out, num, 2)
        num += 1

        # Target widget
        grid.addWidget(QLabel("Target duration:"), num, 0)
        grid.addWidget(self.duration, num, 1)
        num += 1

        # Printer widget
        grid.addWidget(QLabel("Printer preset:"), num, 0)
        grid.addWidget(self.printer, num, 1)
        num += 1

        # Fitting mode widget
        grid.addWidget(QLabel("Fitting mode:"), num, 0)
        grid.addWidget(self.fitting, num, 1)
        num += 1

        layout.addLayout(grid)
        layout.addStretch(1)
        layout.addWidget(self.btn_start)

        self.btn_inp.clicked.connect(self._pick_input)
        self.btn_out.clicked.connect(self._pick_output)
        self.btn_start.clicked.connect(self._start)

    def _pick_input(self) -> None:
        """
        Opens QFileDialog for selecting input path and stores it.
        Returns:
            Returns nothing.
        """

        # Opening QFileDialog
        path, _ = QFileDialog.getOpenFileName(self,
                                              "Select input image",
                                              "",
                                              "Images (*.png *.jpg *.jpeg, *.tif *.tiff);;All files (*.*)",)
        if path:
            self.inp_edit.setText(path)

    def _pick_output(self) -> None:
        """
        Opens QFileDialog for selecting output path and stores it.
        Returns:
            Returns nothing.
        """

        # Opening QFileDialog
        path, _ = QFileDialog.getSaveFileName(self,
                                              "Gcode export path",
                                              "result.gcode",
                                              "GCode (*.gcode);;All files (*.*)",)
        if path:
            # Updating path by adding .gcode if necessary, but I do that in API as well.
            if not path.lower().endswith(".gcode"):
                path += ".gcode"
            self.out_edit.setText(path)

    def _start(self) -> None:
        """
        Basically start everything after getting all the parameters.
        Validates input, creates ApiConfig dataclass, emits signal start_requested.
        Returns:
            Returns nothing.
        """
        input_path: str = self.inp_edit.text().strip()
        output_path: str = self.out_edit.text().strip()

        # Handling errors with paths
        if not input_path:
            QMessageBox.warning(self, "No input", "Select input image path.")
            return
        if not output_path :
            QMessageBox.warning(self, "No output", "Select output .gcode path.")
            return

        # Validating paths. But I do that in API as well, so it is double validation. I will make it simpler.
        if not Path(input_path).exists():
            QMessageBox.critical(self, "Error", f"Input файл doesn't exist:\n{input_path}")
            return

        out_parent: Path = Path(output_path ).parent
        if not out_parent.exists():
            QMessageBox.critical(self, "Error", f"Output folder doesn't exist:\n{out_parent}")
            return

        params: ApiParams = ApiParams(input_image_path    = input_path,
                                      output_gcode_path   = output_path,
                                      target_duration_s   = float(self.duration.value()),
                                      printer             = self.printer.currentData(),
                                      fitting_mode        = self.fitting.currentData())
        
        self.start_requested.emit(params)


