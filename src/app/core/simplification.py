"""
Module for everything that belongs to simplification that suppose to help print image in target time.
"""

from app.dt_classes import AnalyzedVectorPart
from numpy.typing import NDArray
from numpy import float64, zeros, median


def _weight_part(part: AnalyzedVectorPart, f: float) -> float:
    """
    To make personal "weight" or "importance" of specific part
    Args:
        part(AnalyzedVectorPart): Analyzed vector part.
        f(float): Importance factor.
    Returns:
        float: Weight of vector part.
    """

    return part.length_mm + f * part.ink_area_mm2


def get_rid_vector_parts_p(parts: list[AnalyzedVectorPart], percent: float | int) -> list[AnalyzedVectorPart]:
    """
    Gets rid of precent of the least important analyzed vector parts in the processed image.
    Args:
        parts(list[AnalyzedVectorPart]): List of parts.
        percent(int): Percent to be deleted. Integer in diapason from 1 to 100.
    Raises:
         ValueError: If there are to few parts to delete anything (< 9).
         Or if value of parameter 'percent' is not in the diapason from 1 to 200.
         TypeError: If value or parameter 'percent' is not int or float .

    Returns:
        list[AnalyzedVectorPart]: List of analyzed vector parts after getting rid of the least important.

    """
    if not isinstance(percent, (int, float)):
        raise TypeError("Value of parameter 'percent' has to be int or float")

    if not 0.0 < percent < 100.0:
        raise ValueError("Value of parameter 'percent' has to be in diapason from 0 to 100")

    if len(parts) < 9:
        raise ValueError("To few elements in parts list. If we delete even small percentage if can drastically change the image."
                         "Number of vector parts should be at-least more or equal to 9. ")

    # Getting medians
    lengths: NDArray[float64] = zeros(len(parts), float64)
    areas: NDArray[float64] = zeros(len(parts), float64)

    for index, part in enumerate(parts, start=0):
        lengths[index] = part.length_mm
        if part.is_closed and part.ink_area_mm2 > 0:
            areas[index] = part.ink_area_mm2

    length_median: float = median(lengths)
    area_median: float = median(areas)

    try:
        f: float = length_median / area_median
    except ZeroDivisionError:
        f: float = 0.0

    # Weighting parts
    weighted_pats: list[tuple[int, float]] = []

    for index, part in enumerate(parts, start=0):
        weighted_pats.append((index, _weight_part(part, f)))

    # Sorting
    weighted_pats.sort(key=lambda x: (-x[1], x))

    # Getting rid of the least important parts
    f_parts: list[AnalyzedVectorPart] = [parts[value[0]] for value
                                         in weighted_pats[0:int(len(weighted_pats)
                                                              - (len(weighted_pats) * (percent / 100)))]]

    return f_parts





