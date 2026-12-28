import numpy as np
from typing import Sequence


def calc_ternary_indices(
    t,
    l,
    r,
    gridsize: int,
    extent: Sequence[float],
    vertex_step_back: str = "largest",
    center_tiebreaker: str = "t",
):
    tmin, tmax, lmin, lmax, rmin, rmax = extent

    # side lengths along ternary axes
    st = (tmax - tmin) / gridsize
    sl = (lmax - lmin) / gridsize
    sr = (rmax - rmin) / gridsize

    # ternary coordinates in fraction of (st, sl, sr)
    ft = (t - tmin) / st
    fl = (l - lmin) / sl
    fr = (r - rmin) / sr

    # first rounding
    it0 = np.floor(ft).astype(int)
    il0 = np.floor(fl).astype(int)
    ir0 = np.floor(fr).astype(int)

    it, il, ir = _assign_vertices(
        it0, il0, ir0, gridsize, vertex_step_back, center_tiebreaker)

    return st, sl, sr, it, il, ir


def _assign_vertices(
    it,
    il,
    ir,
    gridsize: int,
    step_back: str,
    center_tiebreaker: str,
):
    """Assign points on grid vertices to one of the adjacent triangles.

    The floored coordinates sum to ``gridsize - 1`` in upward triangles
    (including their edges) and to ``gridsize - 2`` in downward triangles.
    On a grid vertex, they sum to ``gridsize`` and thus match neither.

    Such a point is moved one step back along one axis, i.e., into an upward
    triangle, or along two axes, i.e., into a downward triangle. The axes are
    selected according to ``step_back``.

    - "largest": the axis with the largest index, or both if two axes tie.
    - "above-smallest": all the axes with indices above the smallest one.

    The options differ only when all the three indices are different. Both are
    symmetric with respect to the three axes and include the corners of the
    whole triangle.

    The only exception is the center, where all the three indices are equal.
    There, the point is moved along the two axes other than
    ``center_tiebreaker`` for "largest" and along ``center_tiebreaker`` for
    "above-smallest", i.e., into a downward and an upward triangle,
    respectively, which are the ones not selected for the surrounding vertices.
    """
    is_vertex = it + il + ir == gridsize
    is_center = is_vertex & (it == il) & (il == ir)

    if step_back == "largest":
        threshold = np.maximum(np.maximum(it, il), ir)
        center_steps = [axis != center_tiebreaker for axis in "tlr"]
    elif step_back == "above-smallest":
        threshold = np.minimum(np.minimum(it, il), ir) + 1
        center_steps = [axis == center_tiebreaker for axis in "tlr"]
    else:
        raise ValueError(f"Unknown step_back: {step_back!r}")
    step_t = np.where(is_center, center_steps[0], is_vertex & (it >= threshold))
    step_l = np.where(is_center, center_steps[1], is_vertex & (il >= threshold))
    step_r = np.where(is_center, center_steps[2], is_vertex & (ir >= threshold))

    return it - step_t, il - step_l, ir - step_r


def ternary_to_serial(gridsize: int, it: int, il: int, ir: int) -> int:
    """Convert serial index of triangles from ternary indices.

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
        Serial index of triangles from ``0`` to ``gridsize ** 2 - 1``.
        If (``it``, ``il``, ``ir``) is out of the triangle with the grid size,
        ``i == -1``.
        Upward triangles come first, followed by downward triangles.

    Examples
    --------
    The following gives the correspondence between the ternary and the serial
    indices when ``g == 3``.
    +------------------+-------+
    | ``(it, il, ir)`` | ``i`` |
    +==================+=======+
    | ``(2, 0, 0)``    | ``0`` |
    | ``(1, 1, 0)``    | ``1`` |
    | ``(1, 0, 1)``    | ``2`` |
    | ``(0, 2, 0)``    | ``3`` |
    | ``(0, 1, 1)``    | ``4`` |
    | ``(0, 0, 2)``    | ``5`` |
    | ``(1, 0, 0)``    | ``6`` |
    | ``(0, 1, 0)``    | ``7`` |
    | ``(0, 0, 1)``    | ``8`` |
    +------------------+-------+
    """
    tmpt = (0 <= it) & (it <= gridsize)
    tmpl = (0 <= il) & (il <= gridsize)
    tmpr = (0 <= ir) & (ir <= gridsize)
    is_inside = tmpt & tmpl & tmpr
    i0 = (gridsize - it - 1) * (gridsize - it) // 2 + ir
    shift = gridsize * (gridsize + 1) // 2
    i1 = (gridsize - it - 2) * (gridsize - it - 1) // 2 + ir
    i = np.where(it + il + ir + 1 == gridsize, i0, i1 + shift)
    return np.where(is_inside, i, -1)


def serial_to_ternary(gridsize: int, i: int) -> Sequence[int]:
    """Convert ternary indices of triangles to serial index.

    Parameters
    ----------
    gridsize : int
        Grid size.
    i : int
        Serial index of triangles from ``0`` to ``gridsize ** 2 - 1``.

    Returns
    -------
    (it, il, ir) : Tuple[int]
        Ternary indices of triangles.
    """
    upward = (i < gridsize * (gridsize + 1) // 2)

    i0 = np.where(upward, i, 0)

    it0 = (gridsize - 1) - (np.floor(np.sqrt(8 * i0 + 1)).astype(int) - 1) // 2
    ir0 = i0 - (gridsize - it0 - 1) * (gridsize - it0) // 2
    il0 = gridsize - (it0 + ir0 + 1)

    i1 = np.where(upward, 0, i - gridsize * (gridsize + 1) // 2)

    it1 = (gridsize - 2) - (np.floor(np.sqrt(8 * i1 + 1)).astype(int) - 1) // 2
    ir1 = i1 - (gridsize - it1 - 2) * (gridsize - it1 - 1) // 2
    il1 = gridsize - (it1 + ir1 + 2)

    it = np.where(upward, it0, it1)
    il = np.where(upward, il0, il1)
    ir = np.where(upward, ir0, ir1)

    return it, il, ir
