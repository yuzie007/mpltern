from pathlib import Path

import numpy as np
import pytest

from mpltern.datasets import get_integer_triangular_grid
from mpltern.hexbin_helpers import (
    calc_ternary_indices,
    serial_to_ternary,
    ternary_to_serial,
)

# hexagons that the center is assigned to
centers = (
    # gridsize, center_direction, expected
    (4, "t", (2, 1, 1)),
    (4, "l", (1, 2, 1)),
    (4, "r", (1, 1, 2)),
    (5, "t", (1, 2, 2)),
    (5, "l", (2, 1, 2)),
    (5, "r", (2, 2, 1)),
    # The center is not on a vertex but on the center of a hexagon.
    (6, "t", (2, 2, 2)),
    (6, "l", (2, 2, 2)),
    (6, "r", (2, 2, 2)),
)


@pytest.mark.parametrize("gridsize", [5, 6])
def test_edge_midpoints(gridsize: int) -> None:
    """Test if points on edge midpoints are distributed evenly to hexagons."""
    # Points with odd coordinates are on edge midpoints; the others on centers.
    points = np.array(get_integer_triangular_grid(2 * gridsize))
    points = points[:, (points % 2 == 1).any(axis=0)]

    extent = (0, 2 * gridsize, 0, 2 * gridsize, 0, 2 * gridsize)
    _, _, _, *indices = calc_ternary_indices(*points, gridsize, extent)
    i = ternary_to_serial(gridsize, *indices)

    n = (gridsize + 1) * (gridsize + 2) // 2
    counts = np.bincount(i, minlength=n)
    assert counts.sum() == points.shape[1]

    # Each edge is shared by two hexagons, and thus each hexagon should get half
    # of its edges inside the triangle, i.e., 3 for the interior hexagons, 2 for
    # those on the sides, and 1 for those on the corners.
    centers = np.array(serial_to_ternary(gridsize, np.arange(n)))
    counts_ref = 3 - (centers == 0).sum(axis=0)
    np.testing.assert_array_equal(counts, counts_ref)


@pytest.mark.parametrize("rule", ["cyclic", "anticyclic"])
@pytest.mark.parametrize("gridsize, center", [(5, (1, 2, 2)), (6, (2, 2, 2))])
def test_vertices(
    gridsize: int,
    center: tuple[int, int, int],
    rule: str,
) -> None:
    """Test if points on vertices are distributed evenly to hexagons."""
    # Points with coordinates not divisible by 3 are on vertices.
    points = np.array(get_integer_triangular_grid(3 * gridsize))
    points = points[:, (points % 3 != 0).all(axis=0)]

    extent = (0, 3 * gridsize, 0, 3 * gridsize, 0, 3 * gridsize)
    _, _, _, *indices = calc_ternary_indices(
        *points, gridsize, extent, vertex_rule=rule)
    i = ternary_to_serial(gridsize, *indices)

    n = (gridsize + 1) * (gridsize + 2) // 2
    counts = np.bincount(i, minlength=n)

    # Each vertex is shared by three hexagons, and thus the interior hexagons
    # should get 2, and those on the sides 1. Those on the corners get 0, and
    # the one at (or next to) the center gets the remaining one.
    centers = np.array(serial_to_ternary(gridsize, np.arange(n)))
    counts_ref = 2 - (centers == 0).sum(axis=0)
    counts_ref[ternary_to_serial(gridsize, *center)] += 1
    np.testing.assert_array_equal(counts, counts_ref)


@pytest.mark.parametrize("a, b", [(1, 0), (2, 1)])
# expected: axes toward which points on the l-r, r-t, and t-l edges are assigned
@pytest.mark.parametrize(
    "rule, expected", [("cyclic", "rtl"), ("anticyclic", "lrt")]
)
def test_edge_rule(rule: str, expected: str, a: int, b: int) -> None:
    """Test if points on edges are assigned to the correct hexagons."""
    # points on the l-r, r-t, and t-l edges
    # The first rounding gives too large indices for (1, 0) and too small ones for
    # (2, 1).
    points = np.array([(b, a, a), (a, b, a), (a, a, b)]).T
    n = 2 * a + b
    _, _, _, *indices = calc_ternary_indices(
        *points, 1, (0, n, 0, n, 0, n), edge_rule=rule)
    selected = "".join("tlr"[i] for i in np.argmax(indices, axis=0))
    np.testing.assert_array_equal(np.sum(indices, axis=0), 1)
    assert selected == expected


points_for_vertex_rule = [
    # the line of vertices closest to the side of t = 0
    ((1, 4, 7), "cyclic", (0, 1, 3)),
    ((1, 4, 7), "anticyclic", (0, 2, 2)),
    # the next line, where the direction is reversed
    ((2, 5, 5), "cyclic", (1, 2, 1)),
    ((2, 5, 5), "anticyclic", (1, 1, 2)),
    # equally close to the sides of t = 0 and l = 0
    ((1, 1, 10), "cyclic", (1, 0, 3)),
    ((1, 1, 10), "anticyclic", (0, 1, 3)),
    ((2, 2, 8), "cyclic", (1, 1, 2)),
    ((2, 2, 8), "anticyclic", (1, 1, 2)),
]


# points on vertices for gridsize == 4, where hexagon centers are multiples of 3
@pytest.mark.parametrize("point, rule, expected", points_for_vertex_rule)
@pytest.mark.parametrize("shift", [0, 1, 2])
def test_vertex_rule(
    point: tuple[int, int, int],
    rule: str,
    expected: tuple[int, int, int],
    shift: int,
) -> None:
    """Test if points on vertices are assigned to the correct hexagons."""
    # The three axes should be equivalent.
    _, _, _, *indices = calc_ternary_indices(
        *np.roll(point, shift), 4, (0, 12, 0, 12, 0, 12),
        vertex_rule=rule)
    np.testing.assert_array_equal(np.ravel(indices), np.roll(expected, shift))


@pytest.mark.parametrize("gridsize, center_direction, expected", centers)
def test_center_direction(
    gridsize: int,
    center_direction: str,
    expected: tuple[int, int, int],
) -> None:
    """Test if the point on the center is assigned to the correct hexagon."""
    # `extent` is chosen so that both the point and the grid spacing are integers.
    _, _, _, *indices = calc_ternary_indices(
        *np.full((3, 1), gridsize), gridsize, (0, 3 * gridsize) * 3,
        center_direction=center_direction)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize(
    "option", ["edge_rule", "vertex_rule", "center_direction"]
)
def test_unknown_option(option: str) -> None:
    """Test if unknown values of the options raise an error."""
    with pytest.raises(ValueError, match=f"Unknown {option}"):
        calc_ternary_indices(
            *np.ones((3, 1)), 3, (0, 3, 0, 3, 0, 3), **{option: "unknown"})


def load_indices() -> np.ndarray:
    """Load reference ``gridsize``, ternary indices, and serial indices."""
    path = Path(__file__).parent / "hexbin_indices.txt"
    return np.loadtxt(path, dtype=int, unpack=True)


def test_ternary_to_serial() -> None:
    """Test if ternary indices of hexagons are converted to serial ones."""
    gridsize, it, il, ir, i = load_indices()
    actual = ternary_to_serial(gridsize, it, il, ir)
    np.testing.assert_array_equal(actual, i)


def test_serial_to_ternary() -> None:
    """Test if serial indices of hexagons are converted to ternary ones."""
    gridsize, it, il, ir, i = load_indices()
    actual = serial_to_ternary(gridsize, i)
    np.testing.assert_array_equal(actual, (it, il, ir))
