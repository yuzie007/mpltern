"""
==========================
TriBin on triangle borders
==========================

.. note::

    Available with ``mpltern>=1.1.0``

In ``ax.tribin``, points exactly on the borders of the triangles are shared by two
triangles (on edges) or by up to six triangles (on vertices).
Each point is still counted only once, and the options ``edge_rule``,
``vertex_rule``, and ``center_direction`` control in which of the adjacent
triangles.

These options matter mostly for data on a regular grid.
For continuously distributed data, points are rarely exactly on the borders.

See :doc:`/bin_borders` for the background.
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator

import mpltern
from mpltern.datasets import get_integer_triangular_grid
from mpltern.tribin_helpers import calc_ternary_indices


# This uses an internal function of mpltern only for illustration.
def draw_arrows(ax, t, l, r, gridsize, **kwargs):
    """Draw arrows from points toward the centers of the selected triangles."""
    total = ax.ternary_sum
    extent = (0, total, 0, total, 0, total)
    indices = calc_ternary_indices(t, l, r, gridsize, extent, **kwargs)[3:]
    shift = (gridsize - sum(indices)) / 3  # from the indices to the center
    centers = [(i + shift) * total / gridsize for i in indices]
    scale = 0.6  # shortened not to overlap with the counts
    dt, dl, dr = (scale * (c - x) for c, x in zip(centers, (t, l, r)))
    ax.quiver(
        t, l, r, dt, dl, dr, color="C3",
        angles="xy", scale_units="xy", scale=1,
        # small enough that `quiver` does not shrink the heads of short arrows
        width=0.036 / gridsize, headlength=4, headaxislength=3.5,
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
# ``edge_rule``
# -------------
#
# With ``ternary_sum`` equal to ``2 * gridsize``, the vertices have even coordinates,
# and the midpoints of the edges have two odd coordinates.
# Below, one point is put on each midpoint.
# The arrows indicate the triangles in which the points are counted.
#
# - ``"away_from_center"`` (default) assigns the points away from the center of the
#   whole triangle.
# - ``"toward_center"`` assigns the points toward the center of the whole triangle.
# - ``"away_from_corner"`` assigns the points away from the nearest corner, which
#   mostly gives two edges to each upward triangle and one edge to each downward
#   triangle.
# - ``"away_from_side"`` assigns the points away from the nearest side, which mostly
#   gives one edge to each upward triangle and two edges to each downward triangle.
# - ``"upward"`` always assigns the points to the upward triangles.
#   The bins thus include their lower limits but not their upper limits along each
#   axis, like those of ``np.histogram``.
#   This is the behavior before mpltern 1.1.0.
# - ``"downward"`` always assigns the points to the downward triangles, except on the
#   sides of the whole triangle, where there are only upward triangles.
#
# All are symmetric with respect to the three axes.

gridsize = 5
points = np.array(get_integer_triangular_grid(2 * gridsize))
t, l, r = points[:, (points % 2 == 1).any(axis=0)]

fig = plt.figure(figsize=(10.8, 12.15))
subfigs = fig.subfigures(3, 2)

edge_rules = [
    "away_from_center", "toward_center",
    "away_from_corner", "away_from_side",
    "upward", "downward",
]
for subfig, edge_rule in zip(subfigs.flat, edge_rules):
    subfig.subplots_adjust(left=0.0625, right=0.8375)
    ax = subfig.add_subplot(projection="ternary", ternary_sum=2 * gridsize)
    pc = ax.tribin(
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
# With ``ternary_sum`` equal to ``gridsize``, the vertices have integer coordinates.
# Below, one point is put on each vertex.
#
# - ``"toward_center"`` (default) assigns the points toward the center of the whole
#   triangle.
# - ``"away_from_center"`` assigns the points away from the center of the whole
#   triangle, except for those in the middle of the sides, where two triangles are
#   equally far, and the one between them is selected.
# - ``"away_from_corner"`` assigns the points away from the nearest corner, which
#   mostly selects upward triangles.
# - ``"away_from_side"`` assigns the points away from the nearest side, which mostly
#   selects downward triangles.
#
# All are symmetric with respect to the three axes.

gridsize = 5
t, l, r = get_integer_triangular_grid(gridsize)

fig = plt.figure(figsize=(10.8, 8.1))
subfigs = fig.subfigures(2, 2)

vertex_rules = [
    "toward_center", "away_from_center",
    "away_from_corner", "away_from_side",
]
for subfig, vertex_rule in zip(subfigs.flat, vertex_rules):
    subfig.subplots_adjust(left=0.0625, right=0.8375)
    ax = subfig.add_subplot(projection="ternary", ternary_sum=gridsize)
    pc = ax.tribin(
        t, l, r, gridsize=gridsize,
        vertex_rule=vertex_rule,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, color="C3", clip_on=False, zorder=3)
    draw_arrows(ax, t, l, r, gridsize, vertex_rule=vertex_rule)
    add_counts(ax, pc)
    ax.set_title(f'vertex_rule="{vertex_rule}"')
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(1))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = subfig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# Edges and vertices
# ------------------
#
# The defaults of ``edge_rule`` and ``vertex_rule`` are complementary.
# If one point is put on each vertex and on each midpoint of the edges, all the
# triangles get two points except for those on the sides, which have more points on
# their borders, and for one at or next to the center.

gridsize = 7
t, l, r = get_integer_triangular_grid(2 * gridsize)

fig = plt.figure()
fig.subplots_adjust(left=0.0625, right=0.8375)
ax = fig.add_subplot(projection="ternary", ternary_sum=2 * gridsize)
pc = ax.tribin(
    t, l, r, gridsize=gridsize, cmap="Blues", vmin=0, vmax=4, edgecolors="k")
ax.scatter(t, l, r, s=10, color="C3", clip_on=False, zorder=3)
draw_arrows(ax, t, l, r, gridsize)
add_counts(ax, pc)
for axis in [ax.taxis, ax.laxis, ax.raxis]:
    axis.set_major_locator(MultipleLocator(2))

cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
colorbar = fig.colorbar(pc, cax=cax, ticks=range(5))
colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``center_direction``
# --------------------
#
# If ``gridsize`` is a multiple of 3, the center is also on a vertex.
# There, no triangle can be selected symmetrically,
# and ``center_direction`` specifies the direction in which the point is assigned,
# irrespective of ``vertex_rule``.
#
# With ``ternary_sum`` equal to ``3 * gridsize``, the center has integer coordinates.
# Below, only one point is put on the center.
#
# - ``"tcorner"`` (default), ``"lcorner"``, and ``"rcorner"`` assign the point toward
#   this corner of the whole triangle, which selects a downward triangle.
# - ``"tside"``, ``"lside"``, and ``"rside"`` assign the point toward this side of the
#   whole triangle, i.e., the one opposite to the corner for this axis, which selects
#   an upward triangle.

gridsize = 3
t = l = r = np.array([gridsize])

fig = plt.figure(figsize=(10.8, 7.2))
subfigs = fig.subfigures(2, 3)

directions = [
    ["tcorner", "lcorner", "rcorner"],
    ["tside", "lside", "rside"],
]

for i, row in enumerate(directions):
    for j, center_direction in enumerate(row):
        subfigs[i, j].subplots_adjust(left=0.1125, right=0.8875)
        ax = subfigs[i, j].add_subplot(projection="ternary", ternary_sum=3 * gridsize)
        pc = ax.tribin(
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
