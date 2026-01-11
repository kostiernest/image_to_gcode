"""
Module for dataclasses of the project.
"""
from dataclasses import dataclass
from numpy import ndarray
from numpy.typing import NDArray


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
                 lift_down_s: float) -> None:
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
        """

        # work_area_width_mm
        if not isinstance(work_area_width_mm, float):
            raise TypeError("Parameter 'work_area_width_mm' has to be float.")

        if work_area_width_mm < 0.0:
            raise ValueError("Value of parameter 'work_area_width_mm' has be greater than 0.")

        # work_area_height_mm
        if not isinstance(work_area_height_mm, float):
            raise TypeError("Parameter 'work_area_height_mm' has to be float.")

        if work_area_height_mm < 0.0:
            raise ValueError("Value of parameter 'work_area_height_mm' has be greater than 0.")

        #working_area_margins_mm
        possible_sides: set[str] = {"left", "right", "front", "back"}
        if not isinstance(working_area_margins_mm, dict):
            raise TypeError("Parameter 'working_area_margins_mm' has to be dict.")

        if not (set(working_area_margins_mm.keys()) == possible_sides):
            raise ValueError(f"Parameter 'working_area_margins_mm' suppose to have such values: {possible_sides}")

        if not all((isinstance(value, int) and value > 0) for value in working_area_margins_mm.values()):
            raise ValueError("All values in 'working_area_margins_mm' has to be int and bigger than 0.")

        # z_up_mm, z_down_mm, lift_up_s, lift_down_s
        if (not isinstance(z_up_mm, float) or
            (not isinstance(z_down_mm, float) or
             not isinstance(lift_up_s, float) or
             not isinstance(lift_down_s, float))):
            raise TypeError("Parameters 'z_up_mm', 'z_down_mm', 'lift_up_s', 'lift_down_s' has to be float.")

        if not all(value > 0 for value in [z_up_mm, lift_up_s, lift_down_s]):
            raise ValueError("Parameters 'z_up_mm',  'lift_up_s', 'lift_down_s' has to be bigger than 0")

        if not (z_down_mm <= 0):
            raise ValueError("Parameter 'z_down_mm' has to be less or equal to 0.")

        # draw_mm_s, travel_mm_s, max_mm_s, a_draw_mm_s, a_travel_mm_s
        if (not isinstance(draw_mm_s, int) or
                (not isinstance(travel_mm_s, int) or
                 not isinstance(max_mm_s, int) or
                 not isinstance(a_draw_mm_s, int) or
                 not isinstance(a_travel_mm_s, int))):
            raise TypeError("Parameters 'draw_mm_s', 'travel_mm_s', 'max_mm_s', 'a_draw_mm_s', 'a_travel_mm_s' has to be int.")

        if not all(value > 0 for value in [draw_mm_s, travel_mm_s, max_mm_s, a_draw_mm_s, a_travel_mm_s]):
            raise ValueError("Parameters 'draw_mm_s', 'travel_mm_s', 'max_mm_s', 'a_draw_mm_s', 'a_travel_mm_s' has to be bigger than 0")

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


@dataclass(slots=True, init=False, frozen=True)
class FittedImage:
    """
    Class for results of fitting image to the printer's working plane.
    """
    resized_image: NDArray         # Already resized image
    canvas_size: tuple[int, int]   # Size of the working plane in mm
    offset: tuple[int, int]        # Offset for the lower left corenet of the working plane


    def __init__(self,
                 resized_image: NDArray,
                 canvas_size: tuple[int, int],
                 offset: tuple[int, int]) -> None:
        """
        Constructor for instances of class FittedImage.
        Args:
            resized_image(NDArray): Numpy array of image.
            canvas_size(tuple[int, int]): Size of the working plane in mm.
            offset(tuple[int, int]): Offset for the lower left corenet of the working plane.
        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.
        Returns:
              Returns nothing.
        """

        # resized_image
        if not isinstance(resized_image, ndarray):
            raise TypeError("Parameter 'resized_image' has to be numpy array.")

        if len(resized_image) == 0:
            raise ValueError("Empty image.")

        # canvas_size
        if not isinstance(canvas_size, tuple):
            raise TypeError("Parameter 'canvas_size' has to be tuple.")

        if not isinstance(canvas_size[0], int) or not isinstance(canvas_size[1], int):
            raise TypeError("Values inside of the 'canvas_size' has to be int.")

        # offset
        if not isinstance(offset, tuple):
            raise TypeError("Parameter 'offset' has to be tuple.")

        if not isinstance(offset[0], int) or not isinstance(offset[1], int):
            raise TypeError("Values inside of the 'offset' has to be int.")

        object.__setattr__(self,"resized_image",      resized_image)
        object.__setattr__(self,"canvas_size",        canvas_size)
        object.__setattr__(self,"offset",             offset)


@dataclass(slots=True, init=False, frozen=True)
class VectorPart:
    """
    Data class to store data about part of vector image.
    """

    points: NDArray                                 # Points of vector path
    length_px: float                                # Length of path in pixels
    parent_id: int | None                           # ID of a parent
    bounding_box: dict[str, tuple[float, float]]    # Bounding box. Left upper corner. Right upper corner. Left lower corner. Right lower cornet.
    is_hole: bool                                   # If this vector part is hole.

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
        if not isinstance(points, ndarray):
            raise TypeError("Parameter 'points' has to be numpy array.")

        # length_px
        if not isinstance(length_px, float):
            raise TypeError("Parameter 'length_px' has to be float.")

        if length_px < 0.0:
            raise ValueError("Value of parameter 'length_px' has be greater than 0.")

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

        if any(not isinstance(value, tuple) or len(value) != 2 for value in bounding_box.values()):
            raise ValueError("All values in 'bounding_box' has to be tuple with 2 values in it.")

        for t in bounding_box.values():
            if any(not isinstance(value, float) for value in t):
                raise ValueError("All values in tuples of bounding box have to be float and bigger than 0.")

        # is_hole
        if not isinstance(is_hole, bool):
            raise TypeError("Parameter 'is_hole' has to be bool.")

        object.__setattr__(self,"points",       points)
        object.__setattr__(self,"length_px",    length_px)
        object.__setattr__(self,"parent_id",    parent_id)
        object.__setattr__(self,"bounding_box", bounding_box)
        object.__setattr__(self,"is_hole",      is_hole)

    @staticmethod
    def get_bounding_box_from_bounds(min_x: float,
                                     min_y: float,
                                     max_x: float,
                                     max_y: float) -> dict[str, tuple[float, float]]:
        """
        Gets you bounding box from bounds.
        Args:
            min_x(float): Min x.
            min_y(float): Min y.
            max_x(float): Max x.
            max_y(float): Max y.

        Returns:
            dict[str, tuple[float, float]]: Bounding box.
        """

        return {"Right_Upper":  (max_x, min_y),
                "Left_Upper":   (min_x, min_y),
                "Right_Lower":  (max_x, max_y),
                "Left_Lower":   (min_x, max_y)}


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
        if not isinstance(min_size, int):
            raise TypeError("Parameter 'min_size' has to be int.")

        if min_size < 0:
            raise ValueError("Value of parameter 'min_size' has be greater than 0.")

        # max_alpha
        if not isinstance(max_alpha, float):
            raise TypeError("Parameter 'max_alpha' has to be float.")

        if max_alpha < 0:
            raise ValueError("Value of parameter 'max_alpha' has be greater than 0.")

        # curve_optimization
        if not isinstance(curve_optimization, bool):
            raise TypeError("Parameter 'curve_optimization' has to be bool.")

        # optimization_tolerance
        if not isinstance(optimization_tolerance, float):
            raise TypeError("Parameter 'length_px' has to be float.")

        if optimization_tolerance < 0:
            raise ValueError("Value of parameter 'optimization_tolerance' has be greater than 0.")

        # min_path_length_px
        if not isinstance(min_path_length_px, float):
            raise TypeError("Parameter 'min_path_length_px' has to be float.")

        if min_path_length_px < 0:
            raise ValueError("Value of parameter 'min_path_length_px' has be greater than 0.")

        # min_area_px
        if not isinstance(min_area_px, float):
            raise TypeError("Parameter 'min_area_px' has to be float.")

        if min_area_px < 0:
            raise ValueError("Value of parameter 'min_area_px' has be greater than 0.")

        # simplify_epsilon_px
        if not isinstance(simplify_epsilon_px, float):
            raise TypeError("Parameter 'simplify_epsilon_px' has to be float.")

        if simplify_epsilon_px < 0:
            raise ValueError("Value of parameter 'simplify_epsilon_px' has be greater than 0.")


        object.__setattr__(self,"min_size",                 min_size)
        object.__setattr__(self,"max_alpha",                max_alpha)
        object.__setattr__(self,"curve_optimization",       curve_optimization)
        object.__setattr__(self,"optimization_tolerance",   optimization_tolerance)
        object.__setattr__(self,"min_path_length_px",       min_path_length_px)
        object.__setattr__(self,"min_area_px",              min_area_px)
        object.__setattr__(self,"simplify_epsilon_px",      simplify_epsilon_px)


@dataclass(slots=True, init=False, frozen=True)
class AnalyzedVectorPart:
    """
    Data class for storing data about analyzed vector part.
    """

    vector_part: VectorPart                              # Basic VectorPart
    points_mm: NDArray                                   # Array of points (x, y) in mm
    length_mm: float                                     # Length of path in mm
    bounding_box_mm: dict[str, tuple[float, float]]      # Bounding box in mm
    area_mm: float                                       # Aray of spot
    draw_time_s: float                                   # Estimated draw time in seconds

    def __init__(self,
                 vector_part: VectorPart,
                 points_mm: NDArray,
                 length_mm: float,
                 bounding_box_mm: dict[str, tuple[float, float]],
                 area_mm: float,
                 draw_time_s: float) -> None:
        """
        Constructor for instances of AnalyzedVectorPart.
        Args:
            vector_part(VectorPart): Basic VectorPart.
            points_mm(NDArray): Array of points (x, y) in mm.
            length_mm(float): Length of path in mm.
            bounding_box_mm(dict[str, tuple[float, float]):
            area_mm(float): Aray of spot.
            draw_time_s(float): Estimated draw time in seconds.

        Raises:
            TypeError: If any parameters have wrong types.
            ValueError: If any parameters have unacceptable values.
        Returns:
            Returns nothing.
        """

        # vector_part
        if not isinstance(vector_part, VectorPart):
            raise TypeError("Parameter 'vector_part' has to be VectorPart.")

        # points_mm
        if not isinstance(points_mm, ndarray):
            raise TypeError("Parameter 'points_mm' has to be numpy arra.")

        if points_mm.ndim != 2 or points_mm.shape[1] != 2:
            raise ValueError("Parameter 'points_mm' has be an array there each element consist of two other elements.")

        # length_mm
        if not isinstance(length_mm, float):
            raise TypeError("Parameter 'length_mm' has to be float.")
        if length_mm < 0:
            raise ValueError("Value of parameter 'length_mm' has be greater than or equal to 0.")

        # bounding_box_mm
        if not isinstance(bounding_box_mm, dict):
            raise TypeError("Parameter 'bounding_box_mm' has to be dict.")
        if any(not isinstance(value, str) for value in bounding_box_mm.keys()):
            raise TypeError("All keys in 'bounding_box_mm' has to be str.")
        if any(not isinstance(value, tuple)
            or len(value) != 2
            or not isinstance(value[0], float)
            or not isinstance(value[1], float)
            for value in bounding_box_mm.values()):
            raise TypeError("All values in 'bounding_box_mm' has to be tuple[float, float].")

        # area_mm
        if not isinstance(area_mm, float):
            raise TypeError("Parameter 'area_mm' has to be float.")
        if area_mm is not None and area_mm < 0:
            raise ValueError("Value of parameter 'area_mm' has be greater than or equal to 0.")

        # draw_time_s
        if not isinstance(draw_time_s, float):
            raise TypeError("Parameter 'draw_time_s' has to be float.")
        if draw_time_s < 0:
            raise ValueError("Value of parameter 'draw_time_s' has be greater than or equal to 0.")

        object.__setattr__(self, "vector_part",      vector_part)
        object.__setattr__(self, "points_mm",        points_mm)
        object.__setattr__(self, "length_mm",        length_mm)
        object.__setattr__(self, "bounding_box_mm",  bounding_box_mm)
        object.__setattr__(self, "area_mm",          area_mm)
        object.__setattr__(self, "draw_time_s",      draw_time_s)