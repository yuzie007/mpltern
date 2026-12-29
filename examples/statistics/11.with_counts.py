"""
===============
Binned & counts
===============

The counts can be shown as texts in a binned plot.

``ax.hexbin`` and ``ax.tribin`` return a ``PolyCollection``, from which the
counts and the shapes of the bins can be obtained.
The shapes are given in the Cartesian coordinates, which can be converted to the
ternary coordinates using ``ax.transProjection.inverted()``.
"""
import numpy as np

import matplotlib.pyplot as plt
import mpltern


def get_centers(ax, pc):
    """Return the ternary coordinates of the centers of the bins.

    Hexagons on the sides are partly outside the triangle.
    For them, the centers are shifted toward the visible parts.
    """
    # ``hexbin`` has one polygon with many offsets, while ``tribin`` has many
    # polygons with one offset. Both give the shape of (bins, vertices, xy).
    vertices = np.array([path.vertices[:-1] for path in pc.get_paths()])
    vertices = vertices + pc.get_offsets()[:, None, :]

    # convert the Cartesian coordinates to the ternary coordinates
    trans = ax.transProjection.inverted()
    vertices = trans.transform(vertices.reshape(-1, 2)).reshape(*vertices.shape[:2], 3)

    # Take the middle of the center and the average of the visible vertices.
    # They are the same for the bins fully inside the triangle.
    centers = vertices.mean(axis=1)
    is_visible = vertices.min(axis=2, keepdims=True) > -1e-6
    return 0.5 * (centers + vertices.mean(axis=1, where=is_visible))


def add_counts(ax, pc, **kwargs):
    """Show the count of each bin as text."""
    counts = pc.get_array()
    # relative luminance of the bins from 0 (black) to 1 (white)
    # https://www.w3.org/TR/WCAG22/#dfn-relative-luminance
    rgb = pc.to_rgba(counts)[:, :3]
    rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    luminance = rgb @ (0.2126, 0.7152, 0.0722)
    for tlr, count, lum in zip(get_centers(ax, pc), counts, luminance):
        # Select black or white, whichever has the higher contrast to the bin.
        # https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio
        color = "k" if (lum + 0.05) / 0.05 > 1.05 / (lum + 0.05) else "w"
        ax.text(
            *tlr, f"{count:.0f}", color=color, ha="center", va="center_baseline",
            **kwargs,
        )


np.random.seed(19680801)
t, l, r = np.random.dirichlet(alpha=(2.0, 2.0, 2.0), size=1000).T

fig = plt.figure(figsize=(10.8, 4.8))
fig.subplots_adjust(left=0.075, right=0.85, wspace=0.3)

ax = fig.add_subplot(1, 2, 1, projection="ternary")
pc = ax.hexbin(t, l, r, gridsize=10, edgecolors="k")
add_counts(ax, pc, fontsize="small")
ax.set_title("hexbin")

cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
colorbar = fig.colorbar(pc, cax=cax)
colorbar.set_label("Count", rotation=270, va="baseline")

ax = fig.add_subplot(1, 2, 2, projection="ternary")
pc = ax.tribin(t, l, r, gridsize=10, edgecolors="k")
add_counts(ax, pc, fontsize="small")
ax.set_title("tribin")

cax = ax.inset_axes([1.05, 0.1, 0.05, 0.9], transform=ax.transAxes)
colorbar = fig.colorbar(pc, cax=cax)
colorbar.set_label("Count", rotation=270, va="baseline")

plt.show()
