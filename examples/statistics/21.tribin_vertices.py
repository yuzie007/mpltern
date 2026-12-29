"""
==================
TriBin on vertices
==================

.. note::

    Available with ``mpltern>=1.1.0``

In ``ax.tribin``, points exactly on the vertices of the triangular grid are
shared by up to six triangles.
Each point is still counted only once, and the options ``vertex_away_from``
and ``center_along`` control in which of the adjacent triangles.

These options matter mostly for data on a regular grid.
For continuously distributed data, points are rarely exactly on the vertices.
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator

import mpltern
from mpltern.datasets import get_integer_triangular_grid
from mpltern.tribin_helpers import calc_ternary_indices


# This uses an internal function of mpltern only for illustration.
def draw_arrows(ax, t, l, r, gridsize, **kwargs):
    """Draw arrows from vertices toward the centers of the selected triangles."""
    extent = (0, gridsize, 0, gridsize, 0, gridsize)
    indices = calc_ternary_indices(t, l, r, gridsize, extent, **kwargs)[3:]
    shift = (gridsize - sum(indices)) / 3  # from the indices to the center
    scale = 0.6  # shortened not to overlap with the counts
    dt, dl, dr = (scale * (i + shift - x) for i, x in zip(indices, (t, l, r)))
    ax.quiver(
        t, l, r, dt, dl, dr, color="C3",
        angles="xy", scale_units="xy", scale=1, width=0.008,
        clip_on=False, zorder=3,
    )


def add_counts(ax, pc):
    """Show the counts at the centers of the bins."""
    vertices = np.array([path.vertices[:-1] for path in pc.get_paths()])
    centers = vertices.mean(axis=1) + pc.get_offsets()
    centers = ax.transProjection.inverted().transform(centers)
    for center, count in zip(centers, pc.get_array()):
        ax.text(
            *center, f"{count:.0f}", color="k" if count < 2 else "w",
            ha="center", va="center_baseline", zorder=4,
        )


# %%
# ``vertex_away_from``
# --------------------
#
# With ``ternary_sum`` equal to ``gridsize``, the vertices have integer coordinates.
# Below, one point is put on each vertex.
# The arrows indicate the triangles in which the points are counted.
#
# - ``"corner"`` (default) assigns the points away from the nearest corner, which
#   mostly selects upward triangles.
# - ``"side"`` assigns the points away from the nearest side, which mostly selects
#   downward triangles.
#
# Both are symmetric with respect to the three axes.

gridsize = 5
t, l, r = get_integer_triangular_grid(gridsize)

fig = plt.figure(figsize=(10.8, 4.8))
fig.subplots_adjust(left=0.075, right=0.85, wspace=0.3)

for i, vertex_away_from in enumerate(["corner", "side"]):
    ax = fig.add_subplot(1, 2, i + 1, projection="ternary", ternary_sum=gridsize)
    pc = ax.tribin(
        t, l, r, gridsize=gridsize,
        vertex_away_from=vertex_away_from,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, color="C3", clip_on=False, zorder=3)
    draw_arrows(ax, t, l, r, gridsize, vertex_away_from=vertex_away_from)
    add_counts(ax, pc)
    ax.set_title(f'vertex_away_from="{vertex_away_from}"', pad=42)
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(1))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = fig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``center_along``
# ----------------
#
# If ``gridsize`` is a multiple of 3, the center is also on a vertex.
# There, no triangle can be selected symmetrically,
# and ``center_along`` specifies the axis along which the point is assigned, i.e.,
# on the line through the center and the corner for this axis.
# Below, only one point is put on the center.

gridsize = 3
t = l = r = np.array([1])

fig = plt.figure(figsize=(10.8, 8.8))
fig.subplots_adjust(left=0.075, right=0.925, hspace=0.75, wspace=0.25)

for i, vertex_away_from in enumerate(["corner", "side"]):
    for j, center_along in enumerate(["t", "l", "r"]):
        k = 3 * i + j + 1
        ax = fig.add_subplot(2, 3, k, projection="ternary", ternary_sum=gridsize)
        pc = ax.tribin(
            t, l, r, gridsize=gridsize,
            vertex_away_from=vertex_away_from,
            center_along=center_along,
            cmap="Blues", vmin=0, vmax=3, edgecolors="k",
        )
        ax.scatter(t, l, r, color="C3", zorder=3)
        draw_arrows(
            ax, t, l, r, gridsize,
            vertex_away_from=vertex_away_from,
            center_along=center_along,
        )
        add_counts(ax, pc)
        ax.set_title(f'"{vertex_away_from}", "{center_along}"', pad=42)
        for axis in [ax.taxis, ax.laxis, ax.raxis]:
            axis.set_major_locator(MultipleLocator(1))

plt.show()
