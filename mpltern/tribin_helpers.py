import numpy as np
from typing import Sequence


def calc_ternary_indices(
    t,
    l,
    r,
    gridsize: int,
    extent: Sequence[float],
    edge_rule: str = "away_from_center",
    vertex_rule: str = "toward_center",
    center_direction: str = "tcorner",
):
    """Calculate ternary indices of triangles to which points are assigned.

    Parameters
    ----------
    t, l, r : np.ndarray
        Ternary coordinates of points.
    gridsize : int
        Number of triangles along each side of the whole triangle.
    extent : Sequence[float]
        Limits of the ternary axes, ``(tmin, tmax, lmin, lmax, rmin, rmax)``.
    edge_rule, vertex_rule, center_direction : str
        Rules for points exactly on edges, vertices, and the center, respectively.
        See `mpltern.ternary.TernaryAxes.tribin` for details.

    Returns
    -------
    st, sl, sr : float
        Grid spacings along the ternary axes.
    it, il, ir : np.ndarray
        Ternary indices of triangles.
    """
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

    on_edges = np.array([ft == it, fl == il, fr == ir])
    it, il, ir = _assign_edges(it, il, ir, on_edges, gridsize, edge_rule)

    it, il, ir = _assign_vertices(it, il, ir, gridsize, vertex_rule, center_direction)

    return st, sl, sr, it, il, ir


def _assign_edges(it, il, ir, on_edges, gridsize: int, edge_rule: str):
    """Assign points on grid edges to one of the two adjacent triangles.

    On a grid edge, except for its ends, exactly one of the coordinates is an
    integer, and the floored coordinates are the indices of the adjacent upward
    triangle. The point is either kept there or moved one step back along the axis
    with the integer coordinate, i.e., into the adjacent downward triangle. This is
    selected by the index for this axis according to ``edge_rule``.

    - "away_from_center": moved if it is at most ``gridsize / 3``, i.e., the index of
      the center, and kept otherwise. The point thus goes away from the center of the
      whole triangle. If the edge is on a line through the center, both the triangles
      are equally far, and the downward one is selected.
    - "toward_center": the opposite of "away_from_center", i.e., moved if it is above
      ``gridsize / 3`` and kept otherwise.
    - "away_from_corner": moved if it is the largest index and kept otherwise. The
      point thus goes away from the nearest corner of the whole triangle.
    - "away_from_side": kept if it is the smallest index and moved otherwise. The
      point thus goes away from the nearest side of the whole triangle.
    - "upward": always kept. The lower limits of the indices are thus inclusive and
      the upper ones exclusive, like the bins of `numpy.histogram`.
    - "downward": always moved.

    All are symmetric with respect to the three axes and mirror-symmetric.

    The points on the sides of the whole triangle are always kept, since there are no
    downward triangles outside.
    """
    indices = np.array([it, il, ir])

    if edge_rule == "away_from_center":
        is_moved = 3 * indices <= gridsize
    elif edge_rule == "toward_center":
        is_moved = 3 * indices > gridsize
    elif edge_rule == "away_from_corner":
        is_moved = indices == indices.max(axis=0)
    elif edge_rule == "away_from_side":
        is_moved = indices > indices.min(axis=0)
    elif edge_rule == "upward":
        is_moved = np.zeros_like(indices, dtype=bool)
    elif edge_rule == "downward":
        is_moved = np.ones_like(indices, dtype=bool)
    else:
        raise ValueError(f"Unknown edge_rule: {edge_rule!r}")

    is_moved &= indices != 0  # sides of the whole triangle

    is_edge = (on_edges.sum(axis=0) == 1) & (it + il + ir == gridsize - 1)
    step_t, step_l, step_r = is_moved & on_edges & is_edge

    return it - step_t, il - step_l, ir - step_r


def _assign_vertices(
    it,
    il,
    ir,
    gridsize: int,
    vertex_rule: str,
    center_direction: str,
):
    """Assign points on grid vertices to one of the adjacent triangles.

    The floored coordinates sum to ``gridsize - 1`` in upward triangles
    (including their edges) and to ``gridsize - 2`` in downward triangles.
    On a grid vertex, they sum to ``gridsize`` and thus match neither.

    Such a point is moved one step back along one axis, i.e., into an upward
    triangle, or along two axes, i.e., into a downward triangle. The axes are
    selected according to ``vertex_rule``.

    - "toward_center": all the axes with indices above ``gridsize / 3``, i.e., the
      index of the center. The point is thus moved into the triangle nearest to the
      center of the whole triangle. If an index is equal to ``gridsize / 3``, an
      upward and a downward triangle are equally near, and the upward one is selected.
    - "away_from_center": the opposite of "toward_center", i.e., all the axes with
      indices of at most ``gridsize / 3``. On the sides of the whole triangle, this
      would move the point outside, and hence the axis with the smaller nonzero index
      is selected, or both if they tie, i.e., in the middle of a side.
    - "away_from_corner": the axis with the largest index, or both if two axes tie.
      The point is thus moved away from the nearest corner of the whole triangle.
    - "away_from_side": all the axes with indices above the smallest one. The point
      is thus moved away from the nearest side of the whole triangle.

    The options differ only when all the three indices are different. All are
    symmetric with respect to the three axes and include the corners of the
    whole triangle.

    "toward_center" is complementary to the edge rule "away_from_center". If the points
    are on all the vertices and the midpoints of all the edges, each triangle not on
    the sides of the whole triangle gets two points in total, except for one at or
    next to the center, which gets three.

    The only exception is the center, where all the three indices are equal.
    There, the point is assigned according to ``center_direction`` irrespective of
    ``vertex_rule``. For, e.g., "tcorner", it is moved along the two axes other than
    t, i.e., into the downward triangle toward the corner for t. For "tside", it is
    moved along t, i.e., into the upward triangle toward the opposite side.
    """
    if center_direction not in (
        "tcorner", "lcorner", "rcorner", "tside", "lside", "rside"
    ):
        raise ValueError(f"Unknown center_direction: {center_direction!r}")

    indices = np.array([it, il, ir])

    if vertex_rule == "toward_center":
        is_moved = 3 * indices > gridsize
    elif vertex_rule == "away_from_center":
        is_moved = 3 * indices <= gridsize
        # On the sides, the above would move the points outside the whole triangle.
        is_side = (indices == 0).any(axis=0)
        smallest = np.where(indices == 0, gridsize, indices).min(axis=0)
        is_moved = np.where(is_side, indices == smallest, is_moved)
    elif vertex_rule == "away_from_corner":
        is_moved = indices == indices.max(axis=0)
    elif vertex_rule == "away_from_side":
        is_moved = indices > indices.min(axis=0)
    else:
        raise ValueError(f"Unknown vertex_rule: {vertex_rule!r}")

    is_vertex = it + il + ir == gridsize
    is_center = is_vertex & (it == il) & (il == ir)

    is_along = np.array([axis == center_direction[0] for axis in "tlr"])
    if center_direction.endswith("corner"):
        is_along = ~is_along
    is_along = is_along.reshape((3,) + (1,) * is_center.ndim)

    step_t, step_l, step_r = np.where(is_center, is_along, is_moved & is_vertex)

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
