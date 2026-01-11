"""
CLI Module to use application from console.
"""

import sys
from pathlib import Path
from app.api import image_to_gcode
from app.enums import Printer, ImageFittingMode
from app.utils.logging_setup import setup_logging

# Main paths
BASE_DIR: Path = Path(__file__).resolve().parent.parent
CONF_DIR: Path = BASE_DIR / "app" / "utils"
PHOTOS_DIR: Path = BASE_DIR.parent / "tests" / "data" / "images"

def main(argv: list[str] | None = None) -> int:
    """
    Main function for CLI. Parses arguments and uses project's api.
    Returns:
        int: Returns 0 if everything was ok.
    """

    # Logging
    setup_logging(BASE_DIR / CONF_DIR / "logger_config.yaml")

    # If we need to take arguments from cmd.
    if argv is None:
        argv = sys.argv[1:]

    args_num: int = len(argv)

    # If we don't have enough arguments:
    if args_num < 3 or args_num > 5:
        raise SystemExit(f"Wrong number of elements: {args_num}. Suppose to be from 3 to 5 arguments.")

    # Parsing arguments

    # Paths
    image_path: Path = Path(argv[0])
    output_path: Path = Path(argv[1])

    # Printer
    try:
        printer: Printer = Printer(str(argv[2]).upper())
    except ValueError:
        raise ValueError(f"Invalid printer. Available printers: {[p.value for p in Printer]}")

    # Target duration
    target_duration: float = 900
    if args_num > 3:
        target_duration = float(argv[3])

    # Fitting mode
    fitting_mode: ImageFittingMode = ImageFittingMode.INSIDE
    if args_num > 4:
        try:
            fitting_mode = ImageFittingMode(str(argv[4]).upper())
        except ValueError:
            raise ValueError(f"Invalid fitting mode. Available modes: {[m.value for m in ImageFittingMode]}")


    # Passing parameters to api
    image_to_gcode(image_path       = image_path,
                    output_path      = output_path,
                    printer          = printer,
                    target_duration  = target_duration,
                    fitting_mode     = fitting_mode)

    return 0


if __name__ == "__main__":
    main()

