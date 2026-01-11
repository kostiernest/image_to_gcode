"""
Module for functions that work directly with printer confiugation.
"""
from logging import getLogger, Logger
from pathlib import Path
from yaml import SafeLoader, load as yload, YAMLError
from app.enums import Printers
from app.dt_classes import PrinterConfiguration

# Logger of module
logger: Logger = getLogger(__name__)

def get_configuration(printer: Printers) -> PrinterConfiguration:
    """
    Gets configuration preset to the printer depending on its name.
    Args:
        printer(Printers): Enum of printer name.
    Raises:
        Exception: If printer with the enum from the parameter does not have configuration preset.
        Or if error acquired while trying to read configuration data.
        Or if values from file somehow do not pass validation of PrinterConfiguration.
        TypeError: If values of configuration have wrong types.
        ValueError: If values of configuration have wrong values.

    Returns:
        PrinterConfiguration: Configuration.
    """

    paths: dict[Printers, Path] = {Printers.ENDER_3: Path("../app/printers/ender_3_preset.yaml"),
                                   Printers.PRUSA_I3_MK3S: Path("../app/printers/prusa_i3_mk3s.yaml"),
                                   Printers.ANYCUBIC_I3_MEGA: Path("../app/printers/anycubic_i3_mega.yaml"),
                                   Printers.CUSTOM: Path("../app/printers/custom_preset.yaml")}

    if printer not in paths.keys():
        raise ValueError(f"Cannot get path to configuration preset of {printer.name}.")

    conf_path: Path = paths.get(printer)

    try:
        # Reading configuration
        with open(file=conf_path, mode="r", encoding="utf-8") as file:
            config = yload(file, Loader=SafeLoader)

        p_configuration: PrinterConfiguration = PrinterConfiguration(**config)
    except (YAMLError, TypeError, ValueError) as e:
        logger.critical(f"Error acquired while trying to read printer's configuration data: {type(e).__name__} - {e}")
        raise e
    return p_configuration


def get_work_area_without_margins(printer_conf: PrinterConfiguration) -> list[int]:
    """
    Calculates printer working area without margins.
    Args:
        printer_conf(PrinterConfiguration): Configuration of printer.

    Returns:
        list[int]: Work area without margins.
    """

    return [printer_conf.work_area_mm[0]
            - (printer_conf.working_area_margins_mm['left'] + printer_conf.working_area_margins_mm['right']),
            printer_conf.work_area_mm[1]
            - (printer_conf.working_area_margins_mm['front'] + printer_conf.working_area_margins_mm['back'])]


if __name__ == "__main__":
    pass
