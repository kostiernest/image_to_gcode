"""
Module for image preprocessing functions.
"""
import cv2
from logging import Logger, getLogger
import numpy as np
from numpy import uint8, zeros, uint16, max as nmax, clip, tanh, unique, concatenate
from numpy.core.numeric import flatnonzero
from numpy.ma.core import concatenate
from numpy.typing import NDArray
from app.core.printer_config import get_work_area_without_margins
from app.dt_classes import PrinterConfiguration, FittedImage
from app.enums import ImageFittingModes, ImageTypes

# Logger of module
logger: Logger = getLogger(__name__)


def image_to_grayscale_u8(image: NDArray) -> NDArray:
    """
    Converts image in form of numpy ndarray to grayscale.
    And data type will always be uint8.
    Args:
        image(NDArray): Image to be converted to grayscale.
    Raises:
        ValueError: If image is None or empty or if image has unsupported amount of channels.
    Returns:
        NDArray: Converted image.
    """

    if image is None or image.size == 0:
        raise ValueError("Image cannot be None.")

    if image.ndim < 2:
        raise ValueError("Unsupported amount of channels.")

    #Coping image
    gray_image: NDArray = image.copy()

    # If we have more channels
    if gray_image.ndim == 3:
        height, width, channels_num = gray_image.shape
        # BGR
        if channels_num == 3:
            gray_image = cv2.cvtColor(gray_image, cv2.COLOR_BGR2GRAY)
        #BRG with alpha
        elif channels_num == 4:
            gray_image = cv2.cvtColor(gray_image, cv2.COLOR_BGRA2GRAY)
        else:
            raise ValueError("Unsupported amount of channels.")
    else:
        raise ValueError("Unsupported amount of channels.")


    if gray_image.dtype == uint8:
        return gray_image

    if gray_image.dtype == uint16:
        # Rescaling to 0..255
        u8_image: NDArray = cv2.convertScaleAbs(gray_image, alpha=(255.0 / 65535.0))
        return u8_image

    if gray_image.dtype.kind == "f":
        max_v: float = float(nmax(gray_image))
        if max_v <= 1.0:
            gray_image = gray_image * 255.0
        return clip(gray_image, 0, 255).astype(uint8)

    return clip(gray_image, 0, 255).astype(uint8)


def prepare_image_for_binarization(image: NDArray, max_side_size_px: int = 2048, blur_value: int = 1) -> NDArray:
    """
    Prepares image for binarization.
    Resizes it so later vectorization will pass smoothly and in moderated time and slightly blurs it if necessary.
    Uses gaussian blur.
    Basically this function normalizes image.
    Args:
        image(NDArray): Image.
        max_side_size_px(int): Max side size of image. If any of image sides is bigger - the image will be resized.
        blur_value(int): Blur value.
    Raises:
        ValueError: If image is empty
        or if value of max_side_size_px is less than 1
        or if value of blue_value is less than 0
        or if value of parameter 'type' doesn't belong to ImageTypes.
    Returns:
        NDArray: Image ready for vectorization.
    """

    # Validation of parameters
    if image.size == 0:
        raise ValueError("Empty image.")
    if max_side_size_px <= 0:
        raise ValueError("Parameter 'max_side_size_px' suppose to be greater than 0.")
    if blur_value < 0:
        raise ValueError("Parameter 'blur_value' suppose to be greater or equal to 0.")

    # If image is still not in grayscale - turn it into
    if image.ndim == 3:
        g_image = image_to_grayscale_u8(image)
    else:
        g_image = image.copy()

    # Resizing if necessary
    height, width = g_image.shape

    if max(height, width) > max_side_size_px:
        scale: float = max_side_size_px / max(height, width)
        new_size: tuple[int, int] = (int(width * scale), int(height * scale))
        g_image = cv2.resize(g_image, new_size, interpolation=cv2.INTER_AREA)

    # Blurring if necessary
    if blur_value and blur_value > 1:
        v: int = int(blur_value) | 1
        if v < 3:
            v = 3
        image = cv2.GaussianBlur(g_image, (v, v), 0)

    return image


def binarize_document(image: NDArray) -> NDArray:
    """
    Binarizing image with document type.
    Args:
        image(NDArray): Image.
    Returns:
        NDArray: Binarized image.
    """
    # If image somehow still not in grayscale_u8
    image = image_to_grayscale_u8(image)

    height, width = image.shape
    min_v: int = int(min(height, width) // 25)
    block: int = (min_v | 1) if (min_v >= 51) else 51 | 1
    bin_image: NDArray = cv2.adaptiveThreshold(image,
                                               255,
                                               cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                               cv2.THRESH_BINARY,
                                               blockSize=block,
                                               C=4)

    # Additional clearing
    # bin_image = cv2.morphologyEx(bin_image,
    #                             cv2.MORPH_OPEN,=
    #                             cv2.getStructuringElement(cv2.MORPH_RECT,(1,1)))

    return bin_image


def binarize_lineart(image: NDArray) -> NDArray:
    """
    Binarizing image with lineart type.
    Args:
        image(NDArray): Image.
    Returns:
        NDArray: Binarized image.
    """
    # If image somehow still not in grayscale_u8
    image = image_to_grayscale_u8(image)

    _, bin_image = cv2.threshold(cv2.GaussianBlur(image, (3, 3), 0),
                                 0,
                                 255,
                                 cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    # Additional clearing
    bin_image = cv2.morphologyEx(bin_image,
                                 cv2.MORPH_OPEN,
                                 cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2)))

    return bin_image


def remove_noise(bin_image: NDArray, min_size: int = 60, remove_black: bool = True) -> NDArray:
    """
    Removes small noise parts (less than min_size) from binary image.
    Args:
        bin_image(NDArray): Binary image.
        min_size(int): Min size of separate area of binary image.
        remove_black(bool): Remove black area of binary image. By default, is True. If otherwise it will delete white sports.

    Raises:
        ValueError: If image is empty or if min size lower or equals to 0.
    Returns:
        NDArray: Updated binary image.
    """
    # Validation of parameters
    if bin_image.size == 0:
        raise ValueError("Empty image.")
    if min_size <= 0:
        raise ValueError("Min size suppose to be greater than 0.")


    second_source_v: int = 0 if remove_black else 255
    components_mask = cv2.compare(bin_image, second_source_v, cv2.CMP_EQ)
    bg_value: int = 255 if remove_black else 0


    area_nums, labels, areas, _ = cv2.connectedComponentsWithStats(components_mask, connectivity=8)
    if area_nums <= 1:
        return bin_image

    areas = areas[:, cv2.CC_STAT_AREA]

    # Getting all small areas
    if remove_black:
        small_areas: NDArray = flatnonzero(areas < min_size)
        small_areas = small_areas[small_areas != 0]
        if small_areas.size == 0:
            return bin_image

        # Getting values to remove
        remove = zeros(area_nums, dtype=uint8)
        remove[small_areas] = 1

        # Removing
        bin_image[remove[labels].astype(bool)] = bg_value
    else:
        b_areas = unique(concatenate([labels[0, :],
                                      labels[-1, :],
                                      labels[:, 0],
                                      labels[:, -1]]))
        to_keep = zeros(area_nums, dtype=bool)
        to_keep[b_areas] = 1
        to_keep[0] = 1

        # Labels for white sports there they are not on the border
        h_areas = flatnonzero((~to_keep) & (areas < min_size))
        if h_areas.size == 0:
            return bin_image

        filled = zeros(area_nums, dtype=uint8)
        filled[h_areas] = 1
        bin_image[filled[labels].astype(bool)] = bg_value


    return bin_image


def binarize_photo(image: NDArray,
                   downscale: float | None = 0.70,
                   blur_degree: float = 1.15,
                   blur_mult: float = 1.6,
                   dog_mult: float = 0.98,
                   shift_threshold: float = -0.0275,
                   contrast_v: float = 20,
                   threshold: int = 190) -> NDArray:
    """
    Binarizing image with photo type.
    Uses XDog outline.
    Args:
        image(NDArray): Image.
        downscale(float | None): Downscale factor for image.
        blur_degree(float): Blur degree for the first Gaussian blur.
        blur_mult(float): Blur multiplier for the second Gaussian blur.
        dog_mult(float): Dog multiplier for the second Gaussian blur.
        shift_threshold(float): Shift threshold withing nonlinearity.
        contrast_v(float): Contrast of nonlinearity.
        threshold(int): Final factor. ( The lower the threshold the more lines in the image )
    Returns:
        NDArray: Binarized image.
    """
    # If image somehow still not in grayscale_u8
    image = image_to_grayscale_u8(image)

    # Downscaling
    if downscale is not None and downscale < 1.0:
        photo: NDArray = cv2.resize(image, None, fx=downscale, fy=downscale, interpolation=cv2.INTER_AREA)
    else:
        photo: NDArray = image


    # Contrast enhancing
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    photo: NDArray = clahe.apply(photo)

    # Blurring
    photo_float: NDArray = photo.astype(np.float32) / 255.0

    blur_1: NDArray = cv2.GaussianBlur(photo_float,
                                       (0, 0),
                                       sigmaX=blur_degree,
                                       sigmaY=blur_degree)
    blur_2: NDArray = cv2.GaussianBlur(photo_float,
                                       (0, 0),
                                       sigmaX=blur_degree * blur_mult,
                                       sigmaY=blur_degree * blur_mult)

    # DoG
    dog: NDArray = blur_1 - dog_mult * blur_2
    e_dog: NDArray = 1.0 + tanh(contrast_v * (dog - shift_threshold))
    normalized: NDArray = clip(e_dog * 127.5, 0, 255).astype(np.uint8)

    # Binarizing
    _, bin_image = cv2.threshold(normalized, threshold, 255, cv2.THRESH_BINARY)

    # This time we're upscaling
    if downscale is not None and downscale < 1.0:
        bin_image = cv2.resize(bin_image, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)

    # Removing noise
    remove_noise(bin_image, min_size=45, remove_black=True)
    remove_noise(bin_image, min_size=45, remove_black=False)

    return bin_image


def binarize_image(image: NDArray, image_type: ImageTypes)  -> NDArray:
    """
    Binarizes image according to image type.
    Args:
        image(NDArray): Image.
        image_type(ImageTypes): Type of image.
    Raises:
        ValueError: If image is empty or if value of parameter 'type' doesn't belong to ImageTypes.
    Returns:
        NDArray: Binarized image.

    """
    # Preparing
    image = prepare_image_for_binarization(image.copy())

    # Validation of parameters
    if image.size == 0:
        raise ValueError("Empty image.")
    if not isinstance(image_type, ImageTypes):
        raise ValueError("Value of the parameter 'type' should be ImageTypes type.")

    if image_type == ImageTypes.DOCUMENT:
        return binarize_document(image)
    if image_type == ImageTypes.LINEART:
        return binarize_lineart(image)

    return binarize_photo(image)


def get_fitted_image(image: NDArray, printer_conf: PrinterConfiguration, fitting_mode: ImageFittingModes) -> FittedImage:
    """
    Gets fitted into the working plane image according to fitting mode.
    Args:
        image(NDArray): Image data.
        printer_conf(PrinterConfiguration): Configuration of printer.
        fitting_mode(ImageFittingModes): Fitting mode.
    Raises:
         ValueError: If image is empty of you are trying to use unsupported fitting mode.
    Returns:
        FittedImage: Instance of FittedImage dataclass.

    """
    if image.size == 0:
        raise ValueError("Empty image.")

    # Getting total working area in mm taking in to the account margins
    working_area: list[int] = get_work_area_without_margins(printer_conf)
    width_mm: int = working_area[0]
    height_mm: int = working_area[1]

    # Getting value of ratio
    height_px, width_px = image.shape

    modes: dict[ImageFittingModes, float] = {ImageFittingModes.INSIDE : min(width_mm / width_px, height_mm / height_px),
                                             ImageFittingModes.BY_WIDTH : width_mm / width_px,
                                             ImageFittingModes.BY_HEIGHT : height_mm / height_px}

    ratio: float = modes.get(fitting_mode, None)
    if ratio is None:
        raise ValueError(f"Unsupported fitting mode: {fitting_mode}. Only available: {list(modes.keys())}")

    s_width_px: int = max(1, int(round(width_px * ratio)))
    s_height_px: int = max(1, int(round(height_px * ratio)))

    # Resizing
    resized_image = cv2.resize(image, (s_width_px, s_height_px), interpolation=cv2.INTER_AREA)
    r_height, r_width = resized_image.shape

    canvas_h: int = height_mm
    canvas_w: int = width_mm

    x_canvas: int = int(round((canvas_w / 2) - (r_width / 2)))
    y_canvas: int = int(round((canvas_h / 2) - (r_height / 2)))

    fitted_image: FittedImage = FittedImage(resized_image   = resized_image,
                                            canvas_size     = (canvas_h, canvas_w),
                                            offset          = (x_canvas, y_canvas))

    return fitted_image


def get_image_placement(fitted_image: FittedImage) -> NDArray:
    """
    Gets fitted image placement on the working plane.
    Args:
        fitted_image(FittedImage): Instance of FittedImage.
    Returns:
        NDArray: Array with data of placed on the working plane image.
    """

    resized_image = fitted_image.resized_image
    canvas_h, canvas_w = fitted_image.canvas_size
    x_canvas, y_canvas = fitted_image.offset

    r_height, r_width = resized_image.shape

    # Создаём пустой canvas
    new_canvas: NDArray = zeros((canvas_h, canvas_w), dtype=fitted_image.resized_image.dtype)

    # Image coordinates
    x_image_start: int = max(0, -x_canvas)
    x_image_end: int = min(r_width, canvas_w - x_canvas)
    y_image_start: int = max(0, -y_canvas)
    y_image_end: int = min(r_height, canvas_h - y_canvas)

    # Canvas coordinates
    x_canvas_start: int = max(0, x_canvas)
    x_canvas_end: int = x_canvas_start + (x_image_end - x_image_start)
    y_canvas_start: int = max(0, y_canvas)
    y_canvas_end: int = y_canvas_start + (y_image_end - y_image_start)

    new_canvas[y_canvas_start : y_canvas_end, x_canvas_start : x_canvas_end] =\
        resized_image[y_image_start : y_image_end, x_image_start : x_image_end]

    return new_canvas




