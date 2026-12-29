"""
=========================
HexBin on hexagon borders
=========================

.. note::

    Available with ``mpltern>=1.1.0``

In ``ax.hexbin``, points exactly on the borders of the hexagons are equally close
to two hexagons (on edges) or to three hexagons (on vertices).
Each point is still counted only once, and the options ``edge_tiebreaker``,
``vertex_tiebreaker``, and ``center_tiebreaker`` control in which of these
hexagons.

These options matter mostly for data on a regular grid.
For continuously distributed data, points are rarely exactly on the borders.
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator

import mpltern
from mpltern.datasets import get_integer_triangular_grid
from mpltern.hexbin_helpers import calc_ternary_indices


# This uses an internal function of mpltern only for illustration.
def draw_arrows(ax, t, l, r, gridsize, **kwargs):
    """Draw arrows from points to the centers of the selected hexagons."""
    total = ax.ternary_sum
    extent = (0, total, 0, total, 0, total)
    indices = calc_ternary_indices(t, l, r, gridsize, extent, **kwargs)[3:]
    dt, dl, dr = (i * total / gridsize - x for i, x in zip(indices, (t, l, r)))
    ax.quiver(
        t, l, r, dt, dl, dr, color="C3",
        angles="xy", scale_units="xy", scale=1, width=0.008,
        clip_on=False, zorder=3,
    )


# %%
# ``edge_tiebreaker``
# -------------------
#
# With ``ternary_sum`` equal to ``2 * gridsize``, the hexagon centers have even
# coordinates, and the midpoints of the hexagon edges have two odd coordinates.
# Below, one point is put on each midpoint.
# The arrows indicate the hexagons in which the points are counted.
#
# - ``"cyclic"`` (default) selects the hexagon toward *t* on the edges between *t*
#   and *l*, toward *l* on those between *l* and *r*, and toward *r* on those
#   between *r* and *t*.
# - ``"anticyclic"`` selects the opposite ones.
#
# Both treat the three axes equivalently.

gridsize = 6
points = np.array(get_integer_triangular_grid(2 * gridsize))
t, l, r = points[:, (points % 2 == 1).any(axis=0)]

fig = plt.figure(figsize=(10.8, 4.8))
fig.subplots_adjust(left=0.075, right=0.85, wspace=0.3)

for i, edge_tiebreaker in enumerate(["cyclic", "anticyclic"]):
    ax = fig.add_subplot(1, 2, i + 1, projection="ternary", ternary_sum=2 * gridsize)
    pc = ax.hexbin(
        t, l, r, gridsize=gridsize,
        edge_tiebreaker=edge_tiebreaker,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, s=10, color="C3", clip_on=False, zorder=3)
    draw_arrows(ax, t, l, r, gridsize, edge_tiebreaker=edge_tiebreaker)
    ax.set_title(f'edge_tiebreaker="{edge_tiebreaker}"', pad=42)
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(2))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = fig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``vertex_tiebreaker``
# ---------------------
#
# With ``ternary_sum`` equal to ``3 * gridsize``, the hexagon vertices have integer
# coordinates not divisible by 3.
# Below, one point is put on each vertex.
#
# - ``"cyclic"`` (default) selects the hexagons along the nearest side of the
#   triangle, toward *l* for the side of *t* = 0, toward *r* for that of *l* = 0,
#   and toward *t* for that of *r* = 0.
#   The direction alternates from one line of vertices to the next.
# - ``"anticyclic"`` selects those in the opposite directions.
#
# Both treat the three axes equivalently.

gridsize = 6
points = np.array(get_integer_triangular_grid(3 * gridsize))
t, l, r = points[:, (points % 3 != 0).all(axis=0)]

fig = plt.figure(figsize=(10.8, 4.8))
fig.subplots_adjust(left=0.075, right=0.85, wspace=0.3)

for i, vertex_tiebreaker in enumerate(["cyclic", "anticyclic"]):
    ax = fig.add_subplot(1, 2, i + 1, projection="ternary", ternary_sum=3 * gridsize)
    pc = ax.hexbin(
        t, l, r, gridsize=gridsize,
        vertex_tiebreaker=vertex_tiebreaker,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, s=10, color="C3", clip_on=False, zorder=3)
    draw_arrows(ax, t, l, r, gridsize, vertex_tiebreaker=vertex_tiebreaker)
    ax.set_title(f'vertex_tiebreaker="{vertex_tiebreaker}"', pad=42)
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(3))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = fig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``center_tiebreaker``
# ---------------------
#
# If ``gridsize`` is not a multiple of 3, the center is also on a vertex.
# There, no hexagon can be selected symmetrically,
# and ``center_tiebreaker`` specifies the axis to break the tie.
# The hexagon on the line through the center and the corner for this axis is
# selected.
# Below, only one point is put on the center.

t = l = r = np.array([1])

fig = plt.figure(figsize=(10.8, 8.8))
fig.subplots_adjust(left=0.075, right=0.925, hspace=0.75, wspace=0.25)

for i, gridsize in enumerate([4, 5]):
    for j, center_tiebreaker in enumerate(["t", "l", "r"]):
        k = 3 * i + j + 1
        ax = fig.add_subplot(2, 3, k, projection="ternary", ternary_sum=3)
        ax.hexbin(
            t, l, r, gridsize=gridsize,
            center_tiebreaker=center_tiebreaker,
            cmap="Blues", vmin=0, vmax=3, edgecolors="k",
        )
        ax.scatter(t, l, r, s=10, color="C3", zorder=3)
        draw_arrows(ax, t, l, r, gridsize, center_tiebreaker=center_tiebreaker)
        ax.set_title(f'gridsize={gridsize}, "{center_tiebreaker}"', pad=42)
        for axis in [ax.taxis, ax.laxis, ax.raxis]:
            axis.set_major_locator(MultipleLocator(1))

plt.show()
