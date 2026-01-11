"""
Module for functions that work directly with printer configuration.
"""
from logging import getLogger, Logger
from pathlib import Path
from yaml import SafeLoader, load as yload, YAMLError
from app.enums import Printers
from app.dt_classes import PrinterConfiguration

# Logger of module
logger: Logger = getLogger(__name__)

#Paths
BASE_DIR: Path = Path(__file__).resolve().parent.parent
CONF_DIR: Path = BASE_DIR / "config" / "printers"
CONF_PATHS: dict[Printers, Path] = {Printers.VZBOT_330_AWD      :  CONF_DIR / "vzbot_330_awd.yaml",
                                    Printers.VORON_2_4          :  CONF_DIR / "voron_2_4.yaml",
                                    Printers.ENDER_3            :  CONF_DIR / "ender_3_preset.yaml",
                                    Printers.PRUSA_I3_MK3S      :  CONF_DIR / "prusa_i3_mk3s.yaml",
                                    Printers.ANYCUBIC_I3_MEGA   :  CONF_DIR / "anycubic_i3_mega.yaml",
                                    Printers.CUSTOM             :  CONF_DIR / "custom_preset.yaml"}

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

    conf_path: Path = CONF_PATHS.get(printer, None)

    if conf_path is None:
        raise ValueError(f"Cannot get path to configuration preset of {printer.name}.")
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

    width_mm: float = printer_conf.work_area_width_mm
    height_mm: float = printer_conf.work_area_height_mm

    return [width_mm
            - (printer_conf.working_area_margins_mm['left'] + printer_conf.working_area_margins_mm['right']),
            height_mm
            - (printer_conf.working_area_margins_mm['front'] + printer_conf.working_area_margins_mm['back'])]


if __name__ == "__main__":
    pass
