mpltern 1.1.0 (2026-12-XX)
==========================

**Matplotlib 3.4.0-3.11.x**

What's new
----------

``tribin`` for points on triangle borders
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``ax.tribin`` could raise ``IndexError`` or count points in wrong triangles
when they are exactly on vertices of the triangular grid.
Such points are now assigned to one of the adjacent triangles as symmetrically
as possible, which can be controlled by the new options ``vertex_rule``
and ``center_direction``.

Points exactly on edges of the triangles were always counted in the upward
triangles, which made an artificial contrast to the downward triangles.
They are now assigned more evenly, and this can be controlled by the new option
``edge_rule``.
By default, points on edges are assigned away from the center of the whole triangle and
those on vertices toward it, which partly compensate each other if points are on both.
The previous behavior is available with ``edge_rule="upward"``.

See :doc:`gallery <../gallery/statistics/21.tribin_borders>` and
:doc:`background <../bin_borders>`
(https://github.com/yuzie007/mpltern/pull/18,
https://github.com/yuzie007/mpltern/pull/21,
https://github.com/yuzie007/mpltern/pull/23,
https://github.com/yuzie007/mpltern/pull/24,
https://github.com/yuzie007/mpltern/pull/26).

``hexbin`` for points on hexagon borders
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Points exactly on edges or vertices of hexagons in ``ax.hexbin`` are now
assigned to one of the nearest hexagons in such a way that the three axes are
treated equivalently, except at the center of the triangle.
This can be controlled by the new options ``edge_rule``,
``vertex_rule``, and ``center_direction``.
See :doc:`gallery <../gallery/statistics/20.hexbin_borders>` and
:doc:`background <../bin_borders>`
(https://github.com/yuzie007/mpltern/pull/20,
https://github.com/yuzie007/mpltern/pull/21,
https://github.com/yuzie007/mpltern/pull/26).

``hexbin`` and ``tribin`` with empty bins removed
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When bins were removed by ``mincnt`` or by NaN from ``reduce_C_function``,
``ax.hexbin`` could draw all the hexagons at shifted positions or raise
``IndexError``, and ``ax.tribin`` could draw downward triangles as upward ones.
The remaining bins are now drawn correctly
(https://github.com/yuzie007/mpltern/pull/19).

.. |matplotlib3.8.1| replace:: ``matplotlib>=3.8.1``
.. _matplotlib3.8.1: https://matplotlib.org/stable/api/prev_api_changes/api_changes_3.8.1.html#default-behaviour-of-hexbin-with-c-provided-requires-at-least-1-point

If ``C`` is given, empty bins are now not displayed by default,
as in :doc:`mpltern 1.0.0 <mpltern_1.0.0>` and in |matplotlib3.8.1|_
(https://github.com/matplotlib/matplotlib/pull/27179).
Since :doc:`mpltern 1.0.1 <mpltern_1.0.1>`, they were also given to ``reduce_C_function``,
which raised ``ValueError`` for, e.g., ``np.max``.
To display them, e.g., as zeros for ``np.sum``, specify ``mincnt=0``
(https://github.com/yuzie007/mpltern/pull/22).

``hexbin`` and ``tribin`` with hexagonal ``extent``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When ``extent`` did not form a triangle but, e.g., a hexagon,
``ax.hexbin`` and ``ax.tribin`` could count points in wrong bins or miss them, and
``ax.tribin`` could raise ``IndexError``.
The bins are now made in the triangle given by the lower limits
(https://github.com/yuzie007/mpltern/pull/29).
The order of the two limits for each axis does not matter, as in ``ax.set_ternary_lim``
(https://github.com/yuzie007/mpltern/pull/30).

``hexbin`` and ``tribin`` with input arrays
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``ax.hexbin`` and ``ax.tribin`` could overwrite the input arrays of ``t``, ``l``, and
``r`` with the normalized values. The input arrays are now kept unchanged
(https://github.com/yuzie007/mpltern/pull/29).

``hexbin`` and ``tribin`` with too short ``C``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When ``C`` was shorter than ``t``, ``l``, and ``r``, ``ax.hexbin`` and ``ax.tribin``
silently ignored the points without the corresponding values.
This now raises ``IndexError`` as in Matplotlib
(https://github.com/yuzie007/mpltern/pull/31).

``data`` in ``hexbin`` and ``tribin``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``ax.hexbin`` and ``ax.tribin`` now accept ``data``, e.g.,
``ax.hexbin("t", "l", "r", data=data)``, like ``ax.plot`` and ``ax.scatter``.
Previously, this was documented but raised an error
(https://github.com/yuzie007/mpltern/pull/28).

``get_integer_triangular_grid``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``mpltern.datasets.get_integer_triangular_grid`` is added to make a triangular
grid with integer coordinates, i.e., without rounding errors
(https://github.com/yuzie007/mpltern/pull/18).

``get_dirichlet_pdfs`` for large ``alpha``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``mpltern.datasets.get_dirichlet_pdfs`` raised ``OverflowError`` for large
``alpha``, e.g., ``(100, 100, 100)``.
The values are now calculated via their logarithms to avoid this
(https://github.com/yuzie007/mpltern/pull/25).

API changes
-----------

The default ``extent`` of ``ax.hexbin`` and ``ax.tribin`` is now always the whole
triangle, i.e., from 0 to ``ternary_sum`` for all the three axes.
Previously, it was taken from the limits of the axes, and hence the bins depended on
whether the limits were set before or after the call.
To have the bins within specific limits, specify ``extent``.
See :doc:`gallery <../gallery/statistics/12.with_limits>`
(https://github.com/yuzie007/mpltern/pull/29).

The ``prec`` parameter of ``get_triangular_grid``, ``get_shanon_entropies``,
and ``get_dirichlet_pdfs`` in ``mpltern.datasets`` is no longer used and is
deprecated. Specifying it raises ``FutureWarning``
(https://github.com/yuzie007/mpltern/pull/18).
