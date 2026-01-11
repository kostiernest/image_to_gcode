"""
Module for image preprocessing functions.
"""
from logging import Logger, getLogger
import cv2
from numpy import uint8
from numpy.typing import NDArray

# Logger of module
logger: Logger = getLogger(__name__)

def image_to_grayscale(image: NDArray) -> NDArray:
    """
    Converts image in form of numpy ndarray to grayscale.
    Args:
        image(NDArray): Image to be converted to grayscale.
    Raises:
        ValueError: If image is None or empty or if image has unsupported amount of channels.
    Returns:
        NDArray: Converted image.
    """

    if image is None or len(image) == 0:
        raise ValueError("Image cannot be None")

    # If already grayscale
    if image.ndim == 2:
        return image

    # If not
    elif image.ndim == 3:
        height, width, channels_num = image.shape
        # BGR
        if channels_num == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        #BRG with alpha
        elif channels_num == 4:
            bgr = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
            image = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        else:
            raise ValueError("Unsupported amount of channels.")
    else:
        raise ValueError("Unsupported amount of channels.")

    if image.dtype == uint8:
        image = image.astype(uint8)

    return image

