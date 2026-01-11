"""
Module for image preprocessing functions.
"""
from pathlib import Path
import cv2
from logging import Logger, getLogger
from numpy import zeros, uint16, max as nmax, clip, tanh, unique, concatenate, flatnonzero, uint8, float32
from numpy.typing import NDArray
from yaml import load as yload, SafeLoader, YAMLError
from app.dt_classes import BinarizationConfig
from app.enums import ImageTypes

# Logger of module
logger: Logger = getLogger(__name__)

#Paths
BASE_DIR: Path = Path(__file__).resolve().parent.parent
CONF_DIR: Path = BASE_DIR / "config" / "photo_binarization_configs"
CONF_PATHS: dict[ImageTypes, Path] = {ImageTypes.PHOTO    : [CONF_DIR  / "photo_binarization_conf_ultra.yaml",
                                                             CONF_DIR  / "photo_binarization_conf_high.yaml",
                                                             CONF_DIR  / "photo_binarization_conf_medium.yaml",
                                                             CONF_DIR  / "photo_binarization_conf_last_hope.yaml"]}


def get_binarization_config(image_type: ImageTypes, bin_level: int) -> BinarizationConfig:
    """
    Gets configuration preset to the binarization.
    Args:
        image_type(ImageTypes): Enum of image type.
        bin_level(int): Level of binarization.
    Raises:
        Exception: If image type with the enum from the parameter does not have configuration preset.
        Or if error acquired while trying to read configuration data.
        Or if values from file somehow do not pass validation of VectorizationConfig.
        TypeError: If values of configuration have wrong types.
        ValueError: If values of configuration have wrong values.
        Or if for image type for the parameter there is no such binarization level.

    Returns:
        BinarizationConfig: Configuration of binarization.
    """

    possible_path_levels: list[Path] = CONF_PATHS.get(image_type, None)



    if possible_path_levels is None:
        raise ValueError("Unsupported image type while reading binarization configs.")

    if bin_level < 0 or bin_level >= len(possible_path_levels):
        raise ValueError(f"No such level of binarization: {bin_level} for image type {image_type}.")

    try:
        # Reading configuration
        with open(file=possible_path_levels[bin_level], mode="r", encoding="utf-8") as file:
            config = yload(file, Loader=SafeLoader)

        b_configuration: BinarizationConfig = BinarizationConfig(**config)

    except (YAMLError, TypeError, ValueError) as e:
        logger.critical(f"Error acquired while trying to read binarization configuration data: {type(e).__name__} - {e}")
        raise e

    return b_configuration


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
    if gray_image.ndim != 2:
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
        g_image = cv2.GaussianBlur(g_image, (v, v), 0)

    return g_image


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


def binarize_photo(image: NDArray, bin_config: BinarizationConfig) -> NDArray:
    """
    Binarizing image with photo type.
    Uses XDog outline.
    Args:
        image(NDArray): Image.
        bin_config(BinarizationConfig): Binarization config.
    Returns:
        NDArray: Binarized image.
    """
    # If image somehow still not in grayscale_u8
    image = image_to_grayscale_u8(image)

    # Downscaling
    downscale: float = bin_config.downscale
    if 0.0 < downscale < 1.0:
        photo: NDArray = cv2.resize(image, None, fx=downscale, fy=downscale, interpolation=cv2.INTER_AREA)
    else:
        photo: NDArray = image


    # Contrast enhancing
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    photo: NDArray = clahe.apply(photo)

    # Blurring
    blur_degree: float = bin_config.blur_degree
    blur_mult: float = bin_config.blur_mult
    photo_float: NDArray = photo.astype(float32) / 255.0

    blur_1: NDArray = cv2.GaussianBlur(photo_float,
                                       (0, 0),
                                       sigmaX=blur_degree,
                                       sigmaY=blur_degree)
    blur_2: NDArray = cv2.GaussianBlur(photo_float,
                                       (0, 0),
                                       sigmaX=blur_degree * blur_mult,
                                       sigmaY=blur_degree * blur_mult)

    # DoG
    dog: NDArray = blur_1 - bin_config.dog_mult * blur_2
    e_dog: NDArray = 1.0 + tanh(bin_config.contrast_v * (dog - bin_config.shift_threshold))
    normalized: NDArray = clip(e_dog * 127.5, 0, 255).astype(uint8)

    # Binarizing
    _, bin_image = cv2.threshold(normalized, bin_config.threshold, 255, cv2.THRESH_BINARY)

    # This time we're upscaling
    if downscale is not None and downscale < 1.0:
        bin_image = cv2.resize(bin_image, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)

    # Removing noise
    bin_image = remove_noise(bin_image, min_size=25, remove_black=True)
    bin_image = remove_noise(bin_image, min_size=25, remove_black=False)

    return bin_image


def binarize_image(image: NDArray,
                   image_type: ImageTypes,
                   bin_level: int = 1)  -> NDArray:
    """
    Binarizes image according to image type.
    Args:
        image(NDArray): Image.
        image_type(ImageTypes): Type of image.
        bin_level(int): Level of binarization. Needed to binarize images this PHOTO type.
    Raises:
        ValueError: If image is empty or if value of parameter 'type' doesn't belong to ImageTypes.
    Returns:
        NDArray: Binarized image.

    """
    # Preparing
    prepared_image = prepare_image_for_binarization(image)

    # Validation of parameters
    if prepared_image.size == 0:
        raise ValueError("Empty image.")
    if not isinstance(image_type, ImageTypes):
        raise ValueError("Value of the parameter 'type' should be ImageTypes type.")

    if image_type == ImageTypes.DOCUMENT:
        return binarize_document(prepared_image)
    if image_type == ImageTypes.LINEART:
        return binarize_lineart(prepared_image)

    # If we do work with photos
    b_conf: BinarizationConfig = get_binarization_config(image_type, bin_level)

    return binarize_photo(prepared_image, b_conf)
