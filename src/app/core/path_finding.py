"""
Module for everything that belongs to turning list of VectorParts into path to be converted into Gcode.
"""
from shapely.predicates import is_closed
from skimage.filters.rank import minimum

from app.dt_classes import ProcessedImage, AnalyzedVectorPart, PrinterConfiguration
from numpy import zeros, argmin, allclose, sqrt as nsqrt, bool_, empty, float64, any as nany, minimum as nminimum, sum as nsum, argpartition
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


def get_nearest_point(points_mm: NDArray,
                      target: tuple[float, float],
                      threshold: int = 128) -> tuple[int, float]:
    """
    Finds nearest point of vector part to the specific point and returns its index and distance between it and target.
    Args:
        points_mm(NDArray): Array with points.
        target(tuple[float, float]): Target point.
        threshold(int): If number of points in vector part is less than threshold simple python like approach will be used.
        Otherwise, vectorized approach will be used.

    Returns:
        tuple[int, float]: Index of nearest point and distance to target.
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


def get_path_tsp(image: ProcessedImage, start_pos_mm: tuple[float, float], closed_candidates_num: int = 32) -> list[tuple[int, int, int]]:
    """
    Uses greedy nearest-neighbor algorithm (from Traveling Salesman Problem) to find path with lowers total draw time.
    Args:
        image(ProcessedImage): Processed Image.
        start_pos_mm(tuple[float, float]): Starting point in mm.
        closed_candidates_num(int): Number of top candidates that will be overviewed during proces of finding nearest between closed vector parts.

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
    used_parts = zeros(parts_num, dtype=bool)

    # Firstly we separate data about vector parts into different numpy array

    closed: NDArray[bool_] = empty(parts_num, dtype=bool)
    start: NDArray = empty(shape=(parts_num, 2), dtype=float64)
    end: NDArray = empty(shape=(parts_num, 2), dtype=float64)
    centers: NDArray = empty(shape=(parts_num, 2), dtype=float64)

    for index, part in enumerate(vector_parts, start=0):
        closed[index] = part.is_closed
        start[index] = part.start_point_mm
        end[index] = part.end_point_mm
        centers[index] = part.center_mm


    current_point: tuple[float, float] = start_pos_mm
    inf: float = float("inf")

    while True:

        # Firstly, controlling if we have unused vector parts
        unused: NDArray[bool_] = ~used_parts

        if not nany(unused):
            break

        # Then we start looking for the nearest vector part to the current point between opened and unused vector parts

        # Variables of iteration
        unused_open = unused & (~closed)
        best_open_index: int = -1
        best_open_distance: float = inf
        best_open_flip: bool = False

        if nany(unused_open):
            # Calculating distances to start
            distances_x_start: NDArray[float64] = start[:, 0] - current_point[0]
            distances_y_start: NDArray[float64] = start[:, 1] - current_point[1]
            distances_to_start: NDArray[float64] = distances_x_start ** 2 + distances_y_start ** 2

            # Calculating distances to end
            distances_x_end: NDArray[float64] = end[:, 0] - current_point[0]
            distances_y_end: NDArray[float64] = end[:, 1] - current_point[1]
            distances_to_end: NDArray[float64] = distances_x_end ** 2 + distances_y_end ** 2

            min_distance = nminimum(distances_to_start, distances_to_end)

            min_distance[~unused_open] = inf

            best_open_index = int(argmin(min_distance))
            best_open_distance = float(min_distance[best_open_index])
            best_open_flip = True if distances_to_end[best_open_index] < distances_to_start[best_open_index] else False


        # Then we look for the nearest vector part to the current point between closed vector parts

        # Variables of iteration
        unused_closed = unused & closed
        best_closed_index: int = -1
        best_closed_distance: float = inf
        best_closed_point_index: int = 0

        if nany(unused_closed):
            # Getting distances to center
            distance_center_start = centers[:, 0] - current_point[0]
            distance_center_end = centers[:, 1] - current_point[1]
            distances_to_center = distance_center_start ** 2 + distance_center_end ** 2

            distances_to_center[~unused_closed] = inf

            # Getting top n candidates
            top_candidates: int = min(closed_candidates_num, int(nsum(unused_closed)))
            cand_indexes: NDArray = argpartition(distances_to_center, top_candidates - 1)[:top_candidates]

            # Getting nearest vector, but this time only for top n candidates
            for index in cand_indexes:
                part: AnalyzedVectorPart =vector_parts[int(index)]
                points_mm: NDArray[float64] = part.points_mm

                if points_mm.shape[0] >= 2 and allclose(points_mm[0], points_mm[-1]):
                    points_mm = points_mm[:-1]

                point_index, point_distance = get_nearest_point(points_mm, current_point)

                if point_distance < best_closed_distance:
                    best_closed_index = index
                    best_closed_distance = point_distance
                    best_closed_point_index = point_index

        # Finally deciding which result is better in this iteration. Between opened parst or between closed parts
        best_distance: bool = best_open_distance < best_closed_distance # 1 for opened 0 for closed

        if best_distance:
            best_index: int = best_open_index
            flipping: int = int(best_open_flip)
            start_vertex_index: int = 0
        else:
            best_index: int = best_closed_index
            flipping: int = 0
            start_vertex_index: int = best_closed_point_index

        if best_index is None or best_index < 0:
            break


        # Saving data
        used_parts[best_index] = True
        path.append((best_index, flipping, start_vertex_index))

        # And after everything we need to update current position
        part: AnalyzedVectorPart = vector_parts[best_index]

        if part.is_closed:
            points_mm: NDArray[float64] = part.points_mm
            if points_mm.shape[0] >= 2 and allclose(points_mm[0], points_mm[-1]):
                points_mm = points_mm[:-1]

            if points_mm.shape[0] == 0:
                center_x, center_y = float(part.center_mm[0]), float(part.center_mm[1])
            else:
                center_x = float(points_mm[start_vertex_index, 0])
                center_y = float(points_mm[start_vertex_index, 1])
        else:
            if flipping:
                center_x, center_y = float(part.start_point_mm[0]), float(part.start_point_mm[1])
            else:
                center_x, center_y = float(part.end_point_mm[0]), float(part.end_point_mm[1])

        current_point = center_x, center_y

    return path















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






