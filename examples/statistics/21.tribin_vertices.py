"""
==================
TriBin on vertices
==================

.. note::

    Available with ``mpltern>=1.1.0``

In ``ax.tribin``, points exactly on the vertices of the triangular grid are
shared by up to six triangles.
Each point is still counted only once, and the options ``vertex_step_back``
and ``center_tiebreaker`` control in which of the adjacent triangles.

These options matter mostly for data on a regular grid.
For continuously distributed data, points are rarely exactly on the vertices.
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

import mpltern
from mpltern.datasets import get_integer_triangular_grid

# %%
# ``vertex_step_back``
# --------------------
#
# With ``ternary_sum`` equal to ``gridsize``, the vertices have integer coordinates.
# Below, one point is put on each vertex.
#
# - ``"largest"`` (default) mostly selects upward triangles.
# - ``"above-smallest"`` mostly selects downward triangles.
#
# Both are symmetric with respect to the three axes.

gridsize = 4
t, l, r = get_integer_triangular_grid(gridsize)

fig = plt.figure(figsize=(10.8, 4.8))
fig.subplots_adjust(left=0.075, right=0.85, wspace=0.3)

for i, vertex_step_back in enumerate(["largest", "above-smallest"]):
    ax = fig.add_subplot(1, 2, i + 1, projection="ternary", ternary_sum=gridsize)
    pc = ax.tribin(
        t, l, r, gridsize=gridsize,
        vertex_step_back=vertex_step_back,
        cmap="Blues", vmin=0, vmax=3, edgecolors="k",
    )
    ax.scatter(t, l, r, color="C3", clip_on=False, zorder=3)
    ax.set_title(f'vertex_step_back="{vertex_step_back}"', pad=42)
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_major_locator(MultipleLocator(1))

    cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
    colorbar = fig.colorbar(pc, cax=cax, ticks=range(4))
    colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()

# %%
# ``center_tiebreaker``
# ---------------------
#
# If ``gridsize`` is a multiple of 3, the center is also on a vertex.
# There, no triangle can be selected symmetrically,
# and ``center_tiebreaker`` specifies the axis to break the tie.
# Below, only one point is put on the center.

gridsize = 3

fig = plt.figure(figsize=(10.8, 8.8))
fig.subplots_adjust(left=0.075, right=0.925, hspace=0.75, wspace=0.25)

for i, vertex_step_back in enumerate(["largest", "above-smallest"]):
    for j, center_tiebreaker in enumerate(["t", "l", "r"]):
        k = 3 * i + j + 1
        ax = fig.add_subplot(2, 3, k, projection="ternary", ternary_sum=gridsize)
        ax.tribin(
            [1], [1], [1], gridsize=gridsize,
            vertex_step_back=vertex_step_back,
            center_tiebreaker=center_tiebreaker,
            cmap="Blues", vmin=0, vmax=3, edgecolors="k",
        )
        ax.scatter([1], [1], [1], color="C3", zorder=3)
        ax.set_title(f'"{vertex_step_back}", "{center_tiebreaker}"', pad=42)
        for axis in [ax.taxis, ax.laxis, ax.raxis]:
            axis.set_major_locator(MultipleLocator(1))

plt.show()
