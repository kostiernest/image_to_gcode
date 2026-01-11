"""
Module for everything that belongs to analyzing which types of images input image belongs to.
"""
import cv2
from logging import Logger, getLogger
from numpy import count_nonzero, maximum, uint8, where, median
from skimage.measure import shannon_entropy
from numpy.typing import NDArray
from app.enums import ImageTypes

# Logger of module
logger: Logger = getLogger(__name__)


def is_document(image: NDArray) -> bool:
    """
    Control is image's type is document.
    Args:
        image(NDArray): Image

    Returns:
        bool: True if image is document. Otherwise, False.
    """

    if image.size == 0:
        return False

    if image.dtype != uint8:
        image = image.astype(uint8)

    blurred_image: NDArray = cv2.medianBlur(image, 3)

    bin_img: NDArray = cv2.adaptiveThreshold(blurred_image,
                                    255,
                                    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                    cv2.THRESH_BINARY,
                                    blockSize   = max(31, (min(image.shape) // 25) | 1),
                                    C           = 10)

    inked = (bin_img == 0).astype(uint8)  # mask for "inked"

    # Getting ROI for text in image
    y_s, x_s = where(inked > 0)
    if y_s.size == 0:
        return False

    y_0, y_1 = int(y_s.min()), int(y_s.max()) + 1
    x_0, x_1 = int(x_s.min()), int(x_s.max()) + 1

    padding: int = max(5, int(0.01 * min(image.shape[:2])))
    y0: int = max(0, y_0 - padding)
    y1: int = min(image.shape[0], y_1 + padding)
    x0: int = max(0, x_0 - padding)
    x1: int = min(image.shape[1], x_1 + padding)

    roi: NDArray = inked[y0:y1, x0:x1]
    roi_h, roi_w = roi.shape

    ink_percentage: float = float(roi.mean()) # Percentage of "inked" in image

    # If percentage of inked is too small or too high
    if ink_percentage < 0.01 or ink_percentage > 0.80:
        return False

    # Getting Shannon's entropy
    entropy: float = float(shannon_entropy(image[y0:y1, x0:x1], base=2))
    if entropy > 4.5:
        return False

    roi_px_num: int = roi_h * roi_w
    roi_mega_px_num: float = roi_px_num / 1e6

    # Trying to get connected components ( in case of document - letters )
    letters_num, _, stats, _ = cv2.connectedComponentsWithStats(roi, connectivity=8)
    if letters_num <= 1:
        return False

    # Getting number of letter per mega pixel
    areas: NDArray = stats[1:, cv2.CC_STAT_AREA]
    heights: NDArray = stats[1:, cv2.CC_STAT_HEIGHT]

    valid = (areas >= 4) & (heights < 0.8 * roi_h)
    if not valid.any():
        return False

    height_median: float = float(median(heights[valid]))

    char_area_min: int = max(4, int(0.05 * height_median * height_median))
    char_area_max: int = max(30, int(8.0 * height_median * height_median))

    is_letter = (areas >= char_area_min) & (areas <= char_area_max) # Mask for areas will letter
    char_abs: int = int(is_letter.sum())
    chars_per_mp: float = float(char_abs) / max(roi_mega_px_num, 1e-9)

    # Connecting them into horizontal lines
    k: int = max(15, int(roi_w * 0.10))
    kernel: NDArray = cv2.getStructuringElement(cv2.MORPH_RECT, (k, 3))
    merged: NDArray = cv2.dilate(roi, kernel, iterations=1)

    # Getting number of lines
    lines_num, _, stats_2, _ = cv2.connectedComponentsWithStats(merged, connectivity=8)
    if lines_num <= 1:
        return False
    n_width: NDArray = stats_2[1:, cv2.CC_STAT_WIDTH]
    n_height: NDArray = stats_2[1:, cv2.CC_STAT_HEIGHT]
    aspect_ratio: NDArray = n_width / maximum(n_height, 1)

    line_like = ( (aspect_ratio > 5.0) & (n_width > 0.60 * roi_w) & (n_height <= 0.55 * roi_h) ) # Mask for line like entities
    line_count: int = int(line_like.sum())

    # Computing final results
    results_score = 0
    results_score += 2 if line_count >= 3 else (1 if line_count >= 1 else 0)
    results_score += 2 if chars_per_mp >= 300 else (1 if chars_per_mp >= 100 else 0)
    results_score += 1 if char_abs >= 15 else 0
    results_score += 1 if (0.02 <= ink_percentage <= 0.45) else 0

    return results_score > 3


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

    if image.dtype != uint8:
        image = image.astype(uint8)

    # Special case for text
    if is_document(image):
        return ImageTypes.DOCUMENT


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


