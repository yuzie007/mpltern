"""Tests for datasets"""
import os
from fractions import Fraction
from math import factorial

import numpy as np
import pytest

from mpltern.datasets import (
    get_dirichlet_pdfs,
    get_shanon_entropies,
    get_triangular_grid,
)

triangular_grids = {
    2: (
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
    ),
    3: (
        (1.0, 0.5, 0.5, 0.0, 0.0, 0.0),
        (0.0, 0.5, 0.0, 1.0, 0.5, 0.0),
        (0.0, 0.0, 0.5, 0.0, 0.5, 1.0),
    )
}

alphas = ((1.5, 1.5, 1.5), (5.0, 5.0, 5.0), (1.0, 2.0, 2.0), (2.0, 4.0, 8.0))


@pytest.mark.parametrize("n", [2, 3])
def test_get_triangular_grid(n):
    """Test if the points on the triangular grid are given correctly."""
    np.testing.assert_array_equal(get_triangular_grid(n), triangular_grids[n])


@pytest.mark.parametrize("alpha", alphas)
def test_get_dirichlet_pdfs(alpha):
    """Test if the PDFs of Dirichlet distributions are calculated correctly."""
    fname = f"Dirichlet_PDF_{alpha[0]:.1f}_{alpha[1]:.1f}_{alpha[2]:.1f}.txt"
    fname = os.path.join(os.path.dirname(__file__), fname)

    tn0_ref, tn1_ref, tn2_ref, pdfs_ref = np.loadtxt(fname, unpack=True)
    tn0, tn1, tn2, pdfs = get_dirichlet_pdfs(n=7, alpha=alpha)

    np.testing.assert_allclose(tn0, tn0_ref)
    np.testing.assert_allclose(tn1, tn1_ref)
    np.testing.assert_allclose(tn2, tn2_ref)
    np.testing.assert_allclose(pdfs, pdfs_ref)


@pytest.mark.parametrize(
    "func", [get_triangular_grid, get_shanon_entropies, get_dirichlet_pdfs]
)
def test_prec(func):
    """Test if `FutureWarning` is raised when `prec` is specified."""
    with pytest.warns(FutureWarning, match="prec"):
        func(n=2, prec=1e-6)


@pytest.mark.parametrize("alpha", [(60, 60, 60), (100, 100, 100), (500, 500, 500),
                                  (100, 200, 300), (1, 100, 200)])
@pytest.mark.parametrize("n", [4, 7, 10])
def test_get_dirichlet_pdfs_large_alpha(alpha, n):
    """Large positive concentrations should not overflow during normalization."""
    t, l, r, pdfs = get_dirichlet_pdfs(n=n, alpha=alpha)
    counts = np.rint(np.stack((t, l, r), axis=1) * (n - 1)).astype(int)
    a, b, c = alpha
    normalizer = Fraction(factorial(a + b + c - 1),
                          factorial(a - 1) * factorial(b - 1) * factorial(c - 1))
    expected = [
        float(normalizer * Fraction(int(i), n - 1)**(a - 1)
              * Fraction(int(j), n - 1)**(b - 1)
              * Fraction(int(k), n - 1)**(c - 1))
        for i, j, k in counts
    ]
    np.testing.assert_allclose(pdfs, expected, rtol=1e-11, atol=1e-290)
