"""
Module for dataclasses of the project.
"""

from dataclasses import dataclass
from numpy import ndarray, sqrt as nsqrt
from numpy.typing import NDArray
from typing import Any
from app.enums import ImageTypes


def _is_valid_param(p_name: str,
                    p_value: Any,
                    p_type: type,
                    min_value: float | None = None,
                    max_value: float | None = None):
    """
    Validates parameter.
    Args:
        p_name(str): Name of parameter.
        p_value(Any): Parameter value.
        p_type(type): Awaited parameter type.
        min_value(float | None): Min value.
        max_value(float | None): Max value.
    Raises:
        TypeError: If parameter has different type from awaited one.
        ValueError: If value of parameter lower than min value or greater than max value.

    Returns:
        Returns nothing.

    """

    if not isinstance(p_value, p_type):
        raise TypeError(f"Parameter '{p_name}' has to be {p_type}.")

    if p_type in [int, float]:

        if min_value is not None and p_value < min_value:
            raise ValueError(f"Value of '{p_name}' suppose to be greater than {min_value}")

        if max_value is not None and p_value > max_value:
            raise ValueError(f"Value of '{p_name}' suppose to be lower than {max_value}")

def _is_valid_tuple(p_name: str,
                    t: tuple,
                    c_type: type,
                    target_size: int,
                    min_value: float | None = None,
                    max_value: float | None = None):
    """
    Validates tuple.
    Args:
        p_name(str): Name of parameter.
        t(tuple): Tuple to be validated.
        c_type(type): Awaited type of its elements.
        target_size(int): Awaited length of tuple.
        min_value(float | None): Min value.
        max_value(float | None): Max value.
    Raises:
        TypeError: If parameter is not tuple of if some of its elements do not have awaited type.
        ValueError: If number of elements in tuple differs with target size or
        if some elements inside of it lower than min value of greater than max value.
    Returns:
        Returns nothing.

    """

    if not isinstance(t, tuple):
        raise TypeError(f"Parameter '{p_name}' has to be tuple.")

    if len(t) != target_size:
        raise ValueError(f"Parameter '{p_name}' suppose to have length of {target_size}")

    if any(not isinstance(value, c_type) for value in t):
        raise TypeError(f"Values inside of '{p_name}' has to be {c_type.__name__}.")

    if min_value is not None:
        if any(value < min_value for value in t):
            raise ValueError(f"Values inside of '{p_name}' suppose to be greater than {min_value}")

    if max_value is not None:
        if any(value > max_value for value in t):
            raise ValueError(f"Values inside of '{p_name}' suppose to be lower than {max_value}")



@dataclass(slots=True, init=False, frozen=True)
class PrinterConfiguration:
    """
    Dataclass to store configuration of printer.
    """
    work_area_width_mm: float               # Width of the working area of the printer in millimeters.
    work_area_height_mm: float              # Height of the working area of the printer in millimeters.
    working_area_margins_mm: dict[str, int] # Working area margins in millimeters
    z_up_mm: float                          # Value of z there pen does not touch the canvas
    z_down_mm: float                        # Value of z there pen safely touch the canvas
    draw_mm_s: int                          # Basic drawing speed in mm per second
    travel_mm_s: int                        # Basic free movement speed in mm per second
    max_mm_s: int                           # Max speed in mm per second
    a_draw_mm_s: int                        # Average drawing speed in mm per second
    a_travel_mm_s: int                      # Average travel speed in mm per second
    lift_up_s: float                        # Amount of time in second needed to lift pen up from z_down_mm to z_up_mm
    lift_down_s: float                      # Amount of time in seconds needed to lift pen down from z_up_mm to z_down
    pen_width_mm: float                     # Width of drawing element in mm

    def __init__(self,
                 work_area_width_mm: float,
                 work_area_height_mm: float,
                 working_area_margins_mm: dict[str, int],
                 z_up_mm: float,
                 z_down_mm: float,
                 draw_mm_s: int,
                 travel_mm_s: int,
                 max_mm_s: int,
                 a_draw_mm_s: int,
                 a_travel_mm_s: int,
                 lift_up_s: float,
                 lift_down_s: float,
                 pen_width_mm: float) -> None:
        """
        Constructor for instances of class PrinterConfiguration.
        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.
        Args:
            work_area_width_mm(float): Width of the working area of the printer in millimeters.
            work_area_height_mm(float): Height of the working area of the printer in millimeters.
            working_area_margins_mm(dict[str, int]): Working area margins in millimeters
            z_up_mm(float): Value of z there pen does not touch the canvas
            z_down_mm(float): Value of z there pen safely touch the canvas
            draw_mm_s(int): Basic drawing speed in mm per second
            travel_mm_s(int): Basic free movement speed in mm per second
            max_mm_s(int): Max speed in mm per second
            a_draw_mm_s(int): Average drawing speed in mm per second
            a_travel_mm_s(int): Average travel speed in mm per second
            lift_up_s(float): Amount of time in second needed to lift pen up from z_down_mm to z_up_mm
            lift_down_s(float): Amount of time in seconds needed to lift pen down from z_up_mm to z_down
            pen_width_mm(float): Width of drawing element in mm
        """

        # work_area_width_mm
        _is_valid_param("work_area_width_mm", work_area_width_mm, float, 0.0)

        # work_area_height_mm
        _is_valid_param("work_area_height_mm", work_area_height_mm, float, 0.0)

        #working_area_margins_mm
        possible_sides: set[str] = {"left", "right", "front", "back"}
        if not isinstance(working_area_margins_mm, dict):
            raise TypeError("Parameter 'working_area_margins_mm' has to be dict.")

        if not (set(working_area_margins_mm.keys()) == possible_sides):
            raise ValueError(f"Parameter 'working_area_margins_mm' suppose to have such values: {possible_sides}")

        [_is_valid_param("working_area_margins_mm", value, int, 0)
         for value in working_area_margins_mm.values()]

        # z_up_mm
        _is_valid_param("z_up_mm", z_up_mm, float, 0.0)

        # z_down_mm
        _is_valid_param("z_down_mm", z_down_mm, float, 0.0)

        # lift_up_s
        _is_valid_param("lift_up_s", lift_up_s, float, 0.0)

        # lift_down_s
        _is_valid_param("lift_down_s", lift_down_s, float, 0.0)

        #draw_mm_s
        _is_valid_param("draw_mm_s", draw_mm_s, int, 0)

        #travel_mm_s
        _is_valid_param("travel_mm_s", travel_mm_s, int, 0)

        #max_mm_s
        _is_valid_param("max_mm_s", max_mm_s, int, 0)

        #a_draw_mm_s
        _is_valid_param("a_draw_mm_s", a_draw_mm_s, int, 0)

        #a_travel_mm_s
        _is_valid_param("a_travel_mm_s", a_travel_mm_s, int, 0)

        #pen_width_mm
        _is_valid_param("pen_width_mm", pen_width_mm, float, 0.0)


        object.__setattr__(self,"work_area_width_mm",       work_area_width_mm)
        object.__setattr__(self,"work_area_height_mm",      work_area_height_mm)
        object.__setattr__(self,"working_area_margins_mm",  working_area_margins_mm)
        object.__setattr__(self,"z_up_mm",                  z_up_mm)
        object.__setattr__(self,"z_down_mm",                z_down_mm)
        object.__setattr__(self,"draw_mm_s",                draw_mm_s)
        object.__setattr__(self,"travel_mm_s",              travel_mm_s)
        object.__setattr__(self,"max_mm_s",                 max_mm_s)
        object.__setattr__(self,"a_draw_mm_s",              a_draw_mm_s)
        object.__setattr__(self,"a_travel_mm_s",            a_travel_mm_s)
        object.__setattr__(self,"lift_up_s",                lift_up_s)
        object.__setattr__(self,"lift_down_s",              lift_down_s)
        object.__setattr__(self,"pen_width_mm",             pen_width_mm)


@dataclass(slots=True, init=False)
class VectorPart:
    """
    Data class to store data about part of vector image.
    """

    points: NDArray                                 # Points of vector path
    length_px: float                                # Length of path in pixels
    parent_id: int | None                           # ID of a parent
    bounding_box: dict[str, tuple[float, float]]    # Bounding box. Left upper corner. Right upper corner. Left lower corner. Right lower cornet.
    is_hole: bool                                   # If this vector part is hole

    def __init__(self,
                 points: NDArray,
                 length_px: float,
                 parent_id: int | None,
                 bounding_box: dict[str, tuple[float, float]],
                 is_hole: bool) -> None:
        """
        Construct for instance of class VectorPart.
        Args:
            points(NDArray): Point of vector path.
            length_px(float): Length of pixels.
            parent_id(int | None): ID of a parent.
            bounding_box(dict[str, tuple[float, float]]): Bounding box. Left upper corner. Right upper corner. Left lower corner. Right lower cornet.
            is_hole(bool): If this vector part is hole.
        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.
        Returns:
              Returns nothing.
        """

        # points
        _is_valid_param("points", points, ndarray)

        # length_px
        _is_valid_param("length_px", length_px, float, 0.0)

        # parent_id
        if parent_id is not None and not isinstance(parent_id, int):
            raise TypeError("Parameter 'parent_id' has to be int.")

        if parent_id is not None and parent_id < 0:
            raise ValueError("Value of parameter 'parent_id' has be greater than 0.")

        # bounding_box
        if not isinstance(bounding_box, dict):
            raise TypeError("Parameter 'bounding_box' has to be dict.")

        total_keys: set[str] = {"Right_Upper", "Left_Upper", "Right_Lower", "Left_Lower"}

        if set(bounding_box.keys()) != total_keys:
            raise ValueError("Wrong keys in 'bounding_box'.")

        [_is_valid_tuple("bounding_box", value, float, 2) for value in bounding_box.values()]

        # is_hole
        if not isinstance(is_hole, bool):
            raise TypeError("Parameter 'is_hole' has to be bool.")

        object.__setattr__(self,"points",       points)
        object.__setattr__(self,"length_px",    length_px)
        object.__setattr__(self,"parent_id",    parent_id)
        object.__setattr__(self,"bounding_box", bounding_box)
        object.__setattr__(self,"is_hole",      is_hole)

@dataclass(slots=True, init=False, frozen=True)
class BinarizationConfig:
    """
    Data class to store binarization settings.
    """
    downscale: float                    # Downscale factor for image
    blur_degree: float                  # Blur degree for the first Gaussian blur
    blur_mult: float                    # Blur multiplier for the second Gaussian blur
    dog_mult: float                     # Dog multiplier for the second Gaussian blur
    shift_threshold: float              # Shift threshold withing nonlinearity
    contrast_v: float                   # Contrast of nonlinearity
    threshold: float                    # Final factor ( The lower the threshold the more lines in the image )

    def __init__(self,
                 downscale: float,
                 blur_degree: float,
                 blur_mult: float,
                 dog_mult: float,
                 shift_threshold: float,
                 contrast_v: float,
                 threshold: float) -> None:
        """
        Construct for instance of class BinarizationConfig.
        Args:
            downscale: Downscale factor for image
            blur_degree: Blur degree for the first Gaussian blur
            blur_mult: Blur multiplier for the second Gaussian blur
            dog_mult: Dog multiplier for the second Gaussian blur
            shift_threshold: Shift threshold withing nonlinearity
            contrast_v: Contrast of nonlinearity
            threshold: Final factor ( The lower the threshold the more lines in the image )
        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.
        Returns:
            Returns nothing.
        """

        # downscale
        _is_valid_param("downscale", downscale, float, 0.0, 1.0)

        # blur_degree
        _is_valid_param("blur_degree", blur_degree, float, 0.0, None)

        # blur_mult
        _is_valid_param("blur_mult", blur_mult, float, 0.0, None)

        # dog_mult
        _is_valid_param("dog_mult", dog_mult, float, 0.0, None)

        # shift_threshold
        _is_valid_param("shift_threshold", shift_threshold, float, -10.0, None)

        # contrast_v
        _is_valid_param("contrast_v", contrast_v, float, 0.0, None)

        # threshold
        _is_valid_param("threshold", threshold, float, 0.0, None)

        object.__setattr__(self,"downscale",               downscale)
        object.__setattr__(self,"blur_degree",             blur_degree)
        object.__setattr__(self,"blur_mult",               blur_mult)
        object.__setattr__(self,"dog_mult",                dog_mult)
        object.__setattr__(self,"shift_threshold",         shift_threshold)
        object.__setattr__(self,"contrast_v",              contrast_v)
        object.__setattr__(self,"threshold",               threshold)


@dataclass(slots=True, init=False, frozen=True)
class VectorizationConfig:
    """
    Data class to store vectorization settings.
    """

    min_size: int                   # Min size of spot in pixels
    max_alpha: float                # Curves smoothness
    curve_optimization: bool        # Use curves optimization
    optimization_tolerance: float   # Tolerance of optimization
    min_path_length_px: float       # Min length
    min_area_px: float              # Min area
    simplify_epsilon_px: float      # 0 - do not, > 0 - do

    def __init__(self,
                 min_size: int,
                 max_alpha: float,
                 curve_optimization: bool,
                 optimization_tolerance: float,
                 min_path_length_px: float,
                 min_area_px: float,
                 simplify_epsilon_px: float) -> None:
        """
        Constructor for instance of class VectorizationConfig.
        Args:
            min_size(int): Min size of spot in pixels.
            max_alpha(float): Curves smoothness.
            curve_optimization(bool): Use curves optimization.
            optimization_tolerance(float): Tolerance of optimization.
            min_path_length_px(float): Min length.
            min_area_px(float): Min area.
            simplify_epsilon_px(float): 0 - do not, > 0 - do.

        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.

        Returns:
              Returns nothing.
        """

        # min_size
        _is_valid_param("min_size", min_size, int, 0)

        # max_alpha
        _is_valid_param("max_alpha", max_alpha, float, 0)

        # curve_optimization
        _is_valid_param("curve_optimization", curve_optimization, bool)

        # optimization_tolerance
        _is_valid_param("optimization_tolerance", optimization_tolerance, float, 0)

        # min_path_length_px
        _is_valid_param("min_path_length_px", min_path_length_px, float, 0)

        # min_area_px
        _is_valid_param("min_area_px", min_area_px, float, 0)

        # simplify_epsilon_px
        _is_valid_param("simplify_epsilon_px", simplify_epsilon_px, float, 0)

        object.__setattr__(self,"min_size",                 min_size)
        object.__setattr__(self,"max_alpha",                max_alpha)
        object.__setattr__(self,"curve_optimization",       curve_optimization)
        object.__setattr__(self,"optimization_tolerance",   optimization_tolerance)
        object.__setattr__(self,"min_path_length_px",       min_path_length_px)
        object.__setattr__(self,"min_area_px",              min_area_px)
        object.__setattr__(self,"simplify_epsilon_px",      simplify_epsilon_px)


@dataclass(slots=True, init=False)
class AnalyzedVectorPart:
    """
    Data class for storing data about analyzed vector part.
    """

    vector_part: VectorPart                              # Basic VectorPart
    points_mm: NDArray                                   # Array of points (x, y) in mm
    length_mm: float                                     # Length of path in mm
    bounding_box_mm: dict[str, tuple[float, float]]      # Bounding box in mm
    ink_area_mm2: float                                  # Area that will be inked in mm^2
    is_closed: bool                                      # True if this vector part is closed, otherwise False
    is_hole: bool                                        # If this vector part is hole
    draw_time_s: float                                   # Estimated draw time in seconds
    center_mm: tuple[float, float]                       # Center of vector part
    start_point_mm: tuple[float, float]                  # Starting point of polyline
    end_point_mm: tuple[float, float]                    # Ending point of polyline


    def __init__(self,
                 vector_part: VectorPart,
                 points_mm: NDArray,
                 length_mm: float,
                 bounding_box_mm: dict[str, tuple[float, float]],
                 ink_area_mm2: float,
                 draw_time_s: float,
                 is_closed: bool,
                 is_hole: bool,
                 center_mm: tuple[float, float],
                 start_point_mm: tuple[float, float],
                 end_point_mm: tuple[float, float]) -> None:
        """
        Constructor for instances of AnalyzedVectorPart.
        Args:
            vector_part(VectorPart): Basic VectorPart.
            points_mm(NDArray): Array of points (x, y) in mm.
            length_mm(float): Length of path in mm.
            bounding_box_mm(dict[str, tuple[float, float]):
            ink_area_mm2(float): Area that will be inked in mm^2.
            draw_time_s(float): Estimated draw time in seconds.
            is_closed(bool): True if this vector part is closed, otherwise False.
            is_hole(bool): True if this vector part is hole, otherwise False.
            center_mm(tuple[float, float]): Center of vector part.
            start_point_mm(tuple[float, float]): Starting point of polyline.
            end_point_mm(tuple[float, float]): Ending point of polyline.

        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.
        Returns:
            Returns nothing.
        """

        # vector_part
        _is_valid_param("vector_part", vector_part, VectorPart)

        # points_mm
        _is_valid_param("points_mm", points_mm, ndarray)

        if points_mm.ndim != 2 or points_mm.shape[1] != 2:
            raise ValueError("Parameter 'points_mm' has be an array there each element consist of two other elements.")

        # length_mm
        _is_valid_param("length_mm", length_mm, float, 0.0)

        # bounding_box_mm
        if not isinstance(bounding_box_mm, dict):
            raise TypeError("Parameter 'bounding_box_mm' has to be dict.")
        if any(not isinstance(value, str) for value in bounding_box_mm.keys()):
            raise TypeError("All keys in 'bounding_box_mm' has to be str.")
        [_is_valid_tuple("bounding_box_mm", value, float, 2) for value in bounding_box_mm.values()]

        # area_mm
        _is_valid_param("ink_area_mm2", ink_area_mm2, float, 0.0)

        # draw_time_s
        _is_valid_param("draw_time_s", draw_time_s, float, 0.0)

        # is_closed
        _is_valid_param("is_closed", is_closed, bool)

        # is_hole
        _is_valid_param("is_hole", is_hole, bool)

        # center_mm
        _is_valid_tuple("center_mm", center_mm, float, 2)

        # start_point_mm
        _is_valid_tuple("start_point_mm", start_point_mm, float, 2)

        # end_point_mm
        _is_valid_tuple("end_point_mm", end_point_mm, float, 2)


        object.__setattr__(self, "vector_part",      vector_part)
        object.__setattr__(self, "points_mm",        points_mm)
        object.__setattr__(self, "length_mm",        length_mm)
        object.__setattr__(self, "bounding_box_mm",  bounding_box_mm)
        object.__setattr__(self, "ink_area_mm2",     ink_area_mm2)
        object.__setattr__(self, "draw_time_s",      draw_time_s)
        object.__setattr__(self, "is_closed",        is_closed)
        object.__setattr__(self, "is_hole",          is_hole)
        object.__setattr__(self, "center_mm",        center_mm)
        object.__setattr__(self, "start_point_mm",   start_point_mm)
        object.__setattr__(self, "end_point_mm",     end_point_mm)


@dataclass(slots=True, init=False)
class ProcessedImage:
    """
    Data class for processed image data.
    """

    _source_image: NDArray                                # Image in its unchanged state
    _gray_scale_image: NDArray                            # GrayScale image
    _binary_image: NDArray                                # Binary image
    _image_type: ImageTypes                               # Image type
    _vector_parts: list[VectorPart]                       # List of vector parts
    _analyzed_vector_parts: list[AnalyzedVectorPart]      # List of analyzed vector parts
    _total_ink_area_mm2: float                            # Total area to of vector parts to be inked in mm
    _draw_time_s: float                                   # Estimated draw time in seconds

    # Functions
    
    def clone(self) -> "ProcessedImage":
        """
        Copies processed image.
        Returns:
            "ProcessedImage" object.
        """
        image = ProcessedImage()
        
        image.source_image = self._source_image.copy()
        image.gray_scale_image = self._gray_scale_image.copy()
        image._binary_image = self._binary_image.copy()
        image.image_type = self._image_type
        image.vector_parts = self._vector_parts.copy()
        image.analyzed_vector_parts = self._analyzed_vector_parts.copy()
        image.total_ink_area_mm2 = self._total_ink_area_mm2
        image.draw_time_s = self._draw_time_s
        
        return image
        
    
    def get_ink_total_area(self) -> float:
        """
        Getting total area of image's vector parts to be inked in mm*2
        Returns:
            float: Total area to be inked.
        """
        total_area: float = 0.0

        if self.analyzed_vector_parts is None:
            return 0.0

        for part in self.analyzed_vector_parts:
            if not part.is_hole:
                total_area += part.ink_area_mm2

        return total_area


    def get_rough_draw_time_estimation(self, printer_conf: PrinterConfiguration) -> float:
        """
        Gets rough estimation of drawing time.
        Args:
            printer_conf(PrinterConfiguration): Printer configuration:
        Returns:
            float: Rough drawing time.
        """

        total_draw_time: float = 0.0

        if self.analyzed_vector_parts is None:
            return 0.0

        prev_end_point_mm: tuple[float, float] = (0.0, 0.0)
        for part in self.analyzed_vector_parts:

            # Euclidian distance
            alpha_len: float = abs(prev_end_point_mm[0] - part.start_point_mm[0])
            beta_len: float = abs(prev_end_point_mm[1] - part.start_point_mm[1])
            distance: float = nsqrt(alpha_len ** 2 + beta_len ** 2)

            travel_time: float = distance / printer_conf.a_travel_mm_s
            total_draw_time += travel_time + part.draw_time_s

            prev_end_point_mm = part.end_point_mm

        return total_draw_time


    def __str__(self) -> str:
        """
        Gets some data about ProcessedImage.
        Returns:
            ValueError: If any of values from {image_type, analyzed_vector_parts, total_ink_area_mm2, draw_time_s} is not present.

        Returns:
            str: Data about ProcessedImage.

        """
        if (self.image_type is None
            or self.analyzed_vector_parts is None
            or self.total_ink_area_mm2 is None
            or self.draw_time_s is None):
            raise ValueError("Image suppose to have values for image_type, analyzed_vector_parts, total_ink_area_mm2, draw_time_s.")

        return (f"\nProcessed Image Data:\n"
                f"Image type: {self.image_type.value}\n"
                f"Vector Parts total num: {len(self.analyzed_vector_parts)}\n"
                f"Total inked area: {round(self.total_ink_area_mm2, 2)} mm^2\n"
                f"Roughly estimated total draw time: {round(self.draw_time_s, 2)} seconds / {round(self.draw_time_s / 60, 2)} minutes")

    # Getters

    @property
    def source_image(self) -> NDArray:
        """
        Getter for source image.
        Returns:
            NDArray: Source image.
        """
        return self._source_image


    @property
    def gray_scale_image(self) -> NDArray:
        """
        Getter for gray scale image.
        Returns:
            NDArray: Source image.
        """
        return self._gray_scale_image


    @property
    def binary_image(self) -> NDArray:
        """
        Getter for binary image.
        Returns:
            NDArray: Source image.
        """
        return self._binary_image


    @property
    def image_type(self) -> ImageTypes:
        """
        Getter for image type.
        Returns:
            ImageTypes: Image type.
        """
        return self._image_type


    @property
    def vector_parts(self) -> list[VectorPart]:
        """
        Getter for vector_parts.
        Returns:
            list[VectorPart]: List of vector parts.
        """
        return self._vector_parts


    @property
    def analyzed_vector_parts(self) -> list[AnalyzedVectorPart]:
        """
        Getter for analyzed_vector_parts.
        Returns:
            list[AnalyzedVectorPart]: List of analyzed vector parts.
        """
        return self._analyzed_vector_parts


    @property
    def total_ink_area_mm2(self) -> float:
        """
        Getter for total_area_mm.
        Returns:
            float: Total area of vector parts in mm^2 to be inked.
        """
        return self._total_ink_area_mm2


    @property
    def draw_time_s(self) -> float:
        """
        Getter for draw_time_s.
        Returns:
            float: Estimated draw time is seconds.
        """
        return self._draw_time_s

    # Setters

    @source_image.setter
    def source_image(self, source_image: NDArray) -> None:
        """
        Setter for source image.
        Args:
            source_image(NDArray): Source image.

        Raises:
            TypeError: If source_image is not an NDArray.
            ValueError: If source_image is empty.

        Returns:
            Returns nothing.
        """

        if not isinstance(source_image, ndarray):
            raise TypeError("Parameter 'source_image' has to be a numpy array.")

        if source_image.size == 0:
            raise ValueError("Parameter 'source_image' is an empty array.")

        self._source_image = source_image


    @gray_scale_image.setter
    def gray_scale_image(self, gray_scale_image: NDArray) -> None:
        """
        Setter for gray scale image.
        Args:
            gray_scale_image(NDArray): Gray scale image.

        Raises:
            TypeError: If gray_scale is not an NDArray.
            ValueError: If gray_scale is empty, or it does not have only 2 color channels.

        Returns:
            Returns nothing.
        """

        if not isinstance(gray_scale_image, ndarray):
            raise TypeError("Parameter 'gray_scale' has to be a numpy array.")

        if gray_scale_image.size == 0:
            raise ValueError("Parameter 'gray_scale' is an empty array.")

        if gray_scale_image.ndim != 2:
            raise ValueError("Parameter 'gray_scale' suppose to have only 2 color channels.")

        self._gray_scale_image = gray_scale_image


    @binary_image.setter
    def binary_image(self, binary_image: NDArray) -> None:
        """
        Setter for binary image.
        Args:
            binary_image(NDArray): Binary image.

        Raises:
            TypeError: If binary is not an NDArray.
            ValueError: If binary is empty, or it does not have only 2 color channels.

        Returns:
            Returns nothing.
        """

        if not isinstance(binary_image, ndarray):
            raise TypeError("Parameter 'binary_image' has to be a numpy array.")

        if binary_image.size == 0:
            raise ValueError("Parameter 'binary_image' is an empty array.")

        if binary_image.ndim != 2:
            raise ValueError("Parameter 'binary_image' suppose to have only 2 color channels.")

        self._binary_image = binary_image


    @image_type.setter
    def image_type(self, image_type: ImageTypes) -> None:
        """
        Setter for image type.
        Args:
            image_type(ImageTypes): Image type.

        Raises:
            TypeError: If image_type is not an ImageTypes.
        Returns:
            Returns nothing.
        """

        if not isinstance(image_type, ImageTypes):
            raise TypeError("Parameter 'image_type' has to be a ImageTypes.")

        self._image_type = image_type


    @vector_parts.setter
    def vector_parts(self, vector_parts: list[VectorPart]) -> None:
        """
        Setter for vector parts.
        Args:
            vector_parts(list[VectorPart]): Vector parts.

        Raises:
            TypeError: If vector_parts is not a list of VectorParts.
        Returns:
            Returns nothing.
        """

        if not isinstance(vector_parts, list):
            raise TypeError("Parameter 'vector_parts' has to be a list.")

        if any(not isinstance(value, VectorPart) for value in vector_parts):
            raise TypeError("Parameter 'vector_parts' has to be a list of VectorParts.")

        self._vector_parts = vector_parts


    @analyzed_vector_parts.setter
    def analyzed_vector_parts(self, analyzed_vector_parts: list[AnalyzedVectorPart]) -> None:
        """
        Setter for analyzed vector parts.
        Args:
            analyzed_vector_parts(list[AnalyzedVectorPart]): Analyzed vector parts.
        Raises:
            TypeError: If vector_parts is not a list of AnalyzedVectorParts.
        Returns:
            Returns nothing.
        """

        if not isinstance(analyzed_vector_parts, list):
            raise TypeError("Parameter 'analyzed_vector_parts' has to be a list.")

        if any(not isinstance(value, AnalyzedVectorPart) for value in analyzed_vector_parts):
            raise TypeError("Parameter 'analyzed_vector_parts' has to be a list of AnalyzedVectorParts.")

        self._analyzed_vector_parts = analyzed_vector_parts


    @total_ink_area_mm2.setter
    def total_ink_area_mm2(self, total_ink_area_mm2: float) -> None:
        """
        Setter for total_area_mm.
        Args:
            total_ink_area_mm2(float): Total area in mm^2 to be inked.
        Raises:
            TypeError: If total_ink_area_mm2 is not a float.
            ValueError: If total_ink_area_mm2 is less than 0.
        Returns:
            Returns nothing.
        """

        if not isinstance(total_ink_area_mm2, float):
            raise TypeError("Parameter 'total_ink_area_mm2' has to be a float.")

        if total_ink_area_mm2 < 0.0:
            raise ValueError("Parameter 'total_ink_area_mm2' is less than 0.")

        self._total_ink_area_mm2 = total_ink_area_mm2


    @draw_time_s.setter
    def draw_time_s(self, draw_time_s: float) -> None:
        """
        Setter for draw_time_s.
        Args:
            draw_time_s(float): Draw time is seconds.
        Raises:
            TypeError: If draw_time_s is not a float.
            ValueError: If draw_time_s is 0 or less than 0.
        Returns:
            Returns nothing.
        """
        if not isinstance(draw_time_s, float):
            raise TypeError("Parameter 'draw_time_s' has to be a float.")

        if draw_time_s <= 0.0:
            raise ValueError("Parameter 'draw_time_s' is 0 or less than 0.")

        self._draw_time_s = draw_time_s

    def copy(self):
        pass


