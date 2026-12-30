from itertools import permutations
from pathlib import Path

import numpy as np
import pytest

from mpltern.tribin_helpers import (
    calc_ternary_indices,
    serial_to_ternary,
    ternary_to_serial,
)

# vertices and the triangles that they are assigned to
# The sum of the indices of each vertex is equal to gridsize.
# Those by permutations of the three axes are also tested.
vertices = (
    # vertex, "toward_center", "away_from_center", "away_from_corner", "away_from_side"
    ((4, 0, 0), (3, 0, 0), (3, 0, 0), (3, 0, 0), (3, 0, 0)),  # corner
    ((3, 1, 0), (2, 1, 0), (3, 0, 0), (2, 1, 0), (2, 0, 0)),  # side
    ((2, 2, 0), (1, 1, 0), (1, 1, 0), (1, 1, 0), (1, 1, 0)),  # middle of a side
    ((2, 1, 1), (1, 1, 1), (2, 0, 0), (1, 1, 1), (1, 1, 1)),
    ((4, 1, 0), (3, 1, 0), (4, 0, 0), (3, 1, 0), (3, 0, 0)),
    ((3, 2, 0), (2, 1, 0), (3, 1, 0), (2, 2, 0), (2, 1, 0)),
    ((3, 1, 1), (2, 1, 1), (3, 0, 0), (2, 1, 1), (2, 1, 1)),
    ((2, 2, 1), (1, 1, 1), (2, 2, 0), (1, 1, 1), (1, 1, 1)),
    ((3, 2, 1), (2, 2, 1), (3, 1, 0), (2, 2, 1), (2, 1, 1)),  # on the line
    ((4, 2, 0), (3, 2, 0), (4, 1, 0), (3, 2, 0), (3, 1, 0)),  # through the center
)

edge_rules = (
    "away_from_center",
    "toward_center",
    "away_from_corner",
    "away_from_side",
    "upward",
    "downward",
)

# gridsize, midpoint of an edge, and orientation of the triangle that the point is
# assigned to for each of `edge_rules` ("U": upward, "D": downward)
# Those by permutations of the three axes are also tested.
edges = (
    (4, (3.0, 0.5, 0.5), "UDDDUD"),
    (4, (2.0, 1.5, 0.5), "UDDDUD"),
    (4, (1.0, 2.5, 0.5), "DUUDUD"),
    (4, (1.0, 1.5, 1.5), "DUDUUD"),  # upward center
    (5, (2.0, 1.5, 1.5), "UDDDUD"),  # downward center
    (5, (2.0, 2.5, 0.5), "UDDDUD"),
    (5, (1.0, 2.5, 1.5), "DUUUUD"),
    (5, (1.0, 3.5, 0.5), "DUUDUD"),
    (5, (0.0, 2.5, 2.5), "UUUUUU"),  # side
    (5, (0.0, 4.5, 0.5), "UUUUUU"),
    (1, (0.0, 0.5, 0.5), "UUUUUU"),
    (6, (2.0, 2.5, 1.5), "DUDDUD"),  # on the line through the center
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


@pytest.mark.parametrize("axes", list(permutations(range(3))))
@pytest.mark.parametrize("edge_rule", edge_rules)
@pytest.mark.parametrize("gridsize, point, orientations", edges)
def test_edge_rule(gridsize, point, orientations, edge_rule, axes):
    """Test if points on edges are assigned to the correct triangles."""
    point = np.array(point)[list(axes)]
    expected = np.floor(point)  # upward triangle
    if orientations[edge_rules.index(edge_rule)] == "D":
        expected[point == expected] -= 1  # downward triangle across the edge
    _, _, _, *indices = calc_ternary_indices(
        *point[:, None], gridsize, (0, gridsize) * 3, edge_rule=edge_rule)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize("axes", list(permutations(range(3))))
@pytest.mark.parametrize("i, vertex_rule", [
    (1, "toward_center"),
    (2, "away_from_center"),
    (3, "away_from_corner"),
    (4, "away_from_side"),
])
@pytest.mark.parametrize("vertex", vertices)
def test_vertex_rule(vertex, i, vertex_rule, axes):
    """Test if points on vertices are assigned to the correct triangles."""
    gridsize = sum(vertex[0])
    point = np.array(vertex[0], dtype=float)[list(axes), None]
    expected = np.array(vertex[i])[list(axes)]
    _, _, _, *indices = calc_ternary_indices(
        *point, gridsize, (0, gridsize) * 3, vertex_rule=vertex_rule)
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
