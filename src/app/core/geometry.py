"""
Module for helping functions taking part in vectorization, analyzing of vector parts, e.t.c
"""
from logging import Logger, getLogger
from numpy import allclose, vstack, diff as ndiff, hypot, cumsum, searchsorted, float64
from numpy.typing import NDArray
from numpy.linalg import norm
from shapely.geometry import Polygon, LineString, CAP_STYLE, JOIN_STYLE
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

    height_px, width_px = image.shape[:2]

    modes: dict[ImageFittingModes, float] = {ImageFittingModes.INSIDE : min(width_mm / width_px, height_mm / height_px),
                                             ImageFittingModes.BY_WIDTH : width_mm / width_px,
                                             ImageFittingModes.BY_HEIGHT : height_mm / height_px}

    ratio: float = modes.get(fitting_mode, None)
    if ratio is None:
        raise ValueError(f"Unsupported fitting mode: {fitting_mode}. Only available: {list(modes.keys())}")

    if ratio <= 0:
        raise ValueError("Ratio suppose to be greater than 0.")

    return ratio


def get_polygon_center(points_mm: NDArray, bounding_box_mm: dict[str, tuple[float, float]] ) -> tuple[float, float]:
    """
    Gets center of the polygon that we acquire by using points of vector part and its bounding box in mm.
    Args:
        points_mm(NDArray): Points of vector part in mm.
        bounding_box_mm(dict[str, tuple[float, float]]): Bounding box of vector part in mm.

    Returns:
        tuple[float, float]: Center point. (x, y)
    """
    if points_mm.shape[0] < 3:
        return get_bounding_box_center(bounding_box_mm)

    # Ensuring that points are closed
    if not (points_mm.shape[0] < 2 or allclose(points_mm[0], points_mm[-1]) ):
        points: NDArray = vstack([points_mm, points_mm[0]])
    else:
        points: NDArray = points_mm.copy()

    polygon: Polygon = Polygon(points)

    # Fixing geometry if necessary
    if not polygon.is_valid and not polygon.is_empty:
        polygon = polygon.buffer(0)

    if polygon.is_empty or (polygon.area < 1e-4):
        return get_bounding_box_center(bounding_box_mm)

    # Getting center
    center = polygon.centroid
    if not polygon.contains(center):
        center = polygon.representative_point()

    return float(center.x), float(center.y)


def get_polyline_center(points_mm: NDArray) -> tuple[float, float]:

    height = points_mm.shape[0]

    # If no points
    if height == 0:
        return 0.0, 0.0

    # If there is only one point - center
    if height == 1:
        return float(points_mm[0, 0]), float(points_mm[0, 1])

    # Getting diffs of every point with its neighbors
    diffs = ndiff(points_mm, axis=0)
    parts_len = hypot(diffs[:, 0], diffs[:, 1])
    total_len: float = parts_len.sum() # Total polyline's length

    if total_len <= 1e-6:
        return  float(points_mm[0, 0]), float(points_mm[0, 1])

    # Getting index of the mid-point
    half: float = total_len * 0.5
    cum_sum = cumsum(parts_len)
    point_index: int = int(searchsorted(cum_sum, half))

    # If index points to the end
    if point_index > parts_len.shape[0]:
        return float(points_mm[-1, 0]), float(points_mm[-1, 1])

    length_before_mid: float = float(cum_sum[point_index - 1]) if point_index > 0 else 0.0
    seg_len = float(parts_len[point_index])
    distance = half - length_before_mid
    segment_share: float = 0.0 if seg_len <= 1e-6 else distance / seg_len

    center_point = points_mm[point_index] + segment_share * (points_mm[point_index + 1] - points_mm[point_index])

    return float(center_point[0]), float(center_point[1])


def is_vector_part_closed(points_mm: NDArray, tolerance_mm: float = 0.05) -> bool:
    """
    Controls if the part's polyline is close with given tolerance.
    Args:
        points_mm(NDArray): Points of the vector part in mm
        tolerance_mm(float): Tolerance in mm.

    Returns:
        bool: True if the vector part is close with given tolerance.
    """

    # Because it is impossible with less than three points.
    if len(points_mm) < 3:
        return False

    diff: float = norm(points_mm[0] - points_mm[-1])

    if diff <= tolerance_mm:
        return True

    return False


def get_stroke_area(points_mm: NDArray, pen_width_mm: float) -> float:
    """
    Getting stroke area.
    Args:
        points_mm(NDArray): Points of the vector part in mm
        pen_width_mm(float): Pen width in mm.

    Returns:
        float: Stroke area.
    """

    # Validating parameters
    if pen_width_mm <= 0.0 or points_mm.shape[0] < 2:
        return 0.0

    line: LineString = LineString(points_mm)

    # If line is too small or empty
    if line.is_empty or line.length <= pen_width_mm * 0.1:
        return 0.0

    # Getting stroke
    stroke = line.buffer(distance   = pen_width_mm * 0.5,
                         cap_style  = CAP_STYLE.round,
                         join_style = JOIN_STYLE.round,
                         resolution = 8)

    if stroke.is_empty:
        return 0.0

    return float(stroke.area)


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

# Everything that goes with bounding box

def get_bounding_box_from_bounds(min_x: float,
                                 min_y: float,
                                 max_x: float,
                                 max_y: float) -> dict[str, tuple[float, float]]:
    """
    Gets you bounding box from bounds.
    Args:
        min_x(float): Min x.
        min_y(float): Min y.
        max_x(float): Max x.
        max_y(float): Max y.

    Returns:
        dict[str, tuple[float, float]]: Bounding box.
    """

    return {"Right_Upper":  (max_x, min_y),
            "Left_Upper":   (min_x, min_y),
            "Right_Lower":  (max_x, max_y),
            "Left_Lower":   (min_x, max_y)}


def get_bounds_from_bounding_box(bb: dict[str, tuple[float, float]]) -> tuple[float, float, float, float]:
    """
    Gets bounds from bounding box.
    Args:
        bb(dict[str, tuple[float, float]]): Bounding box.
    Returns:
        KeyError: If bounding box does not contain keys: "Right_Upper", "Left_Upper", "Right_Lower", "Left_Lower".
    Returns:
        tuple[float, float, float, float]: Bounds in order: min_x, max_x, min_y, max_y.
    """
    possible_keys: list[str] = ["Right_Upper","Left_Upper","Right_Lower", "Left_Lower"]

    if any(value not in possible_keys for value in list(bb.keys())):
        raise KeyError("Wrong keys in 'bb'.")

    return bb["Left_Upper"][0], bb["Right_Upper"][0], bb["Left_Upper"][1], bb["Right_Lower"][1]


def get_bounding_box_center(bb: dict[str, tuple[float, float]]) -> tuple[float, float]:
    """
    Gets center of bounding box.
    Args:
        bb(dict[str, tuple[float, float]]): Bounding box.
    Raises:
        KeyError: If bounding box does not contain keys: "Right_Upper", "Left_Upper", "Right_Lower", "Left_Lower".
    Returns:
        tuple[float, float]: Center of bounding box.
    """

    min_x, max_x, min_y, max_y = get_bounds_from_bounding_box(bb)

    return 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)


def get_bb_from_points(points: NDArray[float64]) -> tuple[float, float, float, float]:
    """
    Gets bounding box using points array.
    Args:
        points(ndarray[float64]): Points array.
    Raises:
         ValueError: Points array must not be empty. Or if points is not 2D array.
    Returns:
        tuple[float, float, float, float]: Bounding box (min_x, min_y, max_x, max_y).
    """

    if points.shape[0] == 0:
        raise ValueError("Points array must not be empty.")

    if points.ndim != 2:
        raise ValueError("Points array must have 2 dimensions.")

    min_x: float = min(points[:, 0])
    max_x: float = max(points[:, 0])
    min_y: float = min(points[:, 1])
    max_y: float = max(points[:, 1])

    return min_x, min_y, max_x, max_y


def get_bb_by_vector_parts(parts: list[VectorPart | AnalyzedVectorPart]) -> tuple[float, float, float, float]:
    """
    Gets bounding box from vector parts or analyzed vector parts
    Args:
        parts(list[VectorPart] | list[AnalyzedVectorPart]): Vector parts.
    Raises:
        ValueError: Vector parts must not be empty. Or points array of any vector part is empty or is not 2D array.
    Returns:
        tuple[float, float, float, float]: Bounding box (min_x, min_y, max_x, max_y).
    """

    if not parts:
        raise ValueError("Vector parts must not be empty.")

    min_x: float = float("inf")
    max_x: float = -1
    min_y: float = float("inf")
    max_y: float = -1

    for part in parts:
        points: NDArray[float64] = part.points if isinstance(part, VectorPart) else part.points_mm
        local_min_x, local_min_y, local_max_x, local_max_y = get_bb_from_points(points)

        if local_min_x < min_x:
            min_x = local_min_x
        if local_min_y < min_y:
            min_y = local_min_y
        if local_max_x > max_x:
            max_x = local_max_x
        if local_max_y > max_y:
            max_y = local_max_y

    return min_x, min_y, max_x, max_y