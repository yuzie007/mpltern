"""Make the figures for `bin_borders.rst` by the ``plot`` directive."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb

import mpltern
from mpltern import hexbin_helpers, tribin_helpers
from mpltern.datasets import get_integer_triangular_grid


def remove_alpha(color, alpha=1.0, background="white"):
    """Return the opaque color that looks like ``color`` with ``alpha``."""
    rgb = to_rgb(color)
    bg = to_rgb(background)
    return tuple(alpha * c + (1 - alpha) * b for c, b in zip(rgb, bg))


# arrangements of arrows from the vertices of a hexagon, listed anticlockwise from any
# of them
# i: into the hexagon
# a, c: into the adjacent hexagon in the anticlockwise or the clockwise direction
HEXAGON_COLORS = {
    "aicaic": remove_alpha("C1", 0.4),
    "aiaicc": remove_alpha("C2", 0.4),
    "aiccic": remove_alpha("C4", 0.4),
    "aaicai": remove_alpha("C0", 0.4),
}
CENTER_COLOR = remove_alpha("C7", 0.4)
# The arrows from the edges have only one arrangement.
EDGE_COLOR = remove_alpha("C9", 0.4)

# vertices and midpoints of the edges of a hexagon relative to its center,
# listed anticlockwise, in units of 1/3 and 1/2 of the hexagon indices
HEXAGON_VERTICES = np.array([
    (2, -1, -1), (1, 1, -2), (-1, 2, -1), (-2, 1, 1), (-1, -1, 2), (1, -2, 1)])
HEXAGON_EDGES = np.array([
    (1, 0, -1), (1, -1, 0), (0, -1, 1), (-1, 0, 1), (-1, 1, 0), (0, 1, -1)])


def add_ternary(subfig, ternary_sum, title, **kwargs):
    ax = subfig.add_subplot(projection="ternary", ternary_sum=ternary_sum)
    for axis in [ax.taxis, ax.laxis, ax.raxis]:
        axis.set_ticks([])
    ax.set_title(title, **kwargs)
    return ax


def draw_arrows(ax, points, bins, gridsize, length):
    """Draw arrows from points toward the centers of the selected bins.

    ``length`` is in units of the grid spacing, and the width also scales with it.
    The arrows from the points outside the triangle are shown in gray.
    """
    spacing = ax.ternary_sum / gridsize
    shift = (gridsize - bins.sum(axis=0)) / 3  # from the indices to the center
    vectors = (bins + shift) * spacing - points
    vectors *= length * spacing / np.sqrt(0.5 * (vectors ** 2).sum(axis=0))
    colors = np.where(points.min(axis=0) < 0, "C7", "C3")
    ax.quiver(
        *points, *vectors, color=colors, width=0.036 / gridsize,
        headlength=4, headaxislength=3.5,
        angles="xy", scale_units="xy", scale=1, clip_on=False, zorder=3)
    ax.scatter(*points, color=colors, s=5, clip_on=False, zorder=3)


# hexbin

def get_arrangement(hexagon, bins):
    """Return the arrangement of the arrows around the hexagon."""
    states = ""
    for i, offset in enumerate(HEXAGON_VERTICES):
        selected = bins[tuple(3 * hexagon + offset)]
        following = hexagon + (offset + HEXAGON_VERTICES[(i + 1) % 6]) // 3
        states += (
            "i" if selected == tuple(hexagon)
            else "a" if selected == tuple(following) else "c")
    rotations = [states[k:] + states[:k] for k in range(6)]
    return next(s for s in rotations if s in HEXAGON_COLORS)


def draw_hexbin(ax, gridsize, offsets, **kwargs):
    """Draw ``ax.hexbin`` with counts and arrows.

    The arrows are shown also for the points outside the triangle.
    """
    total = ax.ternary_sum
    scale = total // gridsize
    n = (gridsize + 1) * (gridsize + 2) // 2
    hexagons = np.array(hexbin_helpers.serial_to_ternary(gridsize, np.arange(n))).T
    points = scale * hexagons[:, None] + offsets
    points = np.unique(points.reshape(-1, 3), axis=0).T
    bins = np.array(hexbin_helpers.calc_ternary_indices(
        *points, gridsize, (0, total) * 3, **kwargs)[3:])

    pc = ax.hexbin(
        *points[:, points.min(axis=0) >= 0], gridsize=gridsize, edgecolors="gray",
        clip_on=False, **kwargs)
    draw_arrows(ax, points, bins, gridsize, 0.32)

    # Use the colors for the arrangements and show the counts by texts.
    colors = [EDGE_COLOR] * n
    if scale == 3:
        bins = dict(zip(map(tuple, points.T.tolist()), map(tuple, bins.T.tolist())))
        colors = [
            CENTER_COLOR if np.ptp(hexagon) <= 1
            else HEXAGON_COLORS[get_arrangement(hexagon, bins)]
            for hexagon in hexagons]
    for hexagon, count, color in zip(hexagons, pc.get_array(), colors):
        ax.text(
            *(scale * hexagon), f"{count:.0f}", ha="center", va="center_baseline",
            bbox={"boxstyle": "circle,pad=0.1", "fc": color, "ec": "none"})
    pc.set_array(None)
    pc.set_facecolor(colors)


def plot_hexbin_edges():
    fig = plt.figure(figsize=(10.8, 5.4))
    gridsize = 6
    for subfig, rule in zip(fig.subfigures(1, 2), ["cyclic", "anticyclic"]):
        subfig.subplots_adjust(left=0.12, right=0.88, bottom=0.1, top=0.8)
        title = f'edge_rule="{rule}"'
        ax = add_ternary(subfig, 2 * gridsize, title, pad=40)
        draw_hexbin(ax, gridsize, HEXAGON_EDGES, edge_rule=rule)


def plot_hexbin_vertices():
    fig = plt.figure(figsize=(10.8, 10.8))
    rule = "cyclic"
    for subfig, gridsize in zip(fig.subfigures(2, 2).flat, [6, 7, 8, 9]):
        subfig.subplots_adjust(left=0.12, right=0.88, bottom=0.1, top=0.8)
        title = f'gridsize={gridsize}, vertex_rule="{rule}"'
        ax = add_ternary(subfig, 3 * gridsize, title, pad=40)
        draw_hexbin(ax, gridsize, HEXAGON_VERTICES, vertex_rule=rule)


# tribin

def draw_tribin(ax, gridsize, points, **kwargs):
    """Draw ``ax.tribin`` with counts and arrows."""
    total = ax.ternary_sum
    pc = ax.tribin(
        *points, gridsize=gridsize, edgecolors="gray", cmap="Blues", vmin=0, vmax=6,
        **kwargs)
    triangles = np.array(
        tribin_helpers.serial_to_ternary(gridsize, np.arange(gridsize ** 2)))
    shift = (gridsize - triangles.sum(axis=0)) / 3  # from the indices to the center
    centers = (triangles + shift) * total / gridsize
    for center, count in zip(centers.T, pc.get_array()):
        ax.text(
            *center, f"{count:.0f}", color="k" if count < 4 else "w",
            ha="center", va="center_baseline", zorder=4)
    bins = np.array(tribin_helpers.calc_ternary_indices(
        *points, gridsize, (0, total) * 3, **kwargs)[3:])
    draw_arrows(ax, points, bins, gridsize, 0.21)


def plot_tribin_edges():
    subfigs = plt.figure(figsize=(10.8, 10.8)).subfigures(2, 2)
    for row, gridsize in zip(subfigs, [5, 6]):
        points = np.array(get_integer_triangular_grid(2 * gridsize))
        points = points[:, (points % 2 == 1).any(axis=0)]
        for subfig, rule in zip(row, ["away_from_center", "toward_center"]):
            subfig.subplots_adjust(left=0.12, right=0.88, bottom=0.1, top=0.8)
            title = f'gridsize={gridsize}, edge_rule="{rule}"'
            ax = add_ternary(subfig, 2 * gridsize, title, pad=10)
            draw_tribin(ax, gridsize, points, edge_rule=rule)


def plot_tribin_vertices():
    subfigs = plt.figure(figsize=(10.8, 10.8)).subfigures(2, 2)
    for row, gridsize in zip(subfigs, [5, 6]):
        points = np.array(get_integer_triangular_grid(gridsize))
        for subfig, rule in zip(row, ["toward_center", "away_from_center"]):
            subfig.subplots_adjust(left=0.12, right=0.88, bottom=0.1, top=0.8)
            title = f'gridsize={gridsize}, vertex_rule="{rule}"'
            ax = add_ternary(subfig, gridsize, title, pad=10)
            draw_tribin(ax, gridsize, points, vertex_rule=rule)


def plot_tribin_both():
    subfigs = plt.figure(figsize=(10.8, 10.8)).subfigures(2, 2)
    gridsize = 7
    points = np.array(get_integer_triangular_grid(2 * gridsize))
    for row, edge_rule in zip(subfigs, ["away_from_center", "toward_center"]):
        for subfig, vertex_rule in zip(row, ["toward_center", "away_from_center"]):
            subfig.subplots_adjust(left=0.12, right=0.88, bottom=0.1, top=0.8)
            title = f'edge_rule="{edge_rule}"\nvertex_rule="{vertex_rule}"'
            ax = add_ternary(subfig, 2 * gridsize, title, pad=10)
            draw_tribin(
                ax, gridsize, points, edge_rule=edge_rule, vertex_rule=vertex_rule)
