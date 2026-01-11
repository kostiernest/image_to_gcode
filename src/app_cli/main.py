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

    # Main paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    CONF_DIR: Path = BASE_DIR / "app" / "utils"
    PHOTOS_DIR: Path = BASE_DIR.parent / "tests" / "data" / "images"

    # Setting up logging
    setup_logging(BASE_DIR / CONF_DIR /  "logger_config.yaml")

    printer: Printers = Printers.PRUSA_I3_MK3S
    image_path: Path = PHOTOS_DIR / "photo_1.jpg"
    dst_path: Path = BASE_DIR.parent / "gcode"

    image_to_gcode(image_path       = image_path,
                   output_path      = dst_path,
                   target_duration  = 60,
                   printer          = printer,
                   fitting_mode     = ImageFittingModes.INSIDE)


if __name__ == "__main__":
    main()

