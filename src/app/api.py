"""
The main module for projects api.
"""
from logging import Logger, getLogger
from os import PathLike
from numpy.typing import NDArray
from app.core.image_loader import load_image
from app.core.preprocess import image_to_grayscale, get_fitted_image, get_image_placement
from app.core.printer_config import get_configuration
from app.enums import ImageFittingModes
from src.app.enums import Printers
from app.dt_classes import PrinterConfiguration, FittedImage

# Logger of module
logger: Logger = getLogger(__name__)


def image_to_gcode(image_path: str | PathLike[str],
                   output_path: str | PathLike[str],
                   target_duration: float,
                   printer: Printers,
                   fitting_mode: ImageFittingModes) -> None:

    # Getting printer configuration according to printer from the parameter
    printer_configuration: PrinterConfiguration = get_configuration(printer)

    # Getting image and transforming it to grayscale
    image: NDArray = load_image(image_path)
    image = image_to_grayscale(image)

    # Preprocessing image by resizing it and fitting in to the working plane
    fitted_image: FittedImage = get_fitted_image(image          = image,
                                                 printer_conf   = printer_configuration,
                                                 fitting_mode   = fitting_mode)
    image_placement: NDArray = get_image_placement(fitted_image)

    print("Aboba")





if __name__ == "__main__":
    pass