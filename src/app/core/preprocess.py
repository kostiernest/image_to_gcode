"""
Module for image preprocessing functions.
"""
from logging import Logger, getLogger
from numpy.typing import NDArray

# Logger of module
logger: Logger = getLogger(__name__)

def image_to_grayscale(image: NDArray) -> NDArray:
    pass