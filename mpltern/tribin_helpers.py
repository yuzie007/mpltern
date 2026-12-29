import numpy as np
from typing import Sequence


def calc_ternary_indices(
    t,
    l,
    r,
    gridsize: int,
    extent: Sequence[float],
    vertex_away_from: str = "corner",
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
    it = np.floor(ft).astype(int)
    il = np.floor(fl).astype(int)
    ir = np.floor(fr).astype(int)

    it, il, ir = _assign_vertices(
        it, il, ir, gridsize, vertex_away_from, center_tiebreaker)

    return st, sl, sr, it, il, ir


def _assign_vertices(
    it,
    il,
    ir,
    gridsize: int,
    vertex_away_from: str,
    center_tiebreaker: str,
):
    """Assign points on grid vertices to one of the adjacent triangles.

    The floored coordinates sum to ``gridsize - 1`` in upward triangles
    (including their edges) and to ``gridsize - 2`` in downward triangles.
    On a grid vertex, they sum to ``gridsize`` and thus match neither.

    Such a point is moved one step back along one axis, i.e., into an upward
    triangle, or along two axes, i.e., into a downward triangle. The axes are
    selected according to ``vertex_away_from``.

    - "corner": the axis with the largest index, or both if two axes tie. The
      point is thus moved away from the nearest corner of the whole triangle.
    - "side": all the axes with indices above the smallest one. The point is thus
      moved away from the nearest side of the whole triangle.

    The options differ only when all the three indices are different. Both are
    symmetric with respect to the three axes and include the corners of the
    whole triangle.

    The only exception is the center, where all the three indices are equal.
    There, the point is moved along the two axes other than
    ``center_tiebreaker`` for "corner" and along ``center_tiebreaker`` for
    "side", i.e., into a downward and an upward triangle, respectively, which are
    the ones not selected for the surrounding vertices.
    """
    if center_tiebreaker not in ("t", "l", "r"):
        raise ValueError(f"Unknown center_tiebreaker: {center_tiebreaker!r}")

    is_vertex = it + il + ir == gridsize
    is_center = is_vertex & (it == il) & (il == ir)

    if vertex_away_from == "corner":
        threshold = np.maximum(np.maximum(it, il), ir)
        center_steps = [axis != center_tiebreaker for axis in "tlr"]
    elif vertex_away_from == "side":
        threshold = np.minimum(np.minimum(it, il), ir) + 1
        center_steps = [axis == center_tiebreaker for axis in "tlr"]
    else:
        raise ValueError(f"Unknown vertex_away_from: {vertex_away_from!r}")
    step_t = np.where(is_center, center_steps[0], is_vertex & (it >= threshold))
    step_l = np.where(is_center, center_steps[1], is_vertex & (il >= threshold))
    step_r = np.where(is_center, center_steps[2], is_vertex & (ir >= threshold))

    return it - step_t, il - step_l, ir - step_r


def _triangular_number(n: int) -> int:
    """Return ``1 + 2 + ... + n``, i.e., the number of items in ``n`` rows."""
    return n * (n + 1) // 2


def ternary_to_serial(gridsize: int, it: int, il: int, ir: int) -> int:
    r"""Convert ternary indices of triangles to serial index.

    Upward triangles are numbered first, followed by downward triangles.
    In each group, triangles are numbered row by row from the top (the largest
    ``it``) and from left to right (increasing ``ir``) in each row.
    For ``gridsize == 3``, the serial indices are as follows::

                   _
                  / \
                 / 0 \
               _/_____\_
              / \     / \
             / 1 \ 6 / 2 \
           _/_____\_/_____\_
          / \     / \     / \
         / 3 \ 7 / 4 \ 8 / 5 \
        /_____\_/_____\_/_____\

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

        The sum of the three indices is ``gridsize - 1`` for upward triangles
        and ``gridsize - 2`` for downward triangles.

    Returns
    -------
    i : int
        Serial index of triangles from ``0`` to ``gridsize ** 2 - 1``.
        If (``it``, ``il``, ``ir``) is out of the triangle with the grid size,
        ``i == -1``.

    Examples
    --------
    The following gives the correspondence between the ternary and the serial
    indices when ``gridsize == 3``.

    ================  =====  ========
    ``(it, il, ir)``  ``i``  Triangle
    ================  =====  ========
    ``(2, 0, 0)``     ``0``  upward
    ``(1, 1, 0)``     ``1``  upward
    ``(1, 0, 1)``     ``2``  upward
    ``(0, 2, 0)``     ``3``  upward
    ``(0, 1, 1)``     ``4``  upward
    ``(0, 0, 2)``     ``5``  upward
    ``(1, 0, 0)``     ``6``  downward
    ``(0, 1, 0)``     ``7``  downward
    ``(0, 0, 1)``     ``8``  downward
    ================  =====  ========
    """
    tmpt = (0 <= it) & (it <= gridsize)
    tmpl = (0 <= il) & (il <= gridsize)
    tmpr = (0 <= ir) & (ir <= gridsize)
    is_inside = tmpt & tmpl & tmpr

    is_upward = it + il + ir == gridsize - 1

    # row from the top in each group; the n-th row (n = 0, 1, ...) has n + 1
    # triangles, and hence there are 1 + 2 + ... + n triangles above it
    row = np.where(is_upward, gridsize - 1, gridsize - 2) - it
    i = _triangular_number(row) + ir

    # downward triangles are numbered after all the upward triangles
    i = np.where(is_upward, i, i + _triangular_number(gridsize))

    return np.where(is_inside, i, -1)


def serial_to_ternary(gridsize: int, i: int) -> Sequence[int]:
    """Convert serial index of triangles to ternary indices.

    This is the inverse of `ternary_to_serial`. See there for the numbering.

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
    n_upward = _triangular_number(gridsize)
    is_upward = i < n_upward

    # serial index in each group of upward and downward triangles
    j = np.where(is_upward, i, i - n_upward)

    # row from the top, i.e., the largest integer that satisfies
    # row * (row + 1) / 2 <= j
    row = (np.floor(np.sqrt(8 * j + 1)).astype(int) - 1) // 2

    it = np.where(is_upward, gridsize - 1, gridsize - 2) - row
    ir = j - _triangular_number(row)  # position from the left in the row
    il = row - ir

    return it, il, ir
