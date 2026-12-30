import numpy as np
from typing import Sequence


def calc_ternary_indices(
    t,
    l,
    r,
    gridsize: int,
    extent: Sequence[float],
    edge_rule: str = "cyclic",
    vertex_rule: str = "cyclic",
    center_direction: str = "t",
):
    """Calculate ternary indices of hexagons to which points are assigned.

    Parameters
    ----------
    t, l, r : np.ndarray
        Ternary coordinates of points.
    gridsize : int
        Number of grid intervals along each side of the whole triangle.
    extent : Sequence[float]
        Limits of the ternary axes, ``(tmin, tmax, lmin, lmax, rmin, rmax)``.
    edge_rule, vertex_rule, center_direction : str
        Rules for points exactly on edges, vertices, and the center, respectively.
        See `mpltern.ternary.TernaryAxes.hexbin` for details.

    Returns
    -------
    st, sl, sr : float
        Grid spacings along the ternary axes.
    it, il, ir : np.ndarray
        Ternary indices of hexagons.
    """
    tmin, tmax, lmin, lmax, rmin, rmax = extent

    # side lengths along ternary axes
    st = (tmax - tmin) / gridsize
    sl = (lmax - lmin) / gridsize
    sr = (rmax - rmin) / gridsize

    # ternary coordinates in units of (st, sl, sr) / 6
    # In these units, hexagon centers are multiples of 6, and the midpoints of
    # hexagon edges and hexagon vertices are multiples of 3 and 2, respectively.
    # They are thus all integers, and their rounding errors tie exactly.
    ft6 = 6 * (t - tmin) / st
    fl6 = 6 * (l - lmin) / sl
    fr6 = 6 * (r - rmin) / sr

    # Round to the nearest hexagon indices. Half-integers are always rounded up,
    # unlike `np.rint`, which rounds them to even and thus distributes points on
    # hexagon edges unevenly.
    it = np.floor((ft6 + 3) / 6).astype(int)
    il = np.floor((fl6 + 3) / 6).astype(int)
    ir = np.floor((fr6 + 3) / 6).astype(int)

    # The indices of a hexagon must sum to `gridsize`, but the sum can differ by
    # one because the coordinates are rounded independently. This occurs in the
    # triangle around each corner of the hexagons whose vertices are the
    # midpoints of the three edges meeting there. In such a case, the index with
    # the largest rounding error is corrected to give the nearest hexagon.
    # https://www.redblobgames.com/grids/hexagons/#rounding
    # https://stackoverflow.com/a/37205672
    excess = it + il + ir - gridsize  # -1, 0, or 1

    # axes with the largest rounding error
    errors = np.array([abs(ft6 - 6 * it), abs(fl6 - 6 * il), abs(fr6 - 6 * ir)])
    is_max = errors == errors.max(axis=0)

    # If all the three axes tie, the point is on the vertex shared by three
    # hexagons, and correcting any axis gives one of them. The axis with the
    # smallest index is that for the nearest side of the triangle. For "cyclic",
    # the axis preceding it is corrected, where t precedes l, l precedes r, and r
    # precedes t. For "anticyclic", the order is reversed.
    #
    # - excess == -1: The index of the preceding axis is increased by one.
    #   Example for "cyclic": (1/3, 4/3, 4/3) -> (0, 1, 1) -> (0, 1, 2)
    # - excess == +1: The index of the preceding axis is decreased by one.
    #   Example for "cyclic": (2/3, 5/3, 5/3) -> (1, 2, 2) -> (1, 2, 1)
    #
    # The points are thus assigned along the nearest side, and the direction
    # alternates from one line of vertices to the next. In this way, each interior
    # hexagon gets two vertices, except for one at or next to the center of the
    # triangle, which gets three.
    #
    # If two axes have the smallest index, one of them is selected in the same
    # order, i.e., the following one for excess == -1 and the preceding one for
    # excess == +1.
    #
    # On the center of the triangle, all the three indices are equal, and the axis
    # given by `center_direction` is corrected.
    is_vertex = is_max.all(axis=0)
    indices = np.array([it, il, ir])
    is_min = indices == indices.min(axis=0)
    prev_is_min = np.roll(is_min, +1, axis=0)
    next_is_min = np.roll(is_min, -1, axis=0)
    if vertex_rule == "cyclic":
        is_nearest = is_min & ~np.where(excess < 0, next_is_min, prev_is_min)
        is_corrected = np.roll(is_nearest, -1, axis=0)
    elif vertex_rule == "anticyclic":
        is_nearest = is_min & ~np.where(excess < 0, prev_is_min, next_is_min)
        is_corrected = np.roll(is_nearest, +1, axis=0)
    else:
        raise ValueError(f"Unknown vertex_rule: {vertex_rule!r}")
    is_max = np.where(is_vertex, is_corrected, is_max)
    is_center = is_vertex & is_min.all(axis=0)

    # If two axes tie, i.e., have the same largest rounding error, the point is on
    # the edge shared by two hexagons, and correcting either axis gives one of
    # them. The axis to be corrected is selected by the order of the two axes. For
    # "cyclic", t precedes l, l precedes r, and r precedes t, and the points are
    # assigned from the preceding to the following axis. For "anticyclic", the
    # order is reversed.
    #
    # - excess == -1: The following axis is corrected, i.e., increased by one.
    #   Example for "cyclic": (0.4, 0.4, 0.2) -> (0, 0, 0) -> (0, 1, 0)
    # - excess == +1: The preceding axis is corrected, i.e., decreased by one.
    #   Example for "cyclic": (0.5, 0.5, 0.0) -> (1, 1, 0) -> (0, 1, 0)
    #
    # The two examples are on the same edge, and both the corrections give the same
    # hexagon. In this way, each hexagon gets one of every two opposite edges, and
    # the three axes are treated equivalently.
    #
    # For "cyclic", an axis thus loses the tie if the next one also has the largest
    # error for excess == -1, or if the previous one also has for excess == +1. For
    # "anticyclic", the next and the previous ones are swapped. Without a tie,
    # the axis with the largest error never loses.
    prev_is_max = np.roll(is_max, +1, axis=0)
    next_is_max = np.roll(is_max, -1, axis=0)
    if edge_rule == "cyclic":
        loses_tie = np.where(excess < 0, next_is_max, prev_is_max)
    elif edge_rule == "anticyclic":
        loses_tie = np.where(excess < 0, prev_is_max, next_is_max)
    else:
        raise ValueError(f"Unknown edge_rule: {edge_rule!r}")

    if center_direction not in ("t", "l", "r"):
        raise ValueError(f"Unknown center_direction: {center_direction!r}")

    # axis to be corrected
    axis = np.argmax(is_max & ~loses_tie, axis=0)
    axis = np.where(is_center, "tlr".index(center_direction), axis)

    # Correct only the selected axis. Nothing changes if excess == 0.
    it -= excess * (axis == 0)
    il -= excess * (axis == 1)
    ir -= excess * (axis == 2)

    return st, sl, sr, it, il, ir


def ternary_to_serial(gridsize: int, it: int, il: int, ir: int) -> int:
    """Convert ternary indices of hexagons to serial index.

    Parameters
    ----------
    gridsize : int
        Grid size.
    it : int
        Index for the t axis.
    il : int
        Index for the l axis.
    ir : int
        Index for the r axis.

    Returns
    -------
    i : int
        Serial index of hexagons from ``0`` to
        ``(gridsize + 1) * (gridsize + 2) // 2 - 1``.
        If (``it``, ``il``, ``ir``) is out of the triangle with the grid size,
        ``i == -1``.

    Examples
    --------
    The following gives the correspondence between the ternary and the serial
    indices when ``gridsize == 3``.

    ================  =====
    ``(it, il, ir)``  ``i``
    ================  =====
    ``(3, 0, 0)``     ``0``
    ``(2, 1, 0)``     ``1``
    ``(2, 0, 1)``     ``2``
    ``(1, 2, 0)``     ``3``
    ``(1, 1, 1)``     ``4``
    ``(1, 0, 2)``     ``5``
    ``(0, 3, 0)``     ``6``
    ``(0, 2, 1)``     ``7``
    ``(0, 1, 2)``     ``8``
    ``(0, 0, 3)``     ``9``
    ================  =====
    """
    tmpt = (0 <= it) & (it <= gridsize)
    tmpl = (0 <= il) & (il <= gridsize)
    tmpr = (0 <= ir) & (ir <= gridsize)
    is_inside = tmpt & tmpl & tmpr
    i = (gridsize - it) * (gridsize - it + 1) // 2 + ir
    return np.where(is_inside, i, -1)


def serial_to_ternary(gridsize: int, i: int) -> Sequence[int]:
    """Convert serial index of hexagons to ternary indices.

    This is the inverse of `ternary_to_serial`. See there for the numbering.
    The row of the hexagon is obtained from the triangular root of the serial index.

    https://en.wikipedia.org/wiki/Triangular_number#Triangular_roots_and_tests_for_triangular_numbers

    Parameters
    ----------
    gridsize : int
        Grid size.
    i : int
        Serial index of hexagons from ``0`` to
        ``(gridsize + 1) * (gridsize + 2) // 2 - 1``.

    Returns
    -------
    (it, il, ir) : Tuple[int]
        Ternary indices of hexagons.
    """
    it = gridsize - (np.floor(np.sqrt(8 * i + 1)).astype(int) - 1) // 2
    ir = i - (gridsize - it) * (gridsize - it + 1) // 2
    il = gridsize - (it + ir)
    return it, il, ir
