import sys
import cv2
from numpy import float64, uint8
from numpy.typing import NDArray
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QApplication, QLabel
from app_gui.gui_classes import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    w = MainWindow()
    w.resize(1200, 600)
    w.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())