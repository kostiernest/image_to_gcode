"""
Module for everything that goes with analyzing vector part after image vectorization.
"""
from logging import Logger, getLogger
from numpy.typing import NDArray
from numpy.linalg import norm
from shapely.geometry import Polygon
from app.core.printer_config import get_work_area_without_margins
from app.core.vectorization import get_vector_parts_from_curves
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


def is_vector_part_closed(v_points: NDArray, tolerance: float = 1e-6) -> bool:
    """
    Controls if the part's polyline is close with given tolerance.
    Args:
        v_points(NDArray): Points of the vector part.
        tolerance(float): Tolerance.

    Returns:
        bool: True if the vector part is close with given tolerance.
    """

    # Because it is impossible with less than three points.
    if len(v_points) < 3:
        return False

    diff: float = norm(v_points[0] - v_points[-1])

    if diff <= tolerance:
        return True

    return False


#def get_vector_part_center_point(part: VectorPart, is_closed: bool) -> tuple[float, float]:
#    """
#    Get center point of the vector part.
#    Args:
#        part(VectorPart): Vector part.
#        is_closed(bool): True if the vector part is closed. Otherwise, False.
#
#    Returns:
#        tuple[float, float]: Center point of the vector part.
#
#    """
#
#    # If vector part is not closed we use specif approach to get its center point
#    if not is_closed:
#
#
#def analyze_vector_parts(vector_parts: list[VectorPart],
#                         image: NDArray,
#                         printer_config: PrinterConfiguration,
#                         fitting_mode: ImageFittingModes) -> list[AnalyzedVectorPart]:
#    """
#    Analyzes all vector parts and gets info about their length, area, drawing_time and all point in mm.
#    Stores it in the list and then returns it.
#    Args:
#        vector_parts(list[VectorPart]): List of simple vector parts.
#        image(NDArray): Image array.
#        printer_config(PrinterConfiguration): Printer configuration.
#        fitting_mode(ImageFittingModes): Image fitting mode.
#    Raises:
#        ValueError: If image is empty or fitting mode is unsupported.
#        RuntimeError: If for some reason it failed to calculate area of vector part.
#    Returns:
#        list[AnalyzedVectorPart]: List of analyzed vector parts.
#    """
#
#
#
#    # Firstly we get ratio
#    ratio: float = get_ratio_mm_px(image          = image,
#                                   printer_config = printer_config,
#                                   fitting_mode   = fitting_mode)
#
#    # Finding total time it takes printer to raise and lower pen
#    up_down_total_time_s: float = printer_config.lift_up_s + printer_config.lift_down_s
#
#    analyzed_parts: list[AnalyzedVectorPart] = []
#
#    for part in vector_parts:
#        # Getting points in mm
#        points_mm = part.points * ratio
#
#        # Getting length in mm
#        length_mm = part.length_px * ratio
#
#        # Getting bounding box in mm
#        bounding_box_mm: dict[str, tuple[float,float]] = {
#            key: (float(coord[0] * ratio), float(coord[1] * ratio))
#            for key, coord in part.bounding_box.items()}
#
#        # Getting area in mm
#        area_mm: float = 0
#        if part.points.shape[0] >= 3:
#            try:
#                polygon: Polygon = Polygon(part.points)
#                if not polygon.is_empty and polygon.area > 0.0:
#                    area_px_sq: float = float(polygon.area)
#                    area_mm = float(area_px_sq * ratio * ratio)
#            except Exception as e:
#                raise RuntimeError(f"Failed to compute area for part: {type(e).__name__} - {e}")
#
#        # Getting rough prediction of drawing time
#        draw_time_s: float = 0.0
#        if length_mm > 0.0 and printer_config.a_draw_mm_s > 0.0:
#            draw_time_s = float(length_mm / printer_config.a_draw_mm_s + up_down_total_time_s)
#
#        # Deciding if it closed or not
#        is_closed: bool = is_vector_part_closed(part.points)
#
#        # Getting center point of this vector part
#        center_mm: tuple[float, float] = get_vector_part_center_point(part, is_closed)
#
#        analyzed_part: AnalyzedVectorPart = AnalyzedVectorPart(vector_part      = part,
#                                                               points_mm        = points_mm,
#                                                               length_mm        = length_mm,
#                                                               bounding_box_mm  = bounding_box_mm,
#                                                               area_mm          = area_mm,
#                                                               draw_time_s      = draw_time_s,
#                                                               is_closed        = is_closed)
#        analyzed_parts.append(analyzed_part)
#
#    return analyzed_parts















