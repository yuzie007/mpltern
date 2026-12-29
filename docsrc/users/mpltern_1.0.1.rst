mpltern 1.0.1 (2023-08-22)
==========================

**Matplotlib 3.4.0-3.7.x**

What's new
----------

``mincnt`` of ``hexbin`` and ``tribin`` with ``C``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

If ``C`` is given, bins with exactly ``mincnt`` points are now also displayed,
consistently with the case without ``C``
(https://github.com/matplotlib/matplotlib/pull/26113).
Previously, only bins with more than ``mincnt`` points were displayed.
