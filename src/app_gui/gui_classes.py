"""
Module for classes used in project's gui.
"""
import cv2
from numpy import float64, uint8
from numpy.typing import NDArray
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Qt
from PySide6.QtGui import QImage, QPixmap, QResizeEvent
from PySide6.QtWidgets import QWidget, QLineEdit, QPushButton, QDoubleSpinBox, QComboBox, QVBoxLayout, QLabel, \
    QGridLayout, QFileDialog, QMessageBox, QSizePolicy, QHBoxLayout
from app.api import image_to_gcode
from app.enums import Printer, ImageFittingMode
from app_gui.gui_dt_classes import ApiParams

# Some additional helping functions

def _convert_ndarray_to_qpmap(image: NDArray[float64 | uint8]) -> QPixmap:
    """
    Converts image in numpy array format to QPixmap that will be used in QLabel.
    Args:
        image(NDArray[float64 | uint8]): Image array.

    Returns:
        QPixmap: QPixmap instance with image data in it.
    """

    # If image is empty
    if image is None:
        return QPixmap()

    # For grayscale of binarized
    if image.ndim == 2:
        image_height, image_width = image.shape
        qimage: QImage = QImage(image.data,
                                image_width,
                                image_height,
                                image_width,
                                QImage.Format_Grayscale8)
        return QPixmap.fromImage(qimage.copy())

    # In other cases
    elif image.ndim == 3 and image.shape[2] == 3:

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        image_height, image_width, ch = rgb.shape
        bytes_per_line = ch * image_width
        qimage: QImage = QImage(rgb.data,
                                image_width,
                                image_height,
                                bytes_per_line,
                                QImage.Format_RGB888)

        return QPixmap.fromImage(qimage.copy())

    return QPixmap()


def _set_pixmap_scaled(label: QLabel, px_map: QPixmap) -> None:
    """
    Sets QPixmap into QLabel scaled by the current sized of label.
    Args:
        label(QLabel): Target label.
        px_map(QPixmap): Destination map.

    Returns:
        Returns nothing.
    """

    # If empty
    if px_map.isNull():
        label.setPixmap(QPixmap())
        return

    # Smooth scale into label size
    scaled = px_map.scaled(label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    label.setPixmap(scaled)


# Classes

class ConvertationWorker(QObject):
    """
    Class for worker-objects that will be dedicated to convertation in separate thread.
    """

    finished: Signal = Signal(bool, str)  # Finish signal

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

        self.btn_inp.clicked.connect(self.pick_input)
        self.btn_out.clicked.connect(self.pick_output)
        self.btn_start.clicked.connect(self.start)


    def pick_input(self) -> None:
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


    def pick_output(self) -> None:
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


    def start(self) -> None:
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


class ResultsPage(QWidget):
    """
    Page for results.
    """
    restart_requested: Signal = Signal() # Signal for restart
    exit_requested: Signal = Signal()    # Signal for exit

    def __init__(self, parent: QImage | None = None):
        """
        Constructor for instances of ResultsPage class.
        Args:
            parent(QImage | None): Images (source/grayscale/bin_image)
        """
        super().__init__(parent)

        self.label_source: QLabel = QLabel("Source")
        self.label_gray: QLabel  = QLabel("Grayscale")
        self.label_bin: QLabel = QLabel("Binarized")

        # Labels for each image
        for label in (self.label_source, self.label_gray, self.label_bin):
            label.setAlignment(Qt.AlignCenter)
            label.setMinimumHeight(200)
            label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            label.setStyleSheet("QLabel { background: #111; color: #bbb; border: 1px solid #333; }")

        row: QHBoxLayout = QHBoxLayout()
        row.addWidget(self.label_source, 1)
        row.addWidget(self.label_gray, 1)
        row.addWidget(self.label_bin, 1)

        # Status in the middle
        self.status = QLabel("Convertation...")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("QLabel { font-size: 16px; }")

        # Buttons for restart and exit
        self.btn_restart = QPushButton("Restart")
        self.btn_exit = QPushButton("Exit")
        self.btn_restart.setVisible(False)
        self.btn_exit.setVisible(False)

        buttons: QHBoxLayout = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.btn_restart)
        buttons.addWidget(self.btn_exit)
        buttons.addStretch(1)

        layout: QVBoxLayout = QVBoxLayout(self)
        layout.addLayout(row, 1)
        layout.addWidget(self.status)
        layout.addLayout(buttons)

        self.btn_restart.clicked.connect(self.restart_requested.emit)
        self.btn_exit.clicked.connect(self.exit_requested.emit)

        # Maps for images
        self.pix_source: QPixmap = QPixmap()
        self.pix_gray: QPixmap = QPixmap()
        self.pix_bin: QPixmap = QPixmap()

    def set_images(self, source_image, grayscale_image, binarization_image) -> None:
        """
        Sets images to QPixmaps.
        Args:
            source_image(NDArray[float64 | uint8]): Source image.
            grayscale_image(NDArray[float64 | uint8]): Grayscale image.
            binarization_image(NDArray[float64 | uint8]): Binarization image.

        Returns:
            Returns nothing.
        """

        self.pix_source = _convert_ndarray_to_qpmap(source_image)
        self.pix_gray = _convert_ndarray_to_qpmap(grayscale_image)
        self.pix_bin = _convert_ndarray_to_qpmap(binarization_image)
        self._refresh_scaled()

    # Display status functions

    def set_status_running(self) -> None:
        """
        Displays that convertation is going on.
        Returns:
            Returns nothing.
        """
        self.status.setText("Convertation, please wait..")
        self.btn_restart.setVisible(False)
        self.btn_exit.setVisible(False)

    def set_status_done(self, output_path: str) -> None:
        """
        Displays that convertation is done successfully.
        Args:
            output_path(str): Output path.

        Returns:
            Returns nothing.
        """
        self.status.setText(f"Convertation is done. Results exported to:\n{output_path}")
        self.btn_restart.setVisible(True)
        self.btn_exit.setVisible(True)

    def set_status_error(self, err: str) -> None:
        """
        Displays that error has occurred during convertation.
        Args:
            err(str): Error message.
        Returns:
            Returns nothing.

        """
        self.status.setText(f"Error:\n{err}")
        self.btn_restart.setVisible(True)
        self.btn_exit.setVisible(True)

    def clear(self) -> None:
        """
        Clears page. Removes images, reset statuses, hides icons.
        Returns:
             Returns nothing.
        """

        # Hiding buttons
        self.btn_restart.setVisible(False)
        self.btn_exit.setVisible(False)

        # Removing images
        self.pix_source = QPixmap()
        self.pix_gray = QPixmap()
        self.pix_bin = QPixmap()
        self.label_source.setPixmap(QPixmap())
        self.label_gray.setPixmap(QPixmap())
        self.label_bin.setPixmap(QPixmap())

        # Resetting statuses
        self.status.setText("")


    def _refresh_scaled(self) -> None:
        """
        Rescaling images in window after resizing window.
        Returns:
            Returns nothing.
        """
        _set_pixmap_scaled(self.label_source, self.pix_source)
        _set_pixmap_scaled(self.label_gray, self.pix_gray)
        _set_pixmap_scaled(self.label_bin, self.pix_bin)


    def resizeEvent(self, event: QResizeEvent) -> None:
        """
        Resize events that is used when gui window resizing happens.
        Args:
            event(QResizeEvent): Resize event.

        Returns:
            Returns nothing.
        """

        super().resizeEvent(event)
        self._refresh_scaled()