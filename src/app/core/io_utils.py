"""
Module for everything that goes with io.
"""
from logging import Logger, getLogger
from os import PathLike
from pathlib import Path
from numpy.typing import NDArray
import cv2

# Logger of module
logger: Logger = getLogger(__name__)

def validate_image_path(input_path: PathLike[str]) -> None:
    """
    Validates that the input path is valid.
    Args:
        input_path(PathLike[str]): Path to input image.
    Raises:
        FileNotFoundError: If input path does not exist, or it is not file.
        ValueError: If path has wrong format.
    Returns:
        Returns nothing.

    """

    path: Path = Path(input_path)

    if not path.exists():
        raise FileNotFoundError(f"Path does not exist: {input_path}.")

    if not path.is_file():
        raise FileNotFoundError(f"{input_path} is not a file.")

    if not path.suffix.lower() in [".png", ".jpg", ".jpeg", ".tiff", ".jfif"]:
        raise RuntimeError(f"Invalid image path: {path}\n Path should belong to the image in format ['.png', '.jpg', '.jpeg', '.tiff', '.jfif'].")


def validate_gcode_path(output_path: PathLike[str]) -> PathLike[str]:
    """
    Validates that the output path is valid.
    Args:
        output_path(PathLike[str]): Path to output.
    Raises:
         RuntimeError: If output path is not valid.
    Returns:
        PathLike[str]: Updated output path.
    """
    output_path: Path = Path(output_path)

    if not output_path.parent.exists() or (output_path.parent.exists() and not output_path.parent.is_dir()) or output_path.is_dir():
        raise RuntimeError(f"Invalid gcode path: {output_path}")

    if output_path.suffix != ".gcode":
        last: str = output_path.stem
        last += ".gcode"
        output_path.with_stem(last)

    return output_path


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

    validate_image_path(path)

    img = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)

    if img is None:
        raise RuntimeError(f"Failed to load image: {image_path}.")

    if img.shape[0] <= 0 or img.shape[0] > 2400 or img.shape[1] <= 0 or img.shape[1] > 3840:
        raise ValueError("Max image resolution 3840 x 2400")

    return img


def export_gcode(output_path: PathLike[str], gcode: str) -> None:
    """
    Exports gcode.
    Args:
        output_path(PathLike[str]): Path to output gcode.
        gcode(str): Gcode to export.
    Raises:
        RuntimeError: If path is invalid or failed to export gcode.

    Returns:
        Returns nothing.
    """

    path: Path = Path(str(output_path) + ".gcode")

    validate_gcode_path(path)

    path.write_text(data =gcode, encoding = "utf-8", errors="strict")