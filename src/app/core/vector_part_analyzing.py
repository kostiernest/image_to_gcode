"""
Module for everything that goes with analyzing vector part after image vectorization.
"""
from logging import Logger, getLogger
from numpy.typing import NDArray
from app.core.geometry import get_ratio_mm_px, is_vector_part_closed, get_polygon_center, get_polyline_center, get_stroke_area
from app.dt_classes import PrinterConfiguration, VectorPart, AnalyzedVectorPart
from app.enums import ImageFittingModes

# Logger of module
logger: Logger = getLogger(__name__)


def get_vector_part_center_point(points_mm: NDArray, bb: dict[str, tuple[float, float]], is_closed: bool) -> tuple[float, float]:
    """
    Get center point of the vector part.
    Args:
        points_mm(NDArray): Points of vector part in mm.
        bb(dict[str, tuple[float, float]]): Bounding box of vector part in mm.
        is_closed(bool): True if the vector part is closed. Otherwise, False.

    Returns:
        tuple[float, float]: Center point of the vector part.
    """

    # We have two different approaches according to if vector part is closed and if it isn't

    # If it is closed we will be finding polygon center
    if is_closed:
        return get_polygon_center(points_mm, bb)

    return get_polyline_center(points_mm)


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
    ratio: float = get_ratio_mm_px(image           = image,
                                    printer_config = printer_config,
                                    fitting_mode   = fitting_mode)

    # Finding total time it takes printer to raise and lower pen
    up_down_total_time_s: float = printer_config.lift_up_s + printer_config.lift_down_s

    analyzed_parts: list[AnalyzedVectorPart] = []


    for part in vector_parts:

        # Getting points in mm
        points_mm = part.points * ratio

        # Then we decide if this part is closed, or it isn't
        is_closed: bool = is_vector_part_closed(points_mm)

        # Getting length in mm
        length_mm = part.length_px * ratio

        # Getting bounding box in mm
        bounding_box_mm: dict[str, tuple[float,float]] = {
            key: (float(coord[0] * ratio), float(coord[1] * ratio))
            for key, coord in part.bounding_box.items()}

        # Getting ink area in mm^2
        area_mm: float = get_stroke_area(points_mm, printer_config.pen_width_mm)

        # Getting rough prediction of drawing time
        draw_time_s: float = 0.0
        if length_mm > 0.0 and printer_config.a_draw_mm_s > 0.0:
            draw_time_s = float(length_mm / printer_config.a_draw_mm_s + up_down_total_time_s)

        # Getting center point of this vector part
        center_mm: tuple[float, float] = get_vector_part_center_point(points_mm, bounding_box_mm, is_closed)

        analyzed_part: AnalyzedVectorPart = AnalyzedVectorPart(vector_part      = part,
                                                               points_mm        = points_mm,
                                                               length_mm        = length_mm,
                                                               bounding_box_mm  = bounding_box_mm,
                                                               ink_area_mm2     = area_mm,
                                                               draw_time_s      = draw_time_s,
                                                               is_closed        = is_closed,
                                                               is_hole          = part.is_hole,
                                                               center_mm        = center_mm,
                                                               start_point_mm   = (points_mm[0, 0], points_mm[0, 1]),
                                                               end_point_mm     = (points_mm[-1, 0], points_mm[-1, 1]))
        analyzed_parts.append(analyzed_part)

    return analyzed_parts















