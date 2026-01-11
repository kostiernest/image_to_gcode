"""
The main module for projects api.
"""
from os import PathLike
from logging import Logger, getLogger
from numpy.typing import NDArray
from numpy import arange
from app.core.gcode_convert import convert_path_to_gcode
from app.core.image_analyzing import get_image_type_by_heuristics
from app.core.io_utils import load_image, export_gcode, validate_image_path, validate_gcode_path
from app.core.path_finding import get_path_tsp, get_path_duration_s
from app.core.preprocess import image_to_grayscale_u8, binarize_image
from app.core.printer_config import get_configuration
from app.core.simplification import get_rid_vector_parts_p
from app.core.vectorization import vectorize_image, analyze_vector_parts
from app.enums import ImageFittingMode, ImageTypes
from app.enums import Printer
from app.dt_classes import PrinterConfiguration, VectorPart, AnalyzedVectorPart, ProcessedImage

# Logger of module
logger: Logger = getLogger(__name__)


def _document_path(processed_image: ProcessedImage,
                   printer: Printer,
                   printer_configuration: PrinterConfiguration,
                   output_path: str | PathLike[str],
                   target_duration: float,
                   fitting_mode: ImageFittingMode) -> None:
    """
    Path of proceeding gcode converting dedicated  especially for documents.
    Args:
        processed_image(ProcessedImage): Processed image.
        printer(Printer): Printer.
        printer_configuration(PrinterConfiguration): Printer configuration.
        output_path(str | PathLike[str]): Output path.
        target_duration(float): Target duration in seconds.
        fitting_mode(ImageFittingMode): Image fitting mode.
    Raises:
        RuntimeError: If it is impossible to print document in target time.

    Returns:
        Returns nothing.
    """

    # To vectorize image we firstly need to binarize image
    bin_image: NDArray = binarize_image(processed_image.gray_scale_image, ImageTypes.DOCUMENT)
    logger.debug("Image is binarized.")
    processed_image.binary_image = bin_image

    # Vectorizing
    vector_parts: list[VectorPart] = vectorize_image(bin_image, ImageTypes.DOCUMENT)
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
    logger.debug(processed_image.__str__())

    # Finding the best path possible
    logger.debug("Next step is to find the best path possible.")
    path: list[tuple[int, int, int]] = get_path_tsp(processed_image.analyzed_vector_parts, (0.0, 0.0))

    total_path_duration: float = get_path_duration_s(processed_image.analyzed_vector_parts, printer_configuration, path, (0.0,0.0))

    logger.debug(f"Printing following the best part using \"{printer.value}\" will take {total_path_duration:.2f} seconds.")

    if total_path_duration > target_duration:
        raise RuntimeError(f"It is impossible to print document in target time."
                           f" Using the best path and this exact printer \"{printer.value}\""
                           f" you will need at-least {total_path_duration:.2f} seconds to print"
                           f" such document versus your target {target_duration:.2f} seconds.")

    gcode: str = convert_path_to_gcode(processed_image, printer_configuration, path)
    logger.debug(f"Path successfully converted to gcode. Exporting to {output_path}")

    # Exporting
    export_gcode(output_path, gcode)
    logger.debug(f"Gcode successfully exported to {output_path}")


def _lineart_path(processed_image: ProcessedImage,
                  printer: Printer,
                  printer_configuration: PrinterConfiguration,
                  output_path: str | PathLike[str],
                  target_duration: float,
                  fitting_mode: ImageFittingMode) -> None:
    """
    Path of proceeding gcode converting dedicated especially for lineart.
    Args:
        processed_image(ProcessedImage): Processed image.
        printer(Printer): Printer.
        printer_configuration(PrinterConfiguration): Printer configuration.
        output_path(str | PathLike[str]): Output path.
        target_duration(float): Target duration in seconds.
        fitting_mode(ImageFittingMode): Image fitting mode.
    Raises:
        RuntimeError: If it is impossible to print lineart in target time.

    Returns:
        Returns nothing.
    """

    # To vectorize image we firstly need to binarize image
    bin_image: NDArray = binarize_image(processed_image.gray_scale_image, ImageTypes.LINEART)
    logger.debug("Image is binarized.")
    processed_image.binary_image = bin_image

    # Vectorizing
    vector_parts: list[VectorPart] = vectorize_image(bin_image, ImageTypes.LINEART)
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
    logger.debug(processed_image.__str__())

    # Finding the best path possible
    logger.debug("Next step is to find the best path possible.")
    path: list[tuple[int, int, int]] = get_path_tsp(processed_image.analyzed_vector_parts, (0.0, 0.0))

    total_path_duration: float = get_path_duration_s(processed_image.analyzed_vector_parts, printer_configuration, path, (0.0,0.0))

    logger.debug(f"Printing following the best part using \"{printer.value}\" will take {total_path_duration:.2f} seconds.")

    is_found: bool = True
    if total_path_duration > target_duration:

        logger.debug("It seems like we still need to get rid of some elements of image to get everything in time.")
        is_found = False

        # Looking for possibility to get rid of some parts
        for percent in arange(1, 15, 2.5):
            logger.debug(f"Getting rid of {percent:.2f} percents of the least important parts.")
            parts: list[AnalyzedVectorPart] = get_rid_vector_parts_p(processed_image.analyzed_vector_parts, percent)

            path: list[tuple[int, int, int]] = get_path_tsp(parts, (0.0, 0.0))

            total_path_duration: float = get_path_duration_s(parts, printer_configuration, path, (0.0, 0.0))

            if total_path_duration < target_duration:
                is_found = True
                # Reassigning
                processed_image.analyzed_vector_parts = parts
                total_ink_area: float = processed_image.get_ink_total_area()
                estimated_draw_time: float = processed_image.get_rough_draw_time_estimation(printer_configuration)
                processed_image.total_ink_area_mm2 = total_ink_area
                processed_image.draw_time_s = estimated_draw_time

                break

    # If weh haven't found path that satisfies taget time
    if not is_found:
        raise RuntimeError(f"It is impossible to print this lineart in target time."
                           f" Using the best path and this exact printer \"{printer.value}\""
                           f" you will need at-least {total_path_duration:.2f} seconds to print"
                           f" such lineart versus your target {target_duration:.2f} seconds.")

    gcode: str = convert_path_to_gcode(processed_image, printer_configuration, path)
    logger.debug(f"Path successfully converted to gcode. Exporting to {output_path}")

    # Exporting
    export_gcode(output_path, gcode)
    logger.debug(f"Gcode successfully exported to {output_path}")


def _photo_path(processed_image: ProcessedImage,
                printer: Printer,
                printer_configuration: PrinterConfiguration,
                output_path: str | PathLike[str],
                target_duration: float,
                fitting_mode: ImageFittingMode) -> None:
    """
    Path of proceeding gcode converting dedicated especially for photo.
    Args:
        processed_image(ProcessedImage): Processed image.
        printer(Printer): Printer.
        printer_configuration(PrinterConfiguration): Printer configuration.
        output_path(str | PathLike[str]): Output path.
        target_duration(float): Target duration in seconds.
        fitting_mode(ImageFittingMode): Image fitting mode.
    Raises:
        RuntimeError: If it is impossible to print photo in target time.

    Returns:
        Returns nothing.
    """

    path: list[tuple[int, int, int]] = None
    total_path_duration: float = None
    is_found: bool = False

    # Looking for suiting binarization level
    logger.debug("We will be looking got the most suiting binarization level for this photo."
                 "Or at-least the one that satisfies target duration.")
    for binarization_level in range(4):

        logger.debug(f"Binarization level: {binarization_level+1}")

        # To vectorize image we firstly need to binarize image
        bin_image: NDArray = binarize_image(processed_image.gray_scale_image, ImageTypes.PHOTO, binarization_level)
        logger.debug("Image is binarized.")
        processed_image.binary_image = bin_image

        # Vectorizing
        vector_parts: list[VectorPart] = vectorize_image(bin_image, ImageTypes.PHOTO)

        # If during vectorization of binarization we end up with situation there no vector parts remain
        if not vector_parts:
            continue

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
        logger.debug(processed_image.__str__())

        # Finding the best path possible
        logger.debug("Next step is to find the best path possible.")
        path: list[tuple[int, int, int]] = get_path_tsp(processed_image.analyzed_vector_parts, (0.0, 0.0))

        total_path_duration: float = get_path_duration_s(processed_image.analyzed_vector_parts, printer_configuration, path, (0.0,0.0))

        logger.debug(f"Printing following the best part using \"{printer.value}\" will take {total_path_duration:.2f} seconds.")

        if total_path_duration < target_duration:
            is_found = True
            break

        logger.debug("It seems like we still need to get rid of some elements of image to get everything in time.")

        # Looking for possibility to get rid of some parts
        for percent in arange(1, 15, 2.5):
            logger.debug(f"Getting rid of {percent:.2f} percents of the least important parts.")

            parts: list[AnalyzedVectorPart] = get_rid_vector_parts_p(processed_image.analyzed_vector_parts, percent)

            path: list[tuple[int, int, int]] = get_path_tsp(parts, (0.0, 0.0))

            total_path_duration: float = get_path_duration_s(parts, printer_configuration, path, (0.0, 0.0))

            if total_path_duration < target_duration:
                is_found = True

                # Reassigning
                processed_image.analyzed_vector_parts = parts
                total_ink_area: float = processed_image.get_ink_total_area()
                estimated_draw_time: float = processed_image.get_rough_draw_time_estimation(printer_configuration)
                processed_image.total_ink_area_mm2 = total_ink_area
                processed_image.draw_time_s = estimated_draw_time

                break

        # If we found suiting path
        if is_found:
            break

    # If weh haven't found path that satisfies taget time
    if not is_found:
        raise RuntimeError(f"It is impossible to print this photo in target time."
                           f" Using the best path and this exact printer \"{printer.value}\""
                           f" you will need at-least {total_path_duration:.2f} seconds to print "
                           f"such photo versus your target {target_duration:.2f} seconds.")

    gcode: str = convert_path_to_gcode(processed_image, printer_configuration, path)
    logger.debug(f"Path successfully converted to gcode. Exporting to {output_path}")

    # Exporting
    export_gcode(output_path, gcode)
    logger.debug(f"Gcode successfully exported to {output_path}")


def image_to_gcode(image_path: str | PathLike[str],
                   output_path: str | PathLike[str],
                   printer: Printer,
                   fitting_mode: ImageFittingMode = ImageFittingMode.INSIDE,
                   target_duration: float = 900) -> None:

    # Validating paths at the very beginning
    validate_image_path(image_path)
    output_path: PathLike[str] = validate_gcode_path(output_path)

    if target_duration <= 0:
        raise ValueError("Target duration cannot be less or equal to zero.")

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

    # And here we have different scenarios according to which image type we have.
    match processed_image.image_type:
        case ImageTypes.DOCUMENT:
            # For document type we have no other options but to try printing everything, because we cannot simplify text.
            # It will unreadable or will lose its original meaning. So if we can't print it in target time, we just return exception
            # I will call it "document path".
            logger.debug("So we will proceed with \"document path\".")
            _document_path(processed_image,
                           printer,
                           printer_configuration,
                           output_path,
                           target_duration,
                           fitting_mode)
        case ImageTypes.LINEART:
            # Lineart is something close to but this time we will weight each path part and get rid of maximum 30% of the lightest.
            # If after getting rid of them we still cant print image in specified time, we return exception
            # I will call it "lineart path"
            logger.debug("So we will proceed with \"lineart path\".")
            _lineart_path(processed_image,
                           printer,
                           printer_configuration,
                           output_path,
                           target_duration,
                           fitting_mode)
        case ImageTypes.PHOTO:
            # And for photo we have approach that a bit similar to lineart's one, but this time we add another layer.
            # For lineart we are trying to get rid of some parts to make it satisfy target time. For photos, we do the same,
            # but additionally we try different binarization presets. From the one that saves a lof of details to the 'last hope' one.
            # I will call it "photo path"
            logger.debug("So we will proceed with \"photo path\".")
            _photo_path(processed_image,
                        printer,
                        printer_configuration,
                        output_path,
                        target_duration,
                        fitting_mode)



if __name__ == "__main__":
    pass