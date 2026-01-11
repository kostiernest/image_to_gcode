"""
Module for dataclasses used in project's gui.
"""
from dataclasses import dataclass
from app.enums import Printer, ImageFittingMode


# Dataclasses

@dataclass(frozen=True)
class ApiParams:
    """
    Dataclass for parameters of convertation. Basically it is just API parameters complied together for the UI.
    """
    input_image_path: str               # Input image path
    output_gcode_path: str              # Output gcode path
    target_duration_s: float            # Target duration in seconds
    printer: Printer                    # Printer name
    fitting_mode: ImageFittingMode      # Image fitting mode