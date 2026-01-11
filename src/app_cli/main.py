"""
CLI Module to use application from console.
"""
from pathlib import Path
from app.api import image_to_gcode
from app.enums import Printers, ImageFittingModes
from app.utils.logging_setup import setup_logging


def main() -> None:
    """
    Main function for CLI.
    Returns:
        Returns nothing.
    """

    # Setting up logging

    setup_logging(Path("../app/utils/logger_config.yaml").resolve())

    printer: Printers = Printers.ENDER_3
    image_path: Path = Path("../../tests/data/images/vagner_photo.jpg").resolve()
    dst_path: Path = Path.cwd() / "code"

    image_to_gcode(image_path       = image_path,
                   output_path      = dst_path,
                   target_duration  = 60,
                   printer          = printer,
                   fitting_mode     = ImageFittingModes.INSIDE)



if __name__ == "__main__":
    main()

