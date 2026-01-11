"""
Module for everything will be used to vectorize image.
"""
from logging import Logger, getLogger
from pathlib import Path
from shapely.geometry import LineString, Polygon
from yaml import load as yload, YAMLError, SafeLoader
from numpy import uint32, asarray, float64, diff, hypot, vstack, allclose
from numpy.typing import NDArray
from potrace import Bitmap
from app.core.geometry import get_bounding_box_from_bounds
from app.dt_classes import VectorPart, VectorizationConfig
from app.enums import ImageTypes

# Logger of module
logger: Logger = getLogger(__name__)

#Paths
BASE_DIR: Path = Path(__file__).resolve().parent.parent
CONF_DIR: Path = BASE_DIR / "config" / "vectorization_configs"
CONF_PATHS: dict[ImageTypes, Path] = {ImageTypes.DOCUMENT :  CONF_DIR / "document_vectorization_conf.yaml",
                                      ImageTypes.PHOTO    :  CONF_DIR / "photo_vectorization_conf.yaml",
                                      ImageTypes.LINEART  :  CONF_DIR / "lineart_vectorization_conf.yaml"}

def get_vectorization_config(image_type: ImageTypes) -> VectorizationConfig:
    """
    Gets configuration preset to the vectorization.
    Args:
        image_type(ImageTypes): Enum of image type.
    Raises:
        Exception: If image type with the enum from the parameter does not have configuration preset.
        Or if error acquired while trying to read configuration data.
        Or if values from file somehow do not pass validation of VectorizationConfig.
        TypeError: If values of configuration have wrong types.
        ValueError: If values of configuration have wrong values.

    Returns:
        VectorizationConfig: Configuration of vectorization.
    """

    path: Path = CONF_PATHS.get(image_type, None)

    if path is None:
        raise ValueError("Unsupported image type while reading vectorization configs.")

    try:
        # Reading configuration
        with open(file=path, mode="r", encoding="utf-8") as file:
            config = yload(file, Loader=SafeLoader)

        v_configuration: VectorizationConfig = VectorizationConfig(**config)

    except (YAMLError, TypeError, ValueError) as e:
        logger.critical(f"Error acquired while trying to read vectorization configuration data: {type(e).__name__} - {e}")
        raise e

    return v_configuration


def make_part_from_curve(parent_id: int | None, curve, is_hole: bool) -> VectorPart:
    """
    Transforms data of curve to vector part.
    Args:
        parent_id(int | None): ID of a parent curve.
        curve: Curve from the image.
        is_hole(bool): True if this vector part is a hole, otherwise false.

    Returns:
        VectorPart: Vector part.
    """
    # Points
    points = asarray(curve.tesselate(), dtype=float64)

    # Length
    diffs = diff(points, axis=0)
    seg_lengths = hypot(diffs[:, 0], diffs[:, 1])
    length_px: float = float(seg_lengths.sum())

    # Bounding box
    min_x: float = float(points[:, 0].min())
    max_x: float = float(points[:, 0].max())
    min_y: float = float(points[:, 1].min())
    max_y: float = float(points[:, 1].max())
    bounding_box: dict[str, tuple[float, float]] =\
         get_bounding_box_from_bounds(min_x,min_y,
                                      max_x,max_y)

    part = VectorPart(points          = points,
                      length_px       = length_px,
                      parent_id       = parent_id,
                      bounding_box    = bounding_box,
                      is_hole         = is_hole)

    return part


def get_vector_parts_from_curves(curves) -> list[VectorPart]:
    """
    Transforms data of curves to vector parts list.
    Args:
        curves: All curves found in the image.
    Returns:
        list[VectorPart]: List of vectorized parts of image.
    """
    parts: list[VectorPart] = []

    for parent_id, curve in enumerate(curves, start=0):

        part: VectorPart = make_part_from_curve(parent_id = None,
                                                curve     = curve,
                                                is_hole   = False)
        parts.append(part)
        if hasattr(curve, "children"):
            for child in curve.children:
                part: VectorPart = make_part_from_curve(parent_id  = parent_id,
                                                        curve      = child,
                                                        is_hole    = True)
                parts.append(part)

    return parts


def simplify_vector_part_shapely(part: VectorPart,epsilon: float) -> VectorPart | None:
    """
    Simplifies VectorPart using Shapely LineString.simplify.
    Args:
        part(VectorPart): Original VectorPart.
        epsilon(float): Simplification tolerance in pixels.
    Raises:
        TypeError: If any parameters of VectorPart have wrong types.
        ValueError: If any parameters of VectorPart have unacceptable values.
    Returns:
        VectorPart | None: Simplified VectorPart with simplified geometry, or None.
    """
    if epsilon <= 0.0:
        return part

    points = part.points
    if points.shape[0] < 2:
        return None

    line: LineString = LineString(points)

    if line.is_empty or line.length == 0.0:
        return None

    simplified: LineString = line.simplify(epsilon, preserve_topology=False)

    # Special case if everything collapsed into one point \ nothing
    if simplified.is_empty:
        return None

    coords = asarray(simplified.coords, dtype=float64)

    # Controlling that we are still working with the line with at least two points in it
    if coords.shape[0] < 2:
        return None

    # Creating new simplified VectorPart
    length_px: float = float(simplified.length)
    min_x, min_y, max_x, max_y = simplified.bounds
    bounding_box: dict[str, tuple[float, float]] = get_bounding_box_from_bounds(float(min_x),
                                                                                float(min_y),
                                                                                float(max_x),
                                                                                float(max_y))

    part: VectorPart = VectorPart(points        = coords,
                                  length_px     = length_px,
                                  parent_id     = part.parent_id,
                                  bounding_box  = bounding_box,
                                  is_hole       = part.is_hole)

    return part


def postprocess_vector_parts(parts: list[VectorPart], v_config: VectorizationConfig) -> list[VectorPart]:

    result: list[VectorPart] = []

    # Parsing through parts
    for part in parts:

        if part.length_px < v_config.min_path_length_px:
            continue

        current = part

        # Simplifying if necessary
        if v_config.simplify_epsilon_px > 0.0:
            current = simplify_vector_part_shapely(part, epsilon=v_config.simplify_epsilon_px)

            # Control if simplified part collapsed
            if current is None:
                continue

        # Control area
        if v_config.min_area_px > 0.0:
            points = current.points

            # If points less than 3 - area doesn't exist
            if points.shape[0] < 3:
                continue

            if not allclose(points[0], points[-1]):
                coords_for_area = vstack((points, points[0]))
            else:
                coords_for_area = points

            polygon: Polygon = Polygon(coords_for_area)

            if polygon.is_empty or (not polygon.is_valid) or polygon.area < v_config.min_area_px:
                continue

        result.append(current)

    return result


def vectorize_image(bin_image: NDArray, image_type: ImageTypes) -> list[VectorPart]:
    """
    Vectorizes image. (With usage of potrace)
    Args:
        bin_image(NDArray): Binary image.
        image_type(ImageTypes): Type of image.
    Raises:
        ValueError: If image is empty. Or if it is not binary.

    Returns:
        list[VectorPart]: List of vectorized parts of image.
    """

    # Validation of parameters
    if bin_image.size == 0:
        raise ValueError("Empty image.")

    if bin_image.ndim != 2:
        raise ValueError("Picture is supposed to be binary.")

    # Getting vectorization config
    v_config: VectorizationConfig = get_vectorization_config(image_type)

    bitmap_arr = (bin_image == 0).astype(uint32, copy=False)
    bitmap = Bitmap(bitmap_arr)

    curves = bitmap.trace(turdsize        = v_config.min_size,
                          alphamax        = v_config.max_alpha,
                          opticurve       = v_config.curve_optimization,
                          opttolerance    = v_config.optimization_tolerance)

    if curves is None:
        logger.critical("Potrace didn't find any curves.")
        return []

    # Getting parts
    vector_parts: list[VectorPart] = get_vector_parts_from_curves(curves)

    # Deleting first vector part because it covers hole image by default
    if len(vector_parts) != 0:
        vector_parts.pop(0)

    # Postprocessing
    postprocessor_parts = postprocess_vector_parts(vector_parts, v_config)

    return postprocessor_parts






