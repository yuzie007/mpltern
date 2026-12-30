from itertools import permutations
from pathlib import Path

import numpy as np
import pytest

from mpltern.tribin_helpers import (
    calc_ternary_indices,
    serial_to_ternary,
    ternary_to_serial,
)

edge_rules = (
    "away_from_center",
    "toward_center",
    "away_from_corner",
    "away_from_side",
    "upward",
    "downward",
)

vertex_rules = (
    "toward_center",
    "away_from_center",
    "away_from_corner",
    "away_from_side",
)

# In the tables below, the points are given by integers, and `extent` is from 0 to the
# sum of the coordinates, so that the grid spacing is also an integer.

# midpoints of edges and orientations of the triangles that they are assigned to for
# each of `edge_rules` ("U": upward, "D": downward)
edges = (
    # gridsize, point, orientations
    (4, (6, 1, 1), "UDDDUD"),
    (4, (4, 3, 1), "UDDDUD"),
    (4, (2, 5, 1), "DUUDUD"),
    (4, (2, 3, 3), "DUDUUD"),  # upward center
    (5, (4, 3, 3), "UDDDUD"),  # downward center
    (5, (4, 5, 1), "UDDDUD"),
    (5, (2, 5, 3), "DUUUUD"),
    (5, (2, 7, 1), "DUUDUD"),
    (5, (0, 5, 5), "UUUUUU"),  # side
    (5, (0, 9, 1), "UUUUUU"),
    (1, (0, 1, 1), "UUUUUU"),
    (6, (4, 5, 3), "DUDDUD"),  # on the line through the center
)

# vertices and the triangles that they are assigned to for each of `vertex_rules`
vertices = (
    # gridsize, point, expected
    (4, (4, 0, 0), ((3, 0, 0), (3, 0, 0), (3, 0, 0), (3, 0, 0))),  # corner
    (4, (3, 1, 0), ((2, 1, 0), (3, 0, 0), (2, 1, 0), (2, 0, 0))),  # side
    (4, (2, 2, 0), ((1, 1, 0), (1, 1, 0), (1, 1, 0), (1, 1, 0))),  # middle of a side
    (4, (2, 1, 1), ((1, 1, 1), (2, 0, 0), (1, 1, 1), (1, 1, 1))),
    (5, (4, 1, 0), ((3, 1, 0), (4, 0, 0), (3, 1, 0), (3, 0, 0))),
    (5, (3, 2, 0), ((2, 1, 0), (3, 1, 0), (2, 2, 0), (2, 1, 0))),
    (5, (3, 1, 1), ((2, 1, 1), (3, 0, 0), (2, 1, 1), (2, 1, 1))),
    (5, (2, 2, 1), ((1, 1, 1), (2, 2, 0), (1, 1, 1), (1, 1, 1))),
    (6, (3, 2, 1), ((2, 2, 1), (3, 1, 0), (2, 2, 1), (2, 1, 1))),  # on the line
    (6, (4, 2, 0), ((3, 2, 0), (4, 1, 0), (3, 2, 0), (3, 1, 0))),  # through the center
)

# triangles that the center is assigned to
centers = (
    # gridsize, center_direction, expected
    (3, "tcorner", (1, 0, 0)),
    (3, "lcorner", (0, 1, 0)),
    (3, "rcorner", (0, 0, 1)),
    (3, "tside", (0, 1, 1)),
    (3, "lside", (1, 0, 1)),
    (3, "rside", (1, 1, 0)),
    (6, "tcorner", (2, 1, 1)),
    (6, "lcorner", (1, 2, 1)),
    (6, "rcorner", (1, 1, 2)),
    (6, "tside", (1, 2, 2)),
    (6, "lside", (2, 1, 2)),
    (6, "rside", (2, 2, 1)),
    # The center is not on a vertex but inside a triangle.
    (4, "tcorner", (1, 1, 1)),
    (4, "tside", (1, 1, 1)),
    (5, "tcorner", (1, 1, 1)),
    (5, "tside", (1, 1, 1)),
)


# The rules are symmetric with respect to all the permutations of the three axes.
@pytest.mark.parametrize("axes", list(permutations(range(3))))
@pytest.mark.parametrize("edge_rule", edge_rules)
@pytest.mark.parametrize("gridsize, point, orientations", edges)
def test_edge_rule(
    gridsize: int,
    point: tuple[int, int, int],
    orientations: str,
    edge_rule: str,
    axes: tuple[int, int, int],
) -> None:
    """Test if points on edges are assigned to the correct triangles."""
    point = np.array(point)[list(axes)]
    expected = point // 2  # upward triangle
    if orientations[edge_rules.index(edge_rule)] == "D":
        expected[point % 2 == 0] -= 1  # downward triangle across the edge
    _, _, _, *indices = calc_ternary_indices(
        *point[:, None], gridsize, (0, sum(point)) * 3, edge_rule=edge_rule)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize("axes", list(permutations(range(3))))
@pytest.mark.parametrize("vertex_rule", vertex_rules)
@pytest.mark.parametrize("gridsize, point, expected", vertices)
def test_vertex_rule(
    gridsize: int,
    point: tuple[int, int, int],
    expected: tuple[tuple[int, int, int], ...],
    vertex_rule: str,
    axes: tuple[int, int, int],
) -> None:
    """Test if points on vertices are assigned to the correct triangles."""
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
    """Test if the point on the center is assigned to the correct triangle."""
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
    path = Path(__file__).parent / "tribin_indices.txt"
    return np.loadtxt(path, dtype=int, unpack=True)


def test_ternary_to_serial() -> None:
    """Test if ternary indices of triangles are converted to serial ones."""
    gridsize, it, il, ir, i = load_indices()
    actual = ternary_to_serial(gridsize, it, il, ir)
    np.testing.assert_array_equal(actual, i)


def test_serial_to_ternary() -> None:
    """Test if serial indices of triangles are converted to ternary ones."""
    gridsize, it, il, ir, i = load_indices()
    actual = serial_to_ternary(gridsize, i)
    np.testing.assert_array_equal(actual, (it, il, ir))
