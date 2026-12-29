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
    """Draw arrows from points toward the centers of the selected hexagons."""
    total = ax.ternary_sum
    extent = (0, total, 0, total, 0, total)
    indices = calc_ternary_indices(t, l, r, gridsize, extent, **kwargs)[3:]
    scale = 0.6  # shortened not to overlap with the counts
    dt, dl, dr = (scale * (i * total / gridsize - x) for i, x in zip(indices, (t, l, r)))
    ax.quiver(
        t, l, r, dt, dl, dr, color="C3",
        angles="xy", scale_units="xy", scale=1, width=0.008,
        clip_on=False, zorder=3,
    )


def add_counts(ax, pc):
    """Show the counts at the centers of the visible parts of the hexagons."""
    vertices = pc.get_paths()[0].vertices[:-1] + pc.get_offsets()[:, None, :]
    trans = ax.transProjection.inverted()
    vertices = trans.transform(vertices.reshape(-1, 2)).reshape(-1, 6, 3)
    is_visible = vertices.min(axis=2, keepdims=True) > 0
    centers = vertices.mean(axis=1)
    centers = 0.5 * (centers + vertices.mean(axis=1, where=is_visible))
    for center, count in zip(centers, pc.get_array()):
        ax.text(
            *center, f"{count:.0f}", color="k" if count < 2 else "w",
            ha="center", va="center_baseline", zorder=4,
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
# - ``"cyclic"`` (default) assigns the points from *t* to *l*, from *l* to *r*, and
#   from *r* to *t* on the edges between them.
# - ``"anticyclic"`` assigns them in the opposite directions.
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
    add_counts(ax, pc)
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
# - ``"cyclic"`` (default) assigns the points along the nearest side of the
#   triangle, from *t* to *l* for the side of *r* = 0, from *l* to *r* for that of
#   *t* = 0, and from *r* to *t* for that of *l* = 0.
#   The direction alternates from one line of vertices to the next.
# - ``"anticyclic"`` assigns them in the opposite directions.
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
    add_counts(ax, pc)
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
        pc = ax.hexbin(
            t, l, r, gridsize=gridsize,
            center_tiebreaker=center_tiebreaker,
            cmap="Blues", vmin=0, vmax=3, edgecolors="k",
        )
        ax.scatter(t, l, r, s=10, color="C3", zorder=3)
        draw_arrows(ax, t, l, r, gridsize, center_tiebreaker=center_tiebreaker)
        add_counts(ax, pc)
        ax.set_title(f'gridsize={gridsize}, "{center_tiebreaker}"', pad=42)
        for axis in [ax.taxis, ax.laxis, ax.raxis]:
            axis.set_major_locator(MultipleLocator(1))

plt.show()
