import os

import numpy as np
import pytest

from mpltern import hexbin_helpers
from mpltern.datasets import get_integer_triangular_grid


@pytest.mark.parametrize("gridsize", [5, 6])
def test_edge_midpoints(gridsize: int) -> None:
    """Test if points on edge midpoints are distributed evenly to hexagons."""
    # Points with odd coordinates are on edge midpoints; the others on centers.
    points = np.array(get_integer_triangular_grid(2 * gridsize))
    points = points[:, (points % 2 == 1).any(axis=0)]

    extent = (0, 2 * gridsize, 0, 2 * gridsize, 0, 2 * gridsize)
    _, _, _, *indices = hexbin_helpers.calc_ternary_indices(*points, gridsize, extent)
    i = hexbin_helpers.ternary_to_serial(gridsize, *indices)

    n = (gridsize + 1) * (gridsize + 2) // 2
    counts = np.bincount(i, minlength=n)
    assert counts.sum() == points.shape[1]

    # Each edge is shared by two hexagons, and thus each hexagon should get half
    # of its edges inside the triangle, i.e., 3 for the interior hexagons, 2 for
    # those on the sides, and 1 for those on the corners.
    centers = np.array(hexbin_helpers.serial_to_ternary(gridsize, np.arange(n)))
    counts_ref = 3 - (centers == 0).sum(axis=0)
    np.testing.assert_array_equal(counts, counts_ref)


@pytest.mark.parametrize("gridsize, center", [(5, (1, 2, 2)), (6, (2, 2, 2))])
def test_vertices(gridsize: int, center: tuple[int, int, int]) -> None:
    """Test if points on vertices are distributed evenly to hexagons."""
    # Points with coordinates not divisible by 3 are on vertices.
    points = np.array(get_integer_triangular_grid(3 * gridsize))
    points = points[:, (points % 3 != 0).all(axis=0)]

    extent = (0, 3 * gridsize, 0, 3 * gridsize, 0, 3 * gridsize)
    _, _, _, *indices = hexbin_helpers.calc_ternary_indices(*points, gridsize, extent)
    i = hexbin_helpers.ternary_to_serial(gridsize, *indices)

    n = (gridsize + 1) * (gridsize + 2) // 2
    counts = np.bincount(i, minlength=n)

    # Each vertex is shared by three hexagons, and thus the interior hexagons
    # should get 2, and those on the sides 1. Those on the corners get 0, and
    # the one at (or next to) the center gets the remaining one.
    centers = np.array(hexbin_helpers.serial_to_ternary(gridsize, np.arange(n)))
    counts_ref = 2 - (centers == 0).sum(axis=0)
    counts_ref[hexbin_helpers.ternary_to_serial(gridsize, *center)] += 1
    np.testing.assert_array_equal(counts, counts_ref)


def test_calc_serial_index_of_hexagons():
    fname = f"hexbin_indices.txt"
    fname = os.path.join(os.path.dirname(__file__), fname)
    g, it, il, ir, i_ref = np.loadtxt(fname, dtype=int, unpack=True)
    i = hexbin_helpers.ternary_to_serial(g, it, il, ir)
    np.testing.assert_array_equal(i, i_ref)


def test_calc_ternary_index_of_hexagons():
    fname = f"hexbin_indices.txt"
    fname = os.path.join(os.path.dirname(__file__), fname)
    g, it_ref, il_ref, ir_ref, i = np.loadtxt(fname, dtype=int, unpack=True)
    it, il, ir = hexbin_helpers.serial_to_ternary(g, i)
    np.testing.assert_array_equal(it, it_ref)
    np.testing.assert_array_equal(il, il_ref)
    np.testing.assert_array_equal(ir, ir_ref)
