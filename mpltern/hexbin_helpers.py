import numpy as np
from typing import Sequence


def calc_ternary_indices(t, l, r, gridsize: int, extent: Sequence[float]):
    tmin, tmax, lmin, lmax, rmin, rmax = extent

    # side lengths along ternary axes
    st = (tmax - tmin) / gridsize
    sl = (lmax - lmin) / gridsize
    sr = (rmax - rmin) / gridsize

    # ternary coordinates in fraction of (st, sl, sr)
    ft = (t - tmin) / st
    fl = (l - lmin) / sl
    fr = (r - rmin) / sr

    # Round to the nearest integers. Half-integers are always rounded up, unlike
    # `np.rint`, which rounds them to even and thus distributes points on hexagon
    # edges unevenly.
    it0 = np.floor(ft + 0.5).astype(int)
    il0 = np.floor(fl + 0.5).astype(int)
    ir0 = np.floor(fr + 0.5).astype(int)

    # The indices of a hexagon must sum to `gridsize`, but the sum can differ by
    # one because the coordinates are rounded independently. This occurs in the
    # triangle around each corner of the hexagons whose vertices are the
    # midpoints of the three edges meeting there. In such a case, the index with
    # the largest rounding error is corrected to give the nearest hexagon.
    # https://www.redblobgames.com/grids/hexagons/#rounding
    # https://stackoverflow.com/a/37205672
    excess = it0 + il0 + ir0 - gridsize  # -1, 0, or 1

    # axes with the largest rounding error
    errors = np.array([abs(ft - it0), abs(fl - il0), abs(fr - ir0)])
    is_max = errors == errors.max(axis=0)

    # If two axes tie, the point is on the edge shared by two hexagons, and
    # correcting either axis gives one of them. To select one, the axes are
    # ordered circularly, i.e., t precedes l, l precedes r, and r precedes t.
    # The hexagon with the larger index on the preceding axis is selected.
    #
    # - excess == -1: The preceding axis is corrected, i.e., increased by one.
    #   Example: (0.4, 0.4, 0.2) -> (0, 0, 0) -> (1, 0, 0)
    # - excess == +1: The following axis is corrected, i.e., decreased by one.
    #   Example: (0.5, 0.5, 0.0) -> (1, 1, 0) -> (1, 0, 0)
    #
    # In this way, each hexagon gets one of every two opposite edges, and the
    # three axes are treated equivalently.
    #
    # To increase the index, the preceding axis is selected, and thus an axis
    # loses the tie if the previous one also has the largest error. To decrease
    # the index, it loses if the next one also has the largest error. Without a
    # tie, the axis with the largest error never loses.
    prev_is_max = np.roll(is_max, +1, axis=0)
    next_is_max = np.roll(is_max, -1, axis=0)
    loses_tie = np.where(excess < 0, prev_is_max, next_is_max)

    # axis to be corrected
    axis = np.argmax(is_max & ~loses_tie, axis=0)

    # Correct only the selected axis. Nothing changes if excess == 0.
    it = it0 - excess * (axis == 0)
    il = il0 - excess * (axis == 1)
    ir = ir0 - excess * (axis == 2)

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
        Serial index of hexagons from ``0`` to ``(g + 1) * (g + 2) // 2 - 1``.
        If (``it``, ``il``, ``ir``) is out of the triangle with the grid size,
        ``i == -1``.

    Examples
    --------
    The following gives the correspondence between the ternary and the serial
    indices when ``g == 3``.
    +------------------+-------+
    | ``(it, il, ir)`` | ``i`` |
    +==================+=======+
    | ``(3, 0, 0)``    | ``0`` |
    | ``(2, 1, 0)``    | ``1`` |
    | ``(2, 0, 1)``    | ``2`` |
    | ``(1, 2, 0)``    | ``3`` |
    | ``(1, 1, 1)``    | ``4`` |
    | ``(1, 0, 2)``    | ``5`` |
    | ``(0, 3, 0)``    | ``6`` |
    | ``(0, 2, 1)``    | ``7`` |
    | ``(0, 1, 2)``    | ``8`` |
    | ``(0, 0, 3)``    | ``9`` |
    +------------------+-------+
    """
    tmpt = (0 <= it) & (it <= gridsize)
    tmpl = (0 <= il) & (il <= gridsize)
    tmpr = (0 <= ir) & (ir <= gridsize)
    is_inside = tmpt & tmpl & tmpr
    i = (gridsize - it) * (gridsize - it + 1) // 2 + ir
    return np.where(is_inside, i, -1)


def serial_to_ternary(gridsize: int, i: int) -> Sequence[int]:
    """Convert serial index of hexagons to ternary indices.

    Parameters
    ----------
    gridsize : int
        Grid size.
    i : int
        Serial index of hexagons from ``0`` to ``(g + 1) * (g + 2) // 2 - 1``.

    Returns
    -------
    (it, il, ir) : Tuple[int]
        Ternary indices of hexagons.

        https://en.wikipedia.org/wiki/Triangular_number#Triangular_roots_and_tests_for_triangular_numbers
    """
    it = gridsize - (np.floor(np.sqrt(8 * i + 1)).astype(int) - 1) // 2
    ir = i - (gridsize - it) * (gridsize - it + 1) // 2
    il = gridsize - (it + ir)
    return it, il, ir
