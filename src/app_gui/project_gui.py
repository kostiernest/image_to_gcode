import sys
import cv2
from numpy import float64, uint8
from numpy.typing import NDArray
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel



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


def main() -> int:
    pass



if __name__ == "__main__":
    raise SystemExit(main())