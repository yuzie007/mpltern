import os

import numpy as np
import pytest

from mpltern import tribin_helpers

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
    _, _, _, *indices = tribin_helpers.calc_ternary_indices(
        *points, 4, (0, 4, 0, 4, 0, 4), vertex_step_back=step_back)
    np.testing.assert_array_equal(indices, expected)


@pytest.mark.parametrize("step_back, tiebreaker, expected", centers)
def test_center_tiebreaker(step_back, tiebreaker, expected):
    """Test if the point on the center is assigned to the correct triangle."""
    _, _, _, *indices = tribin_helpers.calc_ternary_indices(
        *np.ones((3, 1)), 3, (0, 3, 0, 3, 0, 3),
        vertex_step_back=step_back, center_tiebreaker=tiebreaker)
    np.testing.assert_array_equal(np.ravel(indices), expected)


@pytest.mark.parametrize("option", ["vertex_step_back", "center_tiebreaker"])
def test_unknown_option(option):
    """Test if unknown values of the options raise an error."""
    with pytest.raises(ValueError, match=f"Unknown {option}"):
        tribin_helpers.calc_ternary_indices(
            *np.ones((3, 1)), 3, (0, 3, 0, 3, 0, 3), **{option: "unknown"})


def test_calc_serial_index_of_hexagons():
    fname = f"tribin_indices.txt"
    fname = os.path.join(os.path.dirname(__file__), fname)
    g, it, il, ir, i_ref = np.loadtxt(fname, dtype=int, unpack=True)
    i = tribin_helpers.ternary_to_serial(g, it, il, ir)
    np.testing.assert_array_equal(i, i_ref)


def test_calc_ternary_index_of_hexagons():
    fname = f"tribin_indices.txt"
    fname = os.path.join(os.path.dirname(__file__), fname)
    g, it_ref, il_ref, ir_ref, i = np.loadtxt(fname, dtype=int, unpack=True)
    it, il, ir = tribin_helpers.serial_to_ternary(g, i)
    np.testing.assert_array_equal(it, it_ref)
    np.testing.assert_array_equal(il, il_ref)
    np.testing.assert_array_equal(ir, ir_ref)
