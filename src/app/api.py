"""
The main module for projects api.
"""
from logging import Logger, getLogger
from os import PathLike
from numpy.typing import NDArray
from app.core.image_loader import load_image
from app.core.printer_config import get_configuration
from src.app.enums import Printers
from app.dt_classes import PrinterConfiguration

# Logger of module
logger: Logger = getLogger(__name__)


def image_to_gcode(image_path: str | PathLike[str],
                   output_path: str | PathLike[str],
                   target_duration: float,
                   printer: Printers) -> None:

    # Getting printer configuration according to printer from the parameter
    printer_configuration: PrinterConfiguration = get_configuration(printer)
    image: NDArray = load_image(image_path)





if __name__ == "__main__":
    pass