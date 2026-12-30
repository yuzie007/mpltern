import numpy as np
import pytest

import matplotlib.pyplot as plt
from matplotlib.testing.decorators import image_comparison, check_figures_equal
from matplotlib.colors import LogNorm

from mpltern.testing import tol


@image_comparison(
    baseline_images=["base"],
    extensions=["pdf"],
    tol=tol,
    style="mpl20",
)
def test_base():
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=100000).T
    ax = plt.subplot(projection="ternary")
    # If "face" (default), small hexagons look overlapping with each other.
    ax.tribin(t, l, r, edgecolors="none")


@check_figures_equal(extensions=('pdf',))
def test_ternary_normalization(fig_test, fig_ref):
    """Test if ternary values are automatically normalized correctly."""
    np.random.seed(19680801)
    size = 1000
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=size).T

    ax = fig_ref.add_subplot(projection="ternary")
    ax.tribin(t, l, r, gridsize=10, edgecolors="none")

    scale = np.arange(1, size + 1)
    t *= scale
    l *= scale
    r *= scale

    ax = fig_test.add_subplot(projection="ternary")
    ax.tribin(t, l, r, gridsize=10, edgecolors="none")


@check_figures_equal(extensions=('pdf',))
def test_weights(fig_test, fig_ref):
    """Test if the `C` option works correctly."""
    np.random.seed(19680801)
    size = 1000
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=size).T

    ax = fig_test.add_subplot(projection="ternary")
    ax.tribin(t, l, r, C=[1] * size, gridsize=10, mincnt=0, reduce_C_function=sum)

    ax = fig_ref.add_subplot(projection="ternary")
    ax.tribin(t, l, r, gridsize=10)


@image_comparison(
    baseline_images=["ternary_lim"],
    extensions=["pdf"],
    tol=tol,
    style="mpl20",
)
def test_ternary_lim():
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=100000).T
    ax = plt.subplot(projection="ternary")
    # If "face" (default), small hexagons look overlapping with each other.
    ax.tribin(t, l, r, edgecolors="none")
    ax.set_ternary_lim(
        0.1, 0.5,  # tmin, tmax
        0.2, 0.6,  # lmin, lmax
        0.3, 0.7,  # rmin, rmax
    )


@image_comparison(
    baseline_images=["extent"],
    extensions=["pdf"],
    tol=tol,
    style="mpl20",
)
def test_extent():
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=100000).T
    ax = plt.subplot(projection="ternary")
    extent = (0.1, 0.5, 0.2, 0.6, 0.3, 0.7)
    # If "face" (default), small hexagons look overlapping with each other.
    ax.tribin(t, l, r, gridsize=40, extent=extent, edgecolors="none")


@image_comparison(
    baseline_images=["given_triangles"],
    extensions=["pdf"],
    tol=tol,
    style="mpl20",
)
def test_given_triangles():
    corners = ((0.5, 0.0), (1.0, 0.5), (0.0, 1.0))
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=100000).T
    ax = plt.subplot(projection="ternary", corners=corners, rotation=0)
    # If "face" (default), small hexagons look overlapping with each other.
    ax.tribin(t, l, r, edgecolors="none")


@check_figures_equal(extensions=('pdf',))
def test_bins_and_norm(fig_test, fig_ref):
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=100000).T

    ax = fig_test.add_subplot(projection="ternary")
    ax.tribin(t, l, r, bins="log")

    ax = fig_ref.add_subplot(projection="ternary")
    ax.tribin(t, l, r, norm=LogNorm())


def test_ndarray_cast():
    """Test if non-float ndarray can be passed without errors.

    https://github.com/yuzie007/mpltern/issues/15
    https://numpy.org/doc/stable/reference/arrays.dtypes.html
    """
    tn0 = np.array((1,), dtype='>u2')
    tn1 = np.array((0,), dtype='>u2')
    tn2 = np.array((0,), dtype='>u2')

    fig = plt.figure()
    ax = fig.add_subplot(projection="ternary")
    ax.tribin(tn0, tn1, tn2, gridsize=10, edgecolors="none")


@pytest.mark.parametrize("kwargs", [
    {"mincnt": 1},
    {"C": np.ones(200)},
    {"C": np.ones(200), "reduce_C_function": np.sum},
    {"C": np.ones(200), "reduce_C_function": np.max},
])
@pytest.mark.filterwarnings("error:Mean of empty slice")
def test_empty_bins(kwargs):
    """Test if removing empty bins does not affect the other polygons."""
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=200).T

    ax = plt.figure().add_subplot(projection="ternary")
    pc_ref = ax.tribin(t, l, r, gridsize=10)
    pc = ax.tribin(t, l, r, gridsize=10, **kwargs)

    is_filled = pc_ref.get_array() > 0
    # The top bin is very unlikely to have points and is empty for this seed.
    assert not is_filled[0]
    assert 0 < len(pc.get_array()) < len(pc_ref.get_array())
    vertices_ref = np.array([_.vertices for _ in pc_ref.get_paths()])
    vertices = np.array([_.vertices for _ in pc.get_paths()])
    np.testing.assert_allclose(vertices, vertices_ref[is_filled])


def test_all_bins_removed():
    """Test if no error is raised when no bins satisfy `mincnt`."""
    fig = plt.figure()
    ax = fig.add_subplot(projection="ternary")
    pc = ax.tribin([0.2], [0.3], [0.5], gridsize=10, mincnt=2)
    fig.canvas.draw()
    assert len(pc.get_array()) == 0


def test_data():
    """Test if the `data` option works correctly."""
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 4.0, 8.0), size=200).T
    c = np.arange(200.0)
    data = {"top": t, "left": l, "right": r, "weight": c}

    ax = plt.figure().add_subplot(projection="ternary")
    pc_ref = ax.tribin(t, l, r, c, gridsize=10)
    pc = ax.tribin("top", "left", "right", "weight", gridsize=10, data=data)
    np.testing.assert_array_equal(pc.get_array(), pc_ref.get_array())


@pytest.mark.parametrize("ternary_sum", [1.0, 100.0, -1.0])
@pytest.mark.parametrize("vmin, vmax", [(0.0, 0.5), (0.1, 0.7)])
def test_bins_irrespective_of_ternary_lim(vmin, vmax, ternary_sum):
    """Test if the default bins do not depend on the limits of the axes."""
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 2.0, 2.0), size=200).T

    ax = plt.figure().add_subplot(projection="ternary", ternary_sum=ternary_sum)
    pc_ref = ax.tribin(t, l, r, gridsize=6)
    ax.set_ternary_lim(*np.array([vmin, vmax] * 3) * ternary_sum)
    pc = ax.tribin(t, l, r, gridsize=6)

    assert pc_ref.get_array().sum() == 200
    np.testing.assert_array_equal(pc.get_array(), pc_ref.get_array())


@pytest.mark.parametrize("ternary_sum", [1.0, 100.0, -1.0])
@pytest.mark.parametrize("vmin, vmax", [(0.0, 0.5), (0.1, 0.7)])
def test_hexagonal_extent(vmin, vmax, ternary_sum):
    """Test if the bins are made in the triangle given by the lower limits."""
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 2.0, 2.0), size=200).T
    hexagon = np.array([vmin, vmax] * 3) * ternary_sum
    triangle = np.array([vmin, 1.0 - 2.0 * vmin] * 3) * ternary_sum

    ax = plt.figure().add_subplot(projection="ternary", ternary_sum=ternary_sum)
    pc_ref = ax.tribin(t, l, r, gridsize=6, extent=triangle)
    pc = ax.tribin(t, l, r, gridsize=6, extent=hexagon)

    is_inside = np.min([t, l, r], axis=0) >= vmin
    assert pc_ref.get_array().sum() >= np.count_nonzero(is_inside)
    np.testing.assert_array_equal(pc.get_array(), pc_ref.get_array())


@pytest.mark.parametrize("ternary_sum", [1.0, -1.0])
def test_swapped_extent(ternary_sum):
    """Test if the order of the two limits for each axis does not matter."""
    np.random.seed(19680801)
    t, l, r = np.random.dirichlet(alpha=(2.0, 2.0, 2.0), size=200).T
    vmin, vmax = 0.1 * ternary_sum, 0.7 * ternary_sum

    ax = plt.figure().add_subplot(projection="ternary", ternary_sum=ternary_sum)
    extent = [vmin, vmax, vmin, vmax, vmin, vmax]
    pc_ref = ax.tribin(t, l, r, gridsize=10, extent=extent)
    extent = [vmin, vmax, vmax, vmin, vmin, vmax]
    pc = ax.tribin(t, l, r, gridsize=10, extent=extent)

    np.testing.assert_array_equal(pc.get_array(), pc_ref.get_array())


def test_short_c():
    """Test if `C` shorter than the points raises an error as in Matplotlib."""
    t, l, r = np.random.dirichlet(alpha=(2.0, 2.0, 2.0), size=200).T
    ax = plt.figure().add_subplot(projection="ternary")
    with pytest.raises(IndexError):
        ax.tribin(t, l, r, C=np.ones(100), gridsize=10)
