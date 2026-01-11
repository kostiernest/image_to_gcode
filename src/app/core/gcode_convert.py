"""
Module for everything that belongs to the convertation paths to gcode.
"""
import numpy as np
from numpy import float64, vstack, allclose
from numpy.typing import NDArray
from app.core.geometry import get_bb_by_vector_parts, get_bb_from_points, get_stroke_area, get_vector_part_center_point
from app.dt_classes import ProcessedImage, PrinterConfiguration, AnalyzedVectorPart
from app.enums import ImageFittingModes


def fit_image_into_bed(image: ProcessedImage, printer_config: PrinterConfiguration, fitting_mode: ImageFittingModes) -> None:
    """
    Updates processed image so each analyzed vector part now fits into printer's bed with margins.
    Very important is the fact that with function does not rescale image.
    Because points of analyzed vector parts have already been rescaled before.
    Args:
        image(ProcessedImage): Image.
        printer_config(PrinterConfiguration): Printer configuration.
        fitting_mode(ImageFittingModes): Image fitting mode.
    Raises:
        KeyError: Problem with keys in margins.

    Returns:
        Returns nothing.
    """
    if image.analyzed_vector_parts is None:
        raise ValueError("Image does not have analyzed_vector_parts.")

    if not isinstance(fitting_mode, ImageFittingModes):
        raise ValueError("Image fitting mode is not an instance of ImageFittingModes.")

    # Getting image's bounding box
    bb: tuple[float, float, float, float] = get_bb_by_vector_parts(image.analyzed_vector_parts)

    # Useful variables
    image_width: float = bb[2] - bb[0]
    image_height: float = bb[3] - bb[1]
    if image_width <= 0.0 or image_height <= 0.0:
        raise ValueError("Image width and height must be greater than zero.")

    bed_height: float = printer_config.work_area_height_mm
    bed_width: float = printer_config.work_area_width_mm

    margins: dict[str, int] = printer_config.working_area_margins_mm
    usable_bed_width: float = bed_width - (margins["left"] + margins["right"])
    usable_bed_height: float = bed_height - (margins["front"] + margins["back"])

    # Deciding scale using fitting mode
    free_width: float = usable_bed_width - image_width
    free_height: float = usable_bed_height - image_height

    if free_height < 0.0 or free_width < 0.0:
        raise ValueError("Somehow we end with situation where usable bed's width is less than image_width"
                         " or usable bed's height is less than usable_bed_height.")

    dx: float = None
    dy: float = None

    match fitting_mode:
        case ImageFittingModes.INSIDE:
            dx = margins["left"] + free_width / 2.0
            dy = margins["front"] + free_height / 2.0
        case ImageFittingModes.BY_WIDTH:
            dx = margins["left"]
            dy = margins["front"] + free_height / 2.0
        case ImageFittingModes.BY_HEIGHT:
            dx = margins["left"] + free_width / 2.0
            dy = margins["front"]
        case _:
            raise ValueError("Unsupported fitting mode.")

    # Updating points
    for part in image.analyzed_vector_parts:
        points_mm: NDArray[np.float64] = part.points_mm

        # Normalizing points
        x_norm: NDArray[float64] = points_mm[:, 0] - bb[0]
        y_norm: NDArray[float64] = points_mm[:, 1] - bb[1]

        # Flipping Y
        y_norm = image_height - y_norm

        points_mm[:, 0] = dx + x_norm
        points_mm[:, 1] = dy + y_norm

        # Updating other parts of vector part after fitting
        # Getting bounding box in mm
        bounding_box_mm: dict[str, tuple[float,float]] = get_bb_from_points(points_mm)

        # Getting ink area in mm^2
        area_mm: float = get_stroke_area(points_mm, printer_config.pen_width_mm)

        # Getting center point of this vector part
        center_mm: tuple[float, float] = get_vector_part_center_point(points_mm, bounding_box_mm, part.is_closed)

        part.bounding_box_mm = bounding_box_mm
        part.ink_area_mm2 = area_mm
        part.center_mm = center_mm


def get_lift_pen_up_command(pen_up_height: float) -> str:
    """
    Gets command to lift pen up.
    Args:
        pen_up_height(float): Lifting height.
    Raises:
        ValueError: If pen_up_height is negative.

    Returns:
        str: Lifting pen up command.
    """
    if pen_up_height < 0.0:
        raise ValueError("Pen up height must be greater than zero.")

    return f"G0 Z{pen_up_height:.3f}"


def get_lower_pen_down_command(pen_down_height: float) -> str:
    """
    Gets command to lower pen down.
    Args:
        pen_down_height(float): Lowering height.
    Raises:
        ValueError: Pen down height must be greater than zero.

    Returns:
        str: Lowering pen down command.
    """
    if pen_down_height < 0.0:
        raise ValueError("Pen down height must be greater than zero.")

    return f"G0 Z{pen_down_height:.3f}"


def get_pause_command(pause_duration: float) -> str:
    """
    Gets command to pause.
    Args:
        pause_duration(float): Pause duration.
    Raises:
        ValueError: Pause duration must be greater than zero.

    Returns:
        float: Pause duration.
    """
    if pause_duration < 0.0:
        raise ValueError("Pause duration must be greater than zero.")

    return f"G4 S{pause_duration:.3f}"


def get_draw_vector_part_command_sequence(part: AnalyzedVectorPart,
                                          printer_config: PrinterConfiguration,
                                          flip: int,
                                          start_point_index: int) -> list[str]:
    """
    Get command sequence to draw vector part.
    Args:
        part(AnalyzedVectorPart): Vector part.
        printer_config(PrinterConfiguration): Printer configuration.
        flip(int): 1 if there is a need to flip point from vector part. Otherwise, no.
        start_point_index(int): Start point index.
    Returns:
        list[str]: Sequence of command to draw vector part.
    """
    if  start_point_index < 0 or start_point_index > part.points_mm.shape[0]:
        raise IndexError("Start point index out of range.")

    sequence: list[str] = []
    f_draw: float = printer_config.draw_mm_s * 60
    f_travel: float = printer_config.travel_mm_s * 60

    # And once again we have to options how to prepare points for converting it into gcode

    # If part is opened
    if not part.is_closed:
        points: NDArray[float64] = part.points_mm
        # Flipping if necessary
        if flip == 1:
            points = points[::-1]

        starting_point: tuple[float, float] = points[0]

    else:
        # If part is closed
        points: NDArray[float64] = part.points_mm

        # If somehow first and last points are equal - get rid of last point
        if allclose(points[0], points[-1]):
            points = points[:-1]

        points = vstack([points[start_point_index:], points[:start_point_index]])
        points = vstack([points, points[0:1]])

        starting_point: tuple[float, float] = points[0]


    # Moving to starting point
    sequence.append(f"G1 X{starting_point[0]:.3f} Y{starting_point[1]:.3f} F{f_travel:.0f}")

    # Lowering pen
    sequence.append(get_lower_pen_down_command(printer_config.z_down_mm))
    sequence.append(get_pause_command(printer_config.lift_down_s))

    # Passing through all other points
    for point_index in range(1, points.shape[0]):
        point: tuple[float, float] = points[point_index]
        sequence.append(f"G1 X{point[0]:.3f} Y{point[1]:.3f} F{f_draw:.0f}")

    # Lifting pen
    sequence.append(get_lift_pen_up_command(printer_config.z_up_mm))
    sequence.append(get_pause_command(printer_config.lift_up_s))

    return sequence


def convert_path_to_gcode(image: ProcessedImage,
                          printer_config: PrinterConfiguration,
                          path: list[tuple[int, int, int]],
                          fitting_mode: ImageFittingModes = ImageFittingModes.INSIDE) -> str:
    """
    Converts path to gcode.
    Args:
        image(ProcessedImage): Image.
        printer_config(PrinterConfiguration): Printer configuration.
        path(list[tuple[[int, int, int]]]): Path to be converted into gcode.
        fitting_mode(ImageFittingModes): Image fitting mode.

    Returns:
        str: Gcode in form of string.
    """
    # Coping image
    image_clone = image.clone()

    # At first, we need to fit image into the bed
    fit_image_into_bed(image_clone, printer_config, fitting_mode)
    vector_parts: list[AnalyzedVectorPart] = image_clone.analyzed_vector_parts


    # Creating storage for gcode parts
    gcode_parts: list[str] = ["G21\n", "G90\n", "G94\n", "G28\n", f"{get_lift_pen_up_command(printer_config.z_up_mm)}\n", f"{get_pause_command(printer_config.lift_up_s)}\n"]


    for path_point in path:
        vector_part: AnalyzedVectorPart = vector_parts[path_point[0]]
        gcode_part: list[str] = get_draw_vector_part_command_sequence(vector_part, printer_config, path_point[1], path_point[2])
        gcode_part[-1] = f"{gcode_part[-1]}\n"
        gcode_parts.append("\n".join(gcode_part))

    # Adding Footer
    gcode_parts.append(f"{get_lift_pen_up_command(printer_config.z_up_mm)}\n")
    gcode_parts.append(f"G1 X0 Y0 F{printer_config.travel_mm_s * 60}\n")
    gcode_parts.append("M2\n")

    return "".join(gcode_parts) + "\n"