"""
Module for everything needed to load image.
"""
from logging import Logger, getLogger
from os import PathLike
from pathlib import Path
from numpy.typing import NDArray
import cv2

# Logger of module
logger: Logger = getLogger(__name__)

def load_image(image_path: str | PathLike[str]) -> NDArray:
    """
    Loads image from given path.
    Args:
        image_path(str | PathLike[str]): Path to image.
    Raises:
        RuntimeError: If path is invalid or failed to load image.
        ValueError: If image has wrong resolution.
    Returns:
        NDArray: numpy ndarray of image.

    """
    path: Path = Path(image_path)

    if not path.exists() or not path.is_file() or not path.suffix.lower() in [".png", ".jpg", ".jpeg", ".tiff", ".jfif"]:
        raise RuntimeError(f"Invalid image path: {image_path}. Path should belong to the image in format ['.png', '.jpg', '.jpeg', '.tiff', '.jfif'].")

    img = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)

    if img.shape[0] <= 0 or img.shape[0] > 2400 or img.shape[1] <= 0 or img.shape[1] > 3840:
        raise ValueError("Max image resolution 3840 x 2400")

    if img is None:
        raise RuntimeError(f"Failed to load image: {image_path}.")

    return img

