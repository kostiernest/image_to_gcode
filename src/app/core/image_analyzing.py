"""
Module for everything that belongs to analyzing which types of images input image belongs to.
"""
from logging import Logger, getLogger

import cv2
from numpy import count_nonzero
from numpy.typing import NDArray
from app.enums import ImageTypes

# Logger of module
logger: Logger = getLogger(__name__)


def get_image_type_by_heuristics(image: NDArray) -> ImageTypes:
    """
    By simple heuristics decides if image is a photo or a document.
    Args:
        image(NDArray): Image.

    Raises:
        ValueError: If image is empty.

    Returns:
        ImageTypes: Type of image.

    """
    # Validation of parameters
    if image.size == 0:
        raise ValueError("Empty image.")

    dark_values = image <= 64
    medium_values = (image > 64) & (image <= 192)
    light_values = (image > 192) & (image <= 255)

    total_num: int = image.size
    dark_values_frac: int = dark_values.sum() / total_num
    medium_values_frac: int = medium_values.sum() / total_num
    light_values_frac: int = light_values.sum() / total_num

    diff: float = (dark_values_frac + light_values_frac) - medium_values_frac

    # Edges
    edges = cv2.Canny(image, threshold1=100, threshold2=200)
    edge_pixels: int = int(count_nonzero(edges))
    edge_density: float = edge_pixels / total_num

    if diff < 0.1:
        return ImageTypes.PHOTO

    if dark_values_frac < 0.08 and edge_density < 0.20:
        return ImageTypes.LINEART

    return ImageTypes.PHOTO


