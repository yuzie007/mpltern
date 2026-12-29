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
    # vertex, "largest", "above-smallest"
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

# triangles that the center (1, 1, 1) with gridsize=3 is assigned to
centers = (
    ("largest", "t", (1, 0, 0)),
    ("largest", "l", (0, 1, 0)),
    ("largest", "r", (0, 0, 1)),
    ("above-smallest", "t", (0, 1, 1)),
    ("above-smallest", "l", (1, 0, 1)),
    ("above-smallest", "r", (1, 1, 0)),
)


@pytest.mark.parametrize("i, step_back", [(1, "largest"), (2, "above-smallest")])
def test_vertex_step_back(i, step_back):
    """Test if points on vertices are assigned to the correct triangles."""
    points = np.array([_[0] for _ in vertices], dtype=float).T
    expected = np.array([_[i] for _ in vertices]).T
    _, _, _, *indices = calc_ternary_indices(
        *points, 4, (0, 4, 0, 4, 0, 4), vertex_step_back=step_back)
    np.testing.assert_array_equal(indices, expected)


@pytest.mark.parametrize("step_back, tiebreaker, expected", centers)
def test_center_tiebreaker(step_back, tiebreaker, expected):
    """Test if the point on the center is assigned to the correct triangle."""
    _, _, _, *indices = calc_ternary_indices(
        *np.ones((3, 1)), 3, (0, 3, 0, 3, 0, 3),
        vertex_step_back=step_back, center_tiebreaker=tiebreaker)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize("option", ["vertex_step_back", "center_tiebreaker"])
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
