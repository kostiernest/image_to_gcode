"""
The main module for projects api.
"""
from os import PathLike
from logging import Logger, getLogger
from numpy.typing import NDArray
from app.core.gcode_convert import convert_path_to_gcode
from app.core.image_analyzing import get_image_type_by_heuristics
from app.core.io_utils import load_image, export_gcode, validate_image_path, validate_gcode_path
from app.core.path_finding import get_path_tsp
from app.core.preprocess import image_to_grayscale_u8, binarize_image
from app.core.printer_config import get_configuration
from app.core.vectorization import vectorize_image, analyze_vector_parts
from app.enums import ImageFittingModes, ImageTypes
from app.enums import Printers
from app.dt_classes import PrinterConfiguration, VectorPart, AnalyzedVectorPart, ProcessedImage

# Logger of module
logger: Logger = getLogger(__name__)




def image_to_gcode(image_path: str | PathLike[str],
                   output_path: str | PathLike[str],
                   target_duration: float,
                   printer: Printers,
                   fitting_mode: ImageFittingModes) -> None:

    # Validating paths at the very beginning
    validate_image_path(image_path)
    validate_gcode_path(output_path)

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
    vector_parts: list[VectorPart] = vectorize_image(bin_image, image_type)
    logger.debug("Image successfully vectorized.")
    processed_image.vector_parts = vector_parts

    # Analyzing vector parts
    analyzed_vector_parts: list[AnalyzedVectorPart] = analyze_vector_parts(vector_parts     = vector_parts,
                                                                           image            = bin_image,
                                                                           printer_config   = printer_configuration,
                                                                           fitting_mode     = fitting_mode)
    logger.debug("Parts of vectorized image analyzed successfully.")
    processed_image.analyzed_vector_parts = analyzed_vector_parts

    # Getting additional about processed image
    total_ink_area: float = processed_image.get_ink_total_area()
    estimated_draw_time: float = processed_image.get_rough_draw_time_estimation(printer_configuration)

    processed_image.total_ink_area_mm2 = total_ink_area
    processed_image.draw_time_s = estimated_draw_time

    # Displaying ProcessedImage data before pathfinding stage
    logger.info(processed_image.__str__())

    # Finding the best path possible
    path: list[tuple[int, int, int]] = get_path_tsp(processed_image, (0.0, 0.0))

    gcode: str = convert_path_to_gcode(processed_image, printer_configuration, path)
    logger.info(f"Path successfully converted to gcode. Exporting to {output_path}")

    # Exporting
    export_gcode(output_path, gcode)
    logger.info(f"Gcode successfully exported to {output_path}")


if __name__ == "__main__":
    pass