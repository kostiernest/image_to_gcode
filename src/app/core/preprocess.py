"""
Module for image preprocessing functions.
"""
import cv2
from logging import Logger, getLogger
from numpy import uint8, zeros
from numpy.typing import NDArray
from app.core.printer_config import get_work_area_without_margins
from app.dt_classes import PrinterConfiguration, FittedImage
from app.enums import ImageFittingModes, ImageTypes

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

    # Validation of parameters
    if image.size == 0:
        raise ValueError("Empty image.")
    if not isinstance(image_type, ImageTypes):
        raise ValueError("Value of the parameter 'type' should be ImageTypes type.")

    if image_type in (ImageTypes.DOCUMENT, ImageTypes.LINEART):
        n, binary = cv2.threshold(src       = image,
                                  thresh    = 0,
                                  maxval    = 255,
                                  type      = cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        binary = cv2.adaptiveThreshold( src             = image,
                                        maxValue        = 255,
                                        adaptiveMethod  = cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                        thresholdType   = cv2.THRESH_BINARY,
                                        blockSize       = 11,
                                        C               = 2)

    return binary


def prepare_image_for_vectorization(image: NDArray, image_type: ImageTypes, max_side_size_px: int = 2048, blur_value: int = 1) -> NDArray:
    """
    Prepares image for vectorization.
    Resizes it so later vectorization will pass smoothly and in moderated and time and slightly blurs it if necessary.
    Uses gaussian blur.
    Basically this function normalizes image.
    Args:
        image(NDArray): Image.
        image_type(ImageTypes): Type of image.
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
        g_image = image_to_grayscale(image)
    else:
        g_image = image.copy()

    # Resizing if necessary
    height, width = g_image.shape

    if max(height, width) > max_side_size_px:
        scale: float = max_side_size_px / max(height, width)
        new_size: tuple[int, int] = (int(height * scale), int(width * scale))
        g_image = cv2.resize(g_image, new_size, interpolation=cv2.INTER_AREA)

    # Blurring if necessary
    if blur_value > 0:
        g_image = cv2.GaussianBlur(g_image, (blur_value, blur_value), 0)

    # Binarizing image
    image = binarize_image(g_image, image_type)

    return image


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

    # Getting value of scale
    height_px, weight_px = image.shape

    modes: dict[ImageFittingModes, float] = {ImageFittingModes.INSIDE : min(width_mm / weight_px, height_mm / height_px),
                                             ImageFittingModes.BY_WIDTH : width_mm / weight_px,
                                             ImageFittingModes.BY_HEIGHT : height_mm / height_px}

    scale: float = modes.get(fitting_mode, None)
    if scale is None:
        raise ValueError(f"Unsupported fitting mode: {fitting_mode}. Only available: {list(modes.keys())}")

    s_width_px: int = max(1, int(round(weight_px * scale)))
    s_height_px: int = max(1, int(round(height_px * scale)))

    # Resizing
    resized_image = cv2.resize(image, (s_width_px, s_height_px), interpolation=cv2.INTER_AREA)
    r_height, r_width = resized_image.shape

    canvas_h: int = height_mm
    canvas_w: int = width_mm

    x_canvas: int = int(round((canvas_w / 2) - (r_width / 2)))
    y_canvas: int = int(round((canvas_h / 2) - (r_height / 2)))

    fitted_image: FittedImage = FittedImage(resized_image = resized_image,
                                            canvas_size = (canvas_h, canvas_w),
                                            offset=(x_canvas, y_canvas))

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







