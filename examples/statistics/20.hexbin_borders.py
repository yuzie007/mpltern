"""
=========================
HexBin on hexagon borders
=========================

.. note::

    Available with ``mpltern>=1.1.0``

In ``ax.hexbin``, points exactly on the borders of the hexagons are equally close
to two hexagons (on edges) or to three hexagons (on vertices).
Each point is still counted only once, and the options ``edge_rule``,
``vertex_rule``, and ``center_direction`` control in which of these
hexagons.

These options matter mostly for data on a regular grid.
For continuously distributed data, points are rarely exactly on the borders.

See :doc:`/bin_borders` for the background.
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
        angles="xy", scale_units="xy", scale=1,
        # small enough that `quiver` does not shrink the heads of short arrows
        width=0.036 / gridsize, headlength=4, headaxislength=3.5,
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
# ``edge_rule``
# -------------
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

fig = plt.figure(figsize=(10.8, 4.05))
subfigs = fig.subfigures(1, 2)

for subfig, edge_rule in zip(subfigs.flat, ["cyclic", "anticyclic"]):
    subfig.subplots_adjust(left=0.0625, right=0.8375)
    ax = subfig.add_subplot(projection="ternary", ternary_sum=2 * gridsize)
    pc = ax.hexbin(
        t, l, r, gridsize=gridsize,
        edge_rule=edge_rule,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, s=10, color="C3", clip_on=False, zorder=3)
    draw_arrows(ax, t, l, r, gridsize, edge_rule=edge_rule)
    add_counts(ax, pc)
    ax.set_title(f'edge_rule="{edge_rule}"')
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(2))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = subfig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``vertex_rule``
# ---------------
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

fig = plt.figure(figsize=(10.8, 4.05))
subfigs = fig.subfigures(1, 2)

for subfig, vertex_rule in zip(subfigs.flat, ["cyclic", "anticyclic"]):
    subfig.subplots_adjust(left=0.0625, right=0.8375)
    ax = subfig.add_subplot(projection="ternary", ternary_sum=3 * gridsize)
    pc = ax.hexbin(
        t, l, r, gridsize=gridsize,
        vertex_rule=vertex_rule,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, s=10, color="C3", clip_on=False, zorder=3)
    draw_arrows(ax, t, l, r, gridsize, vertex_rule=vertex_rule)
    add_counts(ax, pc)
    ax.set_title(f'vertex_rule="{vertex_rule}"')
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(3))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = subfig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``center_direction``
# --------------------
#
# If ``gridsize`` is not a multiple of 3, the center is also on a vertex.
# There, no hexagon can be selected symmetrically,
# and ``center_direction`` specifies the axis along which the point is assigned, i.e.,
# on the line through the center and the corner for this axis.
#
# With ``ternary_sum`` equal to ``3 * gridsize``, the center has integer coordinates.
# Below, only one point is put on the center.

fig = plt.figure(figsize=(10.8, 7.2))
subfigs = fig.subfigures(2, 3)

directions = ["t", "l", "r"]

for i, gridsize in enumerate([4, 5]):
    t = l = r = np.array([gridsize])
    for j, center_direction in enumerate(directions):
        subfigs[i, j].subplots_adjust(left=0.1125, right=0.8875)
        ax = subfigs[i, j].add_subplot(projection="ternary", ternary_sum=3 * gridsize)
        pc = ax.hexbin(
            t, l, r, gridsize=gridsize,
            center_direction=center_direction,
            cmap="Blues", vmin=0, vmax=3, edgecolors="k",
        )
        ax.scatter(t, l, r, color="C3", zorder=3)
        draw_arrows(ax, t, l, r, gridsize, center_direction=center_direction)
        add_counts(ax, pc)
        ax.set_title(f'gridsize={gridsize}, "{center_direction}"')
        for axis in [ax.taxis, ax.laxis, ax.raxis]:
            axis.set_major_locator(MultipleLocator(3))

plt.show()
