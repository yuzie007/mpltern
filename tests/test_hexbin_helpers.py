from pathlib import Path

import numpy as np
import pytest

from mpltern.datasets import get_integer_triangular_grid
from mpltern.hexbin_helpers import (
    calc_ternary_indices,
    serial_to_ternary,
    ternary_to_serial,
)

edge_rules = ("cyclic", "anticyclic")

vertex_rules = ("cyclic", "anticyclic")

# In the tables below, the points are given by integers, and `extent` is from 0 to the
# sum of the coordinates, so that the grid spacing is also an integer.

# points on edges and the hexagons that they are assigned to for each of `edge_rules`
# The first rounding gives too large indices for the former and too small ones for the
# latter.
edges = (
    # gridsize, point, expected
    (1, (0, 1, 1), ((0, 0, 1), (0, 1, 0))),
    (1, (1, 2, 2), ((0, 0, 1), (0, 1, 0))),
)

# vertices and the hexagons that they are assigned to for each of `vertex_rules`
vertices = (
    # gridsize, point, expected
    (4, (1, 4, 7), ((0, 1, 3), (0, 2, 2))),  # line closest to the side of t = 0
    (4, (2, 5, 5), ((1, 2, 1), (1, 1, 2))),  # next line with reversed direction
    (4, (1, 1, 10), ((1, 0, 3), (0, 1, 3))),  # equally close to two sides
    (4, (2, 2, 8), ((1, 1, 2), (1, 1, 2))),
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


# The rules are symmetric only with respect to the cyclic permutations of the three
# axes. The others exchange "cyclic" and "anticyclic".
cyclic_permutations = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]


@pytest.mark.parametrize("axes", cyclic_permutations)
@pytest.mark.parametrize("edge_rule", edge_rules)
@pytest.mark.parametrize("gridsize, point, expected", edges)
def test_edge_rule(
    gridsize: int,
    point: tuple[int, int, int],
    expected: tuple[tuple[int, int, int], ...],
    edge_rule: str,
    axes: tuple[int, int, int],
) -> None:
    """Test if points on edges are assigned to the correct hexagons."""
    point = np.array(point)[list(axes)]
    expected = np.array(expected[edge_rules.index(edge_rule)])[list(axes)]
    _, _, _, *indices = calc_ternary_indices(
        *point[:, None], gridsize, (0, sum(point)) * 3, edge_rule=edge_rule)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize("axes", cyclic_permutations)
@pytest.mark.parametrize("vertex_rule", vertex_rules)
@pytest.mark.parametrize("gridsize, point, expected", vertices)
def test_vertex_rule(
    gridsize: int,
    point: tuple[int, int, int],
    expected: tuple[tuple[int, int, int], ...],
    vertex_rule: str,
    axes: tuple[int, int, int],
) -> None:
    """Test if points on vertices are assigned to the correct hexagons."""
    point = np.array(point)[list(axes)]
    expected = np.array(expected[vertex_rules.index(vertex_rule)])[list(axes)]
    _, _, _, *indices = calc_ternary_indices(
        *point[:, None], gridsize, (0, sum(point)) * 3, vertex_rule=vertex_rule)
    np.testing.assert_array_equal(np.ravel(indices), expected)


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


@pytest.mark.parametrize("gridsize", [5, 6])
def test_edges_are_even(gridsize: int) -> None:
    """Test if points on edge midpoints are distributed evenly to hexagons."""
    # Points with odd coordinates are on edge midpoints; the others on centers.
    points = np.array(get_integer_triangular_grid(2 * gridsize))
    points = points[:, (points % 2 == 1).any(axis=0)]

    extent = (0, 2 * gridsize) * 3
    _, _, _, *indices = calc_ternary_indices(*points, gridsize, extent)
    i = ternary_to_serial(gridsize, *indices)

    n = (gridsize + 1) * (gridsize + 2) // 2
    counts = np.bincount(i, minlength=n)
    assert counts.sum() == points.shape[1]

    # Each edge is shared by two hexagons, and thus each hexagon should get half
    # of its edges inside the triangle, i.e., 3 for the interior hexagons, 2 for
    # those on the sides, and 1 for those on the corners.
    hexagons = np.array(serial_to_ternary(gridsize, np.arange(n)))
    counts_ref = 3 - (hexagons == 0).sum(axis=0)
    np.testing.assert_array_equal(counts, counts_ref)


@pytest.mark.parametrize("vertex_rule", vertex_rules)
@pytest.mark.parametrize("gridsize, center", [(5, (1, 2, 2)), (6, (2, 2, 2))])
def test_vertices_are_even(
    gridsize: int,
    center: tuple[int, int, int],
    vertex_rule: str,
) -> None:
    """Test if points on vertices are distributed evenly to hexagons."""
    # Points with coordinates not divisible by 3 are on vertices.
    points = np.array(get_integer_triangular_grid(3 * gridsize))
    points = points[:, (points % 3 != 0).all(axis=0)]

    extent = (0, 3 * gridsize) * 3
    _, _, _, *indices = calc_ternary_indices(
        *points, gridsize, extent, vertex_rule=vertex_rule)
    i = ternary_to_serial(gridsize, *indices)

    n = (gridsize + 1) * (gridsize + 2) // 2
    counts = np.bincount(i, minlength=n)

    # Each vertex is shared by three hexagons, and thus the interior hexagons
    # should get 2, and those on the sides 1. Those on the corners get 0, and
    # the one at (or next to) the center gets the remaining one.
    hexagons = np.array(serial_to_ternary(gridsize, np.arange(n)))
    counts_ref = 2 - (hexagons == 0).sum(axis=0)
    counts_ref[ternary_to_serial(gridsize, *center)] += 1
    np.testing.assert_array_equal(counts, counts_ref)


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
