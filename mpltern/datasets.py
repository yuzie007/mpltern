import warnings
from math import lgamma

import numpy as np


def _warn_prec(prec):
    """Warn if the unused parameter ``prec`` is specified."""
    if prec is not None:
        msg = "`prec` is no longer used and will be removed in the future."
        warnings.warn(msg, FutureWarning, stacklevel=3)


def get_spiral(constant=1.0):
    """Archimedean spiral in ternary coordinates

    https://en.wikipedia.org/wiki/Archimedean_spiral
    """
    theta = np.linspace(0, np.pi * 10, 201)
    amp = 0.01
    tn0 = 1.0 / 3.0 + amp * theta * np.sin(theta + np.pi / 3.0 * 0.0)
    tn1 = 1.0 / 3.0 + amp * theta * np.sin(theta + np.pi / 3.0 * 2.0)
    tn2 = 1.0 / 3.0 + amp * theta * np.sin(theta + np.pi / 3.0 * 4.0)
    return tn0 * constant, tn1 * constant, tn2 * constant


def get_scatter_points(n=201, seed=19680801):
    """Random points in ternary coordinates

    Parameters
    ----------
    n : int, optional
        Number of points, by default 201
    seed : int, optional
        Seed of the random numbers, by default 19680801

    Returns
    -------
    (t, l, r) : tuple[np.ndarray]
        Ternary coordinates, which sum to one at each point.
    """
    np.random.seed(seed)
    tn0 = np.random.rand(n)
    tn1 = np.random.rand(n)
    tn2 = np.random.rand(n)
    constant = tn0 + tn1 + tn2
    tn0 /= constant
    tn1 /= constant
    tn2 /= constant
    return tn0, tn1, tn2


def get_integer_triangular_grid(gridsize=10):
    """Triangular grid in integer ternary coordinates.

    Parameters
    ----------
    gridsize : int, optional
        Number of intervals along one ternary axis, by default 10

    Returns
    -------
    (t, l, r) : tuple[np.ndarray]
        Integer ternary coordinates, which sum to ``gridsize`` at each point.
    """
    g = gridsize
    # top axis in descending order to start from the top point
    points = [(t, l, g - t - l) for t in range(g, -1, -1) for l in range(g - t, -1, -1)]
    points = np.array(points, dtype=int)
    return points[:, 0], points[:, 1], points[:, 2]


def get_triangular_grid(n=11, prec=None):
    """Triangular grid

    Parameters
    ----------
    n : int, optional
        Number of grid points along one ternary axis, by default 11
    prec : float, optional
        Unused and will be removed in the future.

    Returns
    -------
    (t, l, r) : tuple[np.ndarray]
        Ternary coordinates.
    """
    _warn_prec(prec)
    gridsize = n - 1
    t, l, r = get_integer_triangular_grid(gridsize)
    return t / gridsize, l / gridsize, r / gridsize


def get_shanon_entropies(n=61, prec=None):
    """Shanon entropy

    https://en.wikipedia.org/wiki/Entropy_(information_theory)

    Parameters
    ----------
    n : int
        Number of points for each coordinate, by default 61
    prec : float, optional
        Unused and will be removed in the future.
    """
    _warn_prec(prec)
    tn0, tn1, tn2 = get_triangular_grid(n)
    # The following works even when y == 0.
    entropies = -1.0 * (np.log(tn0**tn0) + np.log(tn1**tn1) + np.log(tn2**tn2))
    return tn0, tn1, tn2, entropies


def get_dirichlet_pdfs(n=61, alpha=(1.0, 1.0, 1.0), prec=None):
    """Probability density function of the Dirichlet distribution

    https://en.wikipedia.org/wiki/Dirichlet_distribution

    Parameters
    ----------
    n : int
        Number of points for each coordinate, by default 61
    alpha : by default (1.0, 1.0, 1.0)
    prec : float, optional
        Unused and will be removed in the future.
    """
    _warn_prec(prec)
    tn0, tn1, tn2 = get_triangular_grid(n)
    x = np.stack((tn0, tn1, tn2), axis=-1)
    alpha = np.array(alpha)
    log_c = lgamma(np.sum(alpha)) - sum(lgamma(a) for a in alpha)
    log_x = np.full_like(x, -np.inf)
    np.log(x, out=log_x, where=x > 0)
    log_terms = np.zeros_like(x)
    # Avoid 0 * log(0) for unit concentrations (0**0 == 1).
    np.multiply(log_x, alpha - 1.0, out=log_terms, where=alpha != 1.0)
    pdfs = np.exp(log_c + np.sum(log_terms, axis=1))
    return tn0, tn1, tn2, pdfs


# Soil survey manual
soil_texture_classes = {
    "sand": [
        [010.0, 090.0, 000.0],
        [000.0, 100.0, 000.0],
        [000.0, 085.0, 015.0],
    ],
    "loamy sand": [
        [015.0, 085.0, 000.0],
        [010.0, 090.0, 000.0],
        [000.0, 085.0, 015.0],
        [000.0, 070.0, 030.0],
    ],
    "sandy loam": [
        [020.0, 052.0, 028.0],
        [020.0, 080.0, 000.0],
        [015.0, 085.0, 000.0],
        [000.0, 070.0, 030.0],
        [000.0, 050.0, 050.0],
        [007.0, 043.0, 050.0],
        [007.0, 052.0, 041.0],
    ],
    "loam": [
        [027.0, 023.0, 050.0],
        [027.0, 045.0, 028.0],
        [020.0, 052.0, 028.0],
        [007.0, 052.0, 041.0],
        [007.0, 043.0, 050.0],
    ],
    "silt loam": [
        [027.0, 000.0, 073.0],
        [027.0, 023.0, 050.0],
        [000.0, 050.0, 050.0],
        [000.0, 020.0, 080.0],
        [012.0, 008.0, 080.0],
        [012.0, 000.0, 088.0],
    ],
    "silt": [
        [012.0, 000.0, 088.0],
        [012.0, 008.0, 080.0],
        [000.0, 020.0, 080.0],
        [000.0, 000.0, 100.0],
    ],
    "sandy clay loam": [
        [035.0, 045.0, 020.0],
        [035.0, 065.0, 000.0],
        [020.0, 080.0, 000.0],
        [020.0, 052.0, 028.0],
        [027.0, 045.0, 028.0],
    ],
    "clay loam": [
        [040.0, 020.0, 040.0],
        [040.0, 045.0, 015.0],
        [027.0, 045.0, 028.0],
        [027.0, 020.0, 053.0],
    ],
    "silty clay loam": [
        [040.0, 000.0, 060.0],
        [040.0, 020.0, 040.0],
        [027.0, 020.0, 053.0],
        [027.0, 000.0, 073.0],
    ],
    "sandy clay": [
        [055.0, 045.0, 000.0],
        [035.0, 065.0, 000.0],
        [035.0, 045.0, 020.0],
    ],
    "silty clay": [
        [060.0, 000.0, 040.0],
        [040.0, 020.0, 040.0],
        [040.0, 000.0, 060.0],
    ],
    "clay": [
        [100.0, 000.0, 000.0],
        [055.0, 045.0, 000.0],
        [040.0, 045.0, 015.0],
        [040.0, 020.0, 040.0],
        [060.0, 000.0, 040.0],
    ],
}
