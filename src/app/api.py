"""
The main module for projects api.
"""
from logging import Logger, getLogger
from os import PathLike
from numpy.typing import NDArray
from app.core.image_analyzing import get_image_type_by_heuristics
from app.core.image_loader import load_image
from app.core.preprocess import image_to_grayscale_u8, get_fitted_image, get_image_placement, \
    prepare_image_for_binarization, binarize_image
from app.core.printer_config import get_configuration
from app.core.vectorization import vectorize_image
from app.enums import ImageFittingModes, ImageTypes
from app.enums import Printers
from app.dt_classes import PrinterConfiguration, FittedImage, VectorPart, AnalyzedVectorPart, ProcessedImage

# Logger of module
logger: Logger = getLogger(__name__)


def image_to_gcode(image_path: str | PathLike[str],
                   output_path: str | PathLike[str],
                   target_duration: float,
                   printer: Printers,
                   fitting_mode: ImageFittingModes) -> None:

    # Getting printer configuration according to printer from the parameter
    printer_configuration: PrinterConfiguration = get_configuration(printer)

    # Creating object of ProcessedImage class to store everything
    processed_image: ProcessedImage = ProcessedImage()

    # Getting image and transforming it to grayscale
    image: NDArray = load_image(image_path)
    logger.debug(f"Image from {image_path} successfully loaded.")
    processed_image.source_image = image

    gray_scale_image: NDArray = image_to_grayscale_u8(image)
    logger.debug("Image successfully converted to grayscale.")
    processed_image.gray_scale_image = gray_scale_image

    # Deciding what type of image we got
    image_type: ImageTypes = get_image_type_by_heuristics(gray_scale_image)
    logger.debug(f"So, this time we will be working with {image_type.value.lower()}.")
    processed_image.image_type = image_type

    # To vectorize image we firstly need to binarize image
    bin_image: NDArray = binarize_image(image, image_type)
    logger.debug("Image is binarized.")
    processed_image.binary_image = bin_image

    # Vectorizing
    vector_parts: list[VectorPart] = vectorize_image(image, image_type)
    logger.debug("Image successfully vectorized.")

    # Analyzing vector parts
    analyzed_vector_parts: list[AnalyzedVectorPart] = analyze_vector_parts(vector_parts     = vector_parts,
                                                                           image            = image,
                                                                           printer_config   = printer_configuration,
                                                                           fitting_mode     = fitting_mode)
    logger.debug("Parts of vectorized image analyzed successfully.")


    # Preprocessing image by resizing it and fitting in to the working plane
    fitted_image: FittedImage = get_fitted_image(image          = image,
                                                 printer_conf   = printer_configuration,
                                                 fitting_mode   = fitting_mode)
    image_placement: NDArray = get_image_placement(fitted_image)






if __name__ == "__main__":
    pass