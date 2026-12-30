"""
===============
Binned & limits
===============

By default, ``ax.hexbin`` and ``ax.tribin`` make the bins in the whole triangle,
irrespective of the limits of the axes.
The region of the bins can be changed by ``extent``.

.. note::

    Behavior changed in ``mpltern==1.1.0``

In the following figures, the limits are set with ``fit="none"`` so that the bins can be
compared at the same positions and in the same scale.
The gray lines show the whole triangle.
"""
# %%
# Triangular limits
# -----------------
# - Left: Without limits.
# - Middle: If we set only the limits, the bins are the same as those on the left and
#   are simply cropped.
# - Right: If we also give the limits as ``extent``, the bins are made only in this
#   region. ``gridsize`` is now the number of the bins along each side of this region.
import numpy as np

import matplotlib.pyplot as plt
import mpltern

np.random.seed(19680801)
t, l, r = np.random.dirichlet(alpha=(2.0, 2.0, 2.0), size=10000).T


def compare(limits):
    fig = plt.figure(figsize=(10.8, 7.2))
    subfigs = fig.subfigures(2, 3)
    for i, method in enumerate(["hexbin", "tribin"]):
        for j, title in enumerate(["no limits", "limits", "limits & extent"]):
            subfigs[i, j].subplots_adjust(left=0.08, right=0.92)
            ax = subfigs[i, j].add_subplot(projection="ternary")
            extent = limits if j == 2 else None
            getattr(ax, method)(t, l, r, gridsize=10, extent=extent, edgecolors="k")
            if j > 0:
                ax.set_ternary_lim(*limits, fit="none")
                # whole triangle
                ax.fill(
                    [1, 0, 0], [0, 1, 0], [0, 0, 1], fc="none", ec="0.8", clip_on=False
                )
            ax.set_title(f"{method}: {title}")


compare((
    0.1, 0.5,  # tmin, tmax
    0.2, 0.6,  # lmin, lmax
    0.3, 0.7,  # rmin, rmax
))

plt.show()

# %%
# Hexagonal limits
# ----------------
# The limits can also form a hexagon.
# If they are given as ``extent``, the bins are made in the triangle given by the lower
# limits, which encloses the hexagon, and ``gridsize`` is for this triangle.
# In the following example, the triangle is from 0.1 to 0.8 for each axis, and the size
# of the bins is therefore 0.7 / 10 = 0.07.
compare((
    0.1, 0.7,  # tmin, tmax
    0.1, 0.7,  # lmin, lmax
    0.1, 0.7,  # rmin, rmax
))

plt.show()
