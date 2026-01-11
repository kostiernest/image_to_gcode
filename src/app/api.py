"""
The main module for projects api.
"""
from logging import Logger, getLogger
from os import PathLike
from src.app.enums import Printers

# Logger of module
logger: Logger = getLogger(__name__)


def image_to_gcode(image_path: str | PathLike[str],
                   output_path: str | PathLike[str],
                   target_duration: float,
                   printer: Printers) -> None:


    print("Aboba")


if __name__ == "__main__":
    pass