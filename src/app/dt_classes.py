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
    work_area_mm: list[int]                 # Working area of the printer in millimeters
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
                 work_area_mm: list[int],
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
            work_area_mm(list[int]): Working area of the printer in millimeters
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

        # work_area_mm
        if not isinstance(work_area_mm, list):
            raise TypeError("Parameter 'work_area_mm' has to be list.")

        if not all((isinstance(value, int) and value > 0) for value in work_area_mm):
            raise TypeError("All values in 'work_area_mm' has to be int and bigger than 0.")

        if len(work_area_mm) != 2:
            raise TypeError("Parameter 'work_area_mm' suppose to have 2 elements.")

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

        object.__setattr__(self,"work_area_mm",             work_area_mm)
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





