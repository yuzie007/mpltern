mpltern 1.1.0 (2026-XX-XX)
==========================

**Matplotlib 3.4.0-3.11.x**

What's new
----------

``tribin`` for points on grid vertices
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``ax.tribin`` could raise ``IndexError`` or count points in wrong triangles
when they are exactly on vertices of the triangular grid.
Such points are now assigned to one of the adjacent triangles as symmetrically
as possible, which can be controlled by the new options ``vertex_step_back``
and ``center_tiebreaker``.
See :doc:`gallery <../gallery/statistics/21.tribin_vertices>`.

``hexbin`` for points on hexagon borders
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Points exactly on edges or vertices of hexagons in ``ax.hexbin`` are now
assigned to one of the nearest hexagons in such a way that the three axes are
treated equivalently, except at the center of the triangle.
This can be controlled by the new options ``edge_tiebreaker``,
``vertex_tiebreaker``, and ``center_tiebreaker``.
See :doc:`gallery <../gallery/statistics/20.hexbin_borders>`.

``hexbin`` and ``tribin`` with empty bins removed
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When bins were removed by ``mincnt`` or by NaN from ``reduce_C_function``,
``ax.hexbin`` could draw all the hexagons at shifted positions or raise
``IndexError``, and ``ax.tribin`` could draw downward triangles as upward ones.
The remaining bins are now drawn correctly.

``get_integer_triangular_grid``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``mpltern.datasets.get_integer_triangular_grid`` is added to make a triangular
grid with integer coordinates, i.e., without rounding errors.

API changes
-----------

The ``prec`` parameter of ``get_triangular_grid``, ``get_shanon_entropies``,
and ``get_dirichlet_pdfs`` in ``mpltern.datasets`` is no longer used and is
deprecated. Specifying it raises ``FutureWarning``.
