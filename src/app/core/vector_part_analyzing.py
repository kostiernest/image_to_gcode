"""
Module for everything that goes with analyzing vector part after image vectorizing.
"""
from logging import Logger, getLogger
from numpy.typing import NDArray
from shapely.geometry import Polygon
from app.core.printer_config import get_work_area_without_margins
from app.dt_classes import PrinterConfiguration, VectorPart, AnalyzedVectorPart
from app.enums import ImageFittingModes

# Logger of module
logger: Logger = getLogger(__name__)


def get_ratio_mm_px(image: NDArray, printer_config: PrinterConfiguration, fitting_mode: ImageFittingModes) -> float:
    """
    Get mm per px ratio according to printer configuration and image resolution.
    Args:
        image(NDArray): Image array.
        printer_config(PrinterConfiguration): Configuration of printer.
        fitting_mode(ImageFittingModes): Fitting mode.

    Raises:
        ValueError: If image is empty. Or fitting mode is unsupported. Or if somehow ratio is negative or equals to 0.

    Returns:
        float: Ratio mm per px.
    """

    if image.size == 0:
        raise ValueError("Empty image.")


    width_mm, height_mm = get_work_area_without_margins(printer_config)

    height_px, width_px = image.shape

    modes: dict[ImageFittingModes, float] = {ImageFittingModes.INSIDE : min(width_mm / width_px, height_mm / height_px),
                                             ImageFittingModes.BY_WIDTH : width_mm / width_px,
                                             ImageFittingModes.BY_HEIGHT : height_mm / height_px}

    ratio: float = modes.get(fitting_mode, None)
    if ratio is None:
        raise ValueError(f"Unsupported fitting mode: {fitting_mode}. Only available: {list(modes.keys())}")

    if ratio <= 0:
        raise ValueError("Ratio suppose to be greater than 0.")

    return ratio


def analyze_vector_parts(vector_parts: list[VectorPart],
                         image: NDArray,
                         printer_config: PrinterConfiguration,
                         fitting_mode: ImageFittingModes) -> list[AnalyzedVectorPart]:
    """
    Analyzes all vector parts and gets info about their length, area, drawing_time and all point in mm.
    Stores it in the list and then returns it.
    Args:
        vector_parts(list[VectorPart]): List of simple vector parts.
        image(NDArray): Image array.
        printer_config(PrinterConfiguration): Printer configuration.
        fitting_mode(ImageFittingModes): Image fitting mode.
    Raises:
        ValueError: If image is empty or fitting mode is unsupported.
        RuntimeError: If for some reason it failed to calculate area of vector part.
    Returns:
        list[AnalyzedVectorPart]: List of analyzed vector parts.
    """



    # Firstly we get ratio
    ratio: float = get_ratio_mm_px(image          = image,
                                   printer_config = printer_config,
                                   fitting_mode   = fitting_mode)

    # Finding total time it takes printer to raise and lower pen
    up_down_total_time_s: float = printer_config.lift_up_s + printer_config.lift_down_s

    analyzed_parts: list[AnalyzedVectorPart] = []

    for part in vector_parts:
        # Getting points in mm
        points_mm = part.points * ratio

        # Getting length in mm
        length_mm = part.length_px * ratio

        # Getting bounding box in mm
        bounding_box_mm: dict[str, tuple[float,float]] = {
            key: (float(coord[0] * ratio), float(coord[1] * ratio))
            for key, coord in part.bounding_box.items()}

        # Getting area in mm
        area_mm: float = 0
        if part.points.shape[0] >= 3:
            try:
                polygon: Polygon = Polygon(part.points)
                if not polygon.is_empty and polygon.area > 0.0:
                    area_px_sq: float = float(polygon.area)
                    area_mm = float(area_px_sq * ratio * ratio)
            except Exception as e:
                raise RuntimeError(f"Failed to compute area for part: {type(e).__name__} - {e}")

        # Getting rough prediction of drawing time
        draw_time_s: float = 0.0
        if length_mm > 0.0 and printer_config.a_draw_mm_s > 0.0:
            draw_time_s = float(length_mm / printer_config.a_draw_mm_s + up_down_total_time_s)

        analyzed_part: AnalyzedVectorPart = AnalyzedVectorPart(vector_part      = part,
                                                               points_mm        = points_mm,
                                                               length_mm        = length_mm,
                                                               bounding_box_mm  = bounding_box_mm,
                                                               area_mm          = area_mm,
                                                               draw_time_s      = draw_time_s)
        analyzed_parts.append(analyzed_part)

    return analyzed_parts















