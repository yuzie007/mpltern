#####################
Points on Bin Borders
#####################

.. note::

    This page describes the behavior in ``mpltern>=1.1.0``.

In ``ax.hexbin`` and ``ax.tribin``, points exactly on the borders of the bins are
shared by two or more bins, but each point is counted only once.
This page explains how such points are assigned and what this means for the counts.
See the gallery for how to use the options for
:doc:`hexbin <gallery/statistics/20.hexbin_borders>` and
:doc:`tribin <gallery/statistics/21.tribin_borders>`.

For continuously distributed data, for which ``ax.hexbin`` and ``ax.tribin`` are mainly
meant, this hardly matters, because such data rarely have points exactly on the borders.

It matters if you intentionally put points on the borders, e.g., on a regular grid.
Note that the coordinates must then be free from rounding errors of floating-point
numbers, e.g., by using integers, half-integers, or, in general, integers divided by
powers of two.
The grid spacing should also be such a number, e.g., an integer by setting
``ternary_sum`` to a multiple of ``gridsize``.
Otherwise, the points are slightly inside one of the bins and are simply counted there.

As a reference, we consider the *equal split*, where each point is split equally
among the bins sharing it.
The closer the actual counts are to the equal split, the fewer artifacts the plot
has.

In the figures below, one point is put on each edge midpoint or on each vertex of
the bins, and the arrows indicate the bins in which the points are counted.
The numbers are the actual counts.

``hexbin``
==========

For ``ax.hexbin``, the actual counts are the same as the equal split almost
everywhere.

Edges
-----

Each point on an edge is shared by two hexagons, and thus the equal split gives
3 points to each hexagon.
Each hexagon actually gets the points on one of every two opposite edges, i.e.,
also 3 points.
This holds for all the hexagons, and the three axes are treated equivalently.

.. plot:: bin_borders.py plot_hexbin_edges
   :include-source: false

The gray arrows are for points outside the triangle, which do not exist in actual data
and are shown only to demonstrate that the rule is the same everywhere.
Without these points, the hexagons on the sides and at the corners get 2 points and
1 point, respectively, which are also the same as the equal split.

Vertices
--------

Each point on a vertex is shared by three hexagons, and thus the equal split gives
2 points to each hexagon.
Including the points outside the triangle (gray arrows), all the hexagons actually get
2 points except for one at or next to the center of the triangle, which gets 3 points.

.. plot:: bin_borders.py plot_hexbin_vertices
   :include-source: false

The colors show the arrangements of the arrows around the hexagons.
Except around the center (gray), there are only four arrangements up to rotation.
The hexagons on the sides and at the corners also have one of them.
The figure is for ``vertex_rule="cyclic"`` (default), and ``"anticyclic"`` gives its
mirror image.

- If ``gridsize`` is a multiple of 3 (6 and 9), the center of the triangle is also the
  center of a hexagon, and the three axes are treated equivalently.
- Otherwise (7 and 8), the center of the triangle is on a vertex, and one of the three
  hexagons sharing it must be selected.
  This is the only point which breaks the equivalence of the three axes, and it is
  controlled by ``center_direction``.

Without the points outside the triangle, the hexagons on the sides get 1 point,
which is the same as the equal split.
The hexagons at the corners get no points, while the equal split gives 1/3.
The missing three thirds correspond to the extra point around the center.

``tribin``
==========

For ``ax.tribin``, the counts for only edges or only vertices cannot be as even as for
``ax.hexbin``.
The defaults of ``edge_rule`` and ``vertex_rule`` are therefore chosen so that they
compensate each other if points are on both.

Edges
-----

Each point on an edge is shared by an upward and a downward triangle, and thus the
equal split gives 1.5 points to each triangle.
Since this is not an integer, the counts must differ among the triangles.

.. plot:: bin_borders.py plot_tribin_edges
   :include-source: false

- ``edge_rule="away_from_center"`` (default, left) assigns each point to the triangle
  farther from the center of the whole triangle.
- ``edge_rule="toward_center"`` (right) assigns each point to the nearer one.

On the sides of the whole triangle, there is only one triangle to select.
Most of the triangles get 1 or 2 points in both cases, but those around the center get
fewer points for ``"away_from_center"`` and more points for ``"toward_center"``.

Vertices
--------

Each point on a vertex inside the whole triangle is shared by six triangles.
Since there are only about half as many vertices as triangles, many triangles
inevitably get no points.

.. plot:: bin_borders.py plot_tribin_vertices
   :include-source: false

- ``vertex_rule="toward_center"`` (default, left) assigns each point to the triangle
  nearest to the center of the whole triangle.
- ``vertex_rule="away_from_center"`` (right) assigns each point to the farthest one.
  In the middle of a side, where two triangles are equally far, the one between them is
  selected.

If ``gridsize`` is a multiple of 3 (bottom), the center of the whole triangle is on a
vertex, and one of the six triangles sharing it must be selected.
This is the only point which breaks the equivalence of the three axes, and it is
controlled by ``center_direction``.

Edges and vertices
------------------

If points are on both edges and vertices, the equal split gives 2 points to each
triangle that is not on the sides.

.. plot:: bin_borders.py plot_tribin_both
   :include-source: false

- With the defaults (top left), all these triangles actually get 2 points except for one
  at or next to the center, which gets 3 points.
  Most of them get either one point on an edge and one on a vertex or two points on
  edges and none on a vertex.
  The triangles on the sides and at the corners get 3 and 4 points, respectively, which
  are the closest integers to the equal split, 17/6 and 25/6.
  This holds for any ``gridsize`` of 4 or larger.
- With both options reversed (bottom right), most of these triangles also get 2 points,
  but the counts on the sides and at the corners are farther from the equal split.
- With the same value for both options (top right and bottom left), the two
  contributions add up instead of compensating each other.
  Most of the triangles then get 1 or 3 points.
  For ``"toward_center"``, the one at the center gets 6 points, while for
  ``"away_from_center"``, those at the corners get 6 points.

The counts with the defaults are this even only if there is one point on each edge.
If there are more, the points on the edges outweigh those on the vertices, and the
counts vary among the triangles.

Other options
-------------

The options also accept rules based on the corners and the sides of the whole triangle
as well as on the orientations of the triangles.

- ``"away_from_corner"`` and ``"away_from_side"`` assign the points away from the
  nearest corner and side, respectively.
  The former prefers upward triangles, and the latter downward triangles.
- ``edge_rule="upward"`` gives all the points to the upward triangles, like the bins of
  ``np.histogram``, which include their lower limits but not their upper limits.
  This is the behavior before mpltern 1.1.0.
- ``edge_rule="downward"`` gives them to the downward triangles except on the sides of
  the whole triangle.
