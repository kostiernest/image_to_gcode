"""
Module for everything that belongs to turning list of VectorParts into path to be converted into Gcode.
"""

from app.dt_classes import ProcessedImage, AnalyzedVectorPart, PrinterConfiguration
from numpy import zeros, ndarray, uint, argmin, allclose, sqrt as nsqrt
from numpy.typing import NDArray


def get_squared_distance(point_a: tuple[float, float], point_b: tuple[float, float]) -> float:
    """
    Gets squared distance between two points.
    Args:
        point_a(tuple[float, float]): Fist point.
        point_b(tuple[float, float]): Second point.
    Returns:
        float: Squared distance. (Gets results without getting root out of it)
    """
    alpha_len: float = point_a[0] - point_b[0]
    beta_len: float = point_a[1] - point_b[1]

    return alpha_len ** 2 + beta_len ** 2


def get_nearest_vertex(points_mm: NDArray,
                       target: tuple[float, float],
                       threshold: int = 128 ) -> tuple[int, float]:
    """
    Finds nearest vertex of vector part to the specific point and returns its index and distance between it and target.
    Args:
        points_mm(NDArray): Array with points.
        target(tuple[float, float]): Target point.
        threshold(int): If number of points in vector part is less than threshold simple python like approach will be used.
        Otherwise, vectorized approach will be used.

    Returns:
        tuple[int, float]: Index of nearest vertex and distance to target.
    """

    if points_mm.shape[0] == 0:
        return 0, 0

    # We will be using two different approaches according to number of points in vector part.
    if points_mm.shape[0] <= threshold:
        # Simple python-like approach with loops
        lowest_distance: float = float("inf")
        nearest_index: int = None

        for vertex_index in range(points_mm.shape[0]):
            current_vertex: tuple[float, float] = points_mm[vertex_index]
            distance: float = get_squared_distance(current_vertex, target)

            if distance < lowest_distance:
                lowest_distance = distance
                nearest_index = vertex_index

        vertex = nearest_index, lowest_distance
    else:
        # Otherwise vectorized approach will be used
        t_x, t_y = target
        alpha_len: NDArray = points_mm[:, 0] - t_x
        beta_len: NDArray = points_mm[:, 1] - t_y
        distances: NDArray = alpha_len ** 2 + beta_len ** 2
        lowest_index: int = int(argmin(distances))

        vertex = lowest_index, float(distances[lowest_index])

    return vertex


def get_path_tsp(image: ProcessedImage, start_pos_mm: tuple[float, float]) -> list[tuple[int, int, int]]:
    """
    Uses greedy nearest-neighbor algorithm (from Traveling Salesman Problem) to find path with lowers total draw time.
    Args:
        image(ProcessedImage): Processed Image.
        start_pos_mm(tuple[float, float]): Starting point in mm.

    Returns:
        list[tuple[int, int, int]]: Path as list of VectorPart indexes and flip switches and index of starting point.
    """
    parts_num: int = len(image.analyzed_vector_parts)

    vector_parts: list[AnalyzedVectorPart] = image.analyzed_vector_parts

    # If parts empty
    if parts_num == 0:
        return []

    # Path
    path: list[tuple[int, int, int]] = []
    used_indexes_mask: ndarray = zeros(parts_num, dtype=uint)

    current_point: tuple[float, float] = start_pos_mm
    while True:

        # Storage for flipped switches of iteration
        best_flip: int = 0
        nearest_index: int = None
        nearest_vertex_index: int = None
        lowest_distance: float = float("inf")

        # Looking for the nearest vector part to the current point
        for vector_part_index in range(parts_num):

            # Controlling if we haven't used this part yet
            if used_indexes_mask[vector_part_index] == 1:
                continue

            part: AnalyzedVectorPart = vector_parts[vector_part_index]

            # We have two different approaches depending on part is closed, or it is not
            if not part.is_closed:
                # If it is not closed

                # Getting coordinates for endpoints
                parts_start_point: tuple[float, float] = part.start_point_mm
                parts_end_point: tuple[float, float] = part.end_point_mm

                # Getting distances
                distance_to_start: float = get_squared_distance(current_point, parts_start_point)
                distance_to_end: float = get_squared_distance(current_point, parts_end_point)

                # Getting the lowest distance of the part
                l_distance: float = distance_to_start if distance_to_start < distance_to_end else distance_to_end

                # Deciding if we need to flip
                flip_part: int = 1 if distance_to_end < distance_to_start else 0

                # Saving index of vertex
                n_vertex_index = 0

            else:
                # If it is closed
                parts_points: NDArray = part.points_mm

                closed_points : NDArray = parts_points[:-1]\
                    if parts_points.shape[0] >= 2 and allclose(parts_points[0], parts_points[-1]) else parts_points

                n_vertex_index, l_distance = get_nearest_vertex(closed_points, current_point)
                flip_part = 0


            if l_distance < lowest_distance:
                lowest_distance = l_distance
                nearest_index = vector_part_index
                best_flip = flip_part
                nearest_vertex_index = n_vertex_index


        # In case if no vector parts left
        if nearest_index is None:
            break

        used_indexes_mask[nearest_index] = 1
        path.append((nearest_index, best_flip, nearest_vertex_index))

        part: AnalyzedVectorPart = vector_parts[nearest_index]

        if part.is_closed:
            parts_points: NDArray = part.points_mm
            closed_points: NDArray = parts_points[:-1] \
                if parts_points.shape[0] >= 2 and allclose(parts_points[0], parts_points[-1]) else parts_points

            current_point = (float(closed_points[nearest_vertex_index, 0]),
                             float(closed_points[nearest_vertex_index, 1]))
        else:
            current_point = part.start_point_mm if best_flip else part.end_point_mm

    return path


def get_entry_exit_points(part: AnalyzedVectorPart, flip: bool, start_vertex_index: int) -> tuple[tuple[float, float], tuple[float, float]]:
    """
    Get entry and exit points of the vector part.
    Args:
        part(AnalyzedVectorPart): Vector part.
        flip(bool): True if we need to flip this vector part.
        start_vertex_index(int): Start vertex index.
    Raises:
        IndexError: If start_vertex_index out of bounds for closed_points.

    Returns:
        tuple[tuple[float, float], tuple[float, float]]: Entry and exit points of the vector part.
    """

    # We have two different approach according to if vector part is closed and if it is not

    if not part.is_closed:
        # If it is not closed
        if not flip:
            return part.start_point_mm, part.end_point_mm
        else:
            return part.end_point_mm, part.start_point_mm

    # And if it is
    parts_points: NDArray = part.points_mm

    closed_points: NDArray = parts_points[:-1] \
                if parts_points.shape[0] >= 2 and allclose(parts_points[0], parts_points[-1]) else parts_points


    # If where is no points we go to the center of part
    if closed_points.shape[0] == 0:
        point: tuple[float, float] = float(part.center_mm[0]), float(part.center_mm[1])
        return point, point

    if start_vertex_index < 0 or start_vertex_index >= closed_points.shape[0]:
        raise IndexError(f"start_vertex_index={start_vertex_index} out of bounds "
                         f"for closed_points size={closed_points.shape[0]}")


    point: tuple[float, float] = float(closed_points[start_vertex_index, 0]), float(closed_points[start_vertex_index, 1])

    return point, point



def get_path_duration_s(image: ProcessedImage,
                        printer_config: PrinterConfiguration,
                        path: list[tuple[int, int,int]],
                        start_pos_mm: tuple[float, float]) -> float:
    """
    Estimates amount of seconds it will take printer to finish image.
    Args:
        image(ProcessedImage): Processed Image.
        printer_config(PrinterConfiguration): Printer configuration.
        path(list[tuple[int, int,int]]): Path as list of VectorPart indexes and flip switches and index of starting point.
        start_pos_mm(tuple[float, float]): Starting point.
    Raises:
        ValueError: If travel speed is less or equal to zero.

    Returns:
        float. Estimated amount of seconds it will take printer to finish image.
    """

    if not path:
        return 0.0

    if printer_config.a_travel_mm_s <= 0:
        raise ValueError("Travel speed cannot be less or equal to zero.")

    parts: list[AnalyzedVectorPart] = image.analyzed_vector_parts

    # Variables to store durations
    total_draw_duration: float = 0.0
    total_travel_duration: float = 0.0

    last_pos_mm: tuple[float, float] = start_pos_mm

    for part_index, flip, vertex_index in path:

        part: AnalyzedVectorPart = parts[part_index]


        entry_point, exit_point = get_entry_exit_points(part, bool(flip), vertex_index)

        #Updating draw_duration
        total_draw_duration += part.draw_time_s

        #Updating travel_duration
        distance_mm: float = nsqrt(get_squared_distance(last_pos_mm, entry_point))
        total_travel_duration += distance_mm / printer_config.a_travel_mm_s
        last_pos_mm = exit_point

    return total_draw_duration + total_travel_duration






