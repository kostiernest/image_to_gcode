"""
Module for enums of the application.
"""

from enum import Enum, unique

def get_all_enums(enum_class) -> list[tuple[str, str]]:
    """
    Args:
        enum_class: Class of enum.
    Returns:
         list[tuple[str, str]]:All enums. List of tuples 'enum name, enum value' each.
    """
    return [(e.name, e.value) for e in enum_class]

@unique
class Printers(Enum):
    """
    Enum class for printers.
    """
    VZBOT_330_AWD       = "VZBOT_330_AWD"
    VORON_2_4           = "VORON_2_4"
    ENDER_3             = "ENDER_3"
    PRUSA_I3_MK3S       = "PRUSA_I3_MK3S"
    ANYCUBIC_I3_MEGA    = "ANYCUBIC_I3_MEGA"
    CUSTOM              = "CUSTOM"

@unique
class ImageFittingModes(Enum):
    """
    Enum class for image fitting modes during preprocessing.
    """
    INSIDE      = "INSIDE"
    BY_WIDTH    = "BY_WIDTH"
    BY_HEIGHT   = "BY_HEIGHT"

@unique
class ImageTypes(Enum):
    """
    Enum class for image types.
    """

    PHOTO       = "PHOTO"
    DOCUMENT    = "DOCUMENT"
    LINEART     = "LINEART"







