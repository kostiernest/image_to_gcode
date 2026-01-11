"""
Module for function that helps to resolve which printer configuration to use by Printers enum.
"""
from pathlib import Path
from yaml import SafeLoader, load as yload
from app import Printers, PrinterConfiguration


def get_configuration(printer: Printers) -> PrinterConfiguration:
    """
    Gets configuration preset to the printer depending on its name.
    Args:
        printer(Printers): Enum of printer name.
    Raises:
        Exception: If printer with the enum from the parameter does not have configuration preset.
        Or if error acquired while trying to read configuration data.
        Or if values from file somehow do not pass validation of PrinterConfiguration.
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

    # Reading configuration
    with open(file=conf_path, mode="r", encoding="utf-8") as file:
        config = yload(file, Loader=SafeLoader)

    p_configuration: PrinterConfiguration = PrinterConfiguration(**config)

    return p_configuration


if __name__ == "__main__":
    pass
