from itertools import permutations
from pathlib import Path

import numpy as np
import pytest

from mpltern.tribin_helpers import (
    calc_ternary_indices,
    serial_to_ternary,
    ternary_to_serial,
)

# vertices with gridsize=4 and the triangles that they are assigned to
vertices = (
    # vertex, "away_from_corner", "away_from_side"
    ((4, 0, 0), (3, 0, 0), (3, 0, 0)),
    ((3, 1, 0), (2, 1, 0), (2, 0, 0)),
    ((3, 0, 1), (2, 0, 1), (2, 0, 0)),
    ((2, 2, 0), (1, 1, 0), (1, 1, 0)),
    ((2, 1, 1), (1, 1, 1), (1, 1, 1)),
    ((2, 0, 2), (1, 0, 1), (1, 0, 1)),
    ((1, 3, 0), (1, 2, 0), (0, 2, 0)),
    ((1, 2, 1), (1, 1, 1), (1, 1, 1)),
    ((1, 1, 2), (1, 1, 1), (1, 1, 1)),
    ((1, 0, 3), (1, 0, 2), (0, 0, 2)),
    ((0, 4, 0), (0, 3, 0), (0, 3, 0)),
    ((0, 3, 1), (0, 2, 1), (0, 2, 0)),
    ((0, 2, 2), (0, 1, 1), (0, 1, 1)),
    ((0, 1, 3), (0, 1, 2), (0, 0, 2)),
    ((0, 0, 4), (0, 0, 3), (0, 0, 3)),
)

# edge midpoints and the triangles that they are assigned to
# Those by permutations of the three axes are also tested.
edges = (
    # gridsize, midpoint, "away_from_corner", "away_from_side", "upward", "downward"
    (4, (3.0, 0.5, 0.5), (2, 0, 0), (2, 0, 0), (3, 0, 0), (2, 0, 0)),
    (4, (2.0, 1.5, 0.5), (1, 1, 0), (1, 1, 0), (2, 1, 0), (1, 1, 0)),
    (4, (1.0, 2.5, 0.5), (1, 2, 0), (0, 2, 0), (1, 2, 0), (0, 2, 0)),
    (4, (1.0, 1.5, 1.5), (0, 1, 1), (1, 1, 1), (1, 1, 1), (0, 1, 1)),  # upward center
    (5, (2.0, 1.5, 1.5), (1, 1, 1), (1, 1, 1), (2, 1, 1), (1, 1, 1)),  # downward center
    (5, (2.0, 2.5, 0.5), (1, 2, 0), (1, 2, 0), (2, 2, 0), (1, 2, 0)),
    (5, (1.0, 2.5, 1.5), (1, 2, 1), (1, 2, 1), (1, 2, 1), (0, 2, 1)),
    (5, (1.0, 3.5, 0.5), (1, 3, 0), (0, 3, 0), (1, 3, 0), (0, 3, 0)),
    (5, (0.0, 2.5, 2.5), (0, 2, 2), (0, 2, 2), (0, 2, 2), (0, 2, 2)),  # side
    (5, (0.0, 4.5, 0.5), (0, 4, 0), (0, 4, 0), (0, 4, 0), (0, 4, 0)),
    (1, (0.0, 0.5, 0.5), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)),
)

# triangles that the center (1, 1, 1) with gridsize=3 is assigned to
centers = (
    ("away_from_corner", "t", (1, 0, 0)),
    ("away_from_corner", "l", (0, 1, 0)),
    ("away_from_corner", "r", (0, 0, 1)),
    ("away_from_side", "t", (0, 1, 1)),
    ("away_from_side", "l", (1, 0, 1)),
    ("away_from_side", "r", (1, 1, 0)),
)


@pytest.mark.parametrize("axes", list(permutations(range(3))))
@pytest.mark.parametrize("i, edge_rule", [
    (2, "away_from_corner"),
    (3, "away_from_side"),
    (4, "upward"),
    (5, "downward"),
])
@pytest.mark.parametrize("edge", edges)
def test_edge_rule(edge, i, edge_rule, axes):
    """Test if points on edges are assigned to the correct triangles."""
    gridsize = edge[0]
    point = np.array(edge[1])[list(axes), None]
    expected = np.array(edge[i])[list(axes)]
    _, _, _, *indices = calc_ternary_indices(
        *point, gridsize, (0, gridsize) * 3, edge_rule=edge_rule)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize("i, vertex_rule", [
    (1, "away_from_corner"), (2, "away_from_side")])
def test_vertex_rule(i, vertex_rule):
    """Test if points on vertices are assigned to the correct triangles."""
    points = np.array([_[0] for _ in vertices], dtype=float).T
    expected = np.array([_[i] for _ in vertices]).T
    _, _, _, *indices = calc_ternary_indices(
        *points, 4, (0, 4, 0, 4, 0, 4), vertex_rule=vertex_rule)
    np.testing.assert_array_equal(indices, expected)


@pytest.mark.parametrize("vertex_rule, axis, expected", centers)
def test_center_along(vertex_rule, axis, expected):
    """Test if the point on the center is assigned to the correct triangle."""
    _, _, _, *indices = calc_ternary_indices(
        *np.ones((3, 1)), 3, (0, 3, 0, 3, 0, 3),
        vertex_rule=vertex_rule, center_along=axis)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize(
    "option", ["edge_rule", "vertex_rule", "center_along"])
def test_unknown_option(option):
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
