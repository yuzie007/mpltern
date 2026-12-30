.. currentmodule:: matplotlib.axes

###################
Implemented Methods
###################

The following methods are available, instead of by giving ``x`` and ``y`` as
the first two arguments, by giving ``t``, ``l``, ``r`` as the first three
arguments:

- `TernaryAxes.text <Axes.text>`
- `TernaryAxes.plot <Axes.plot>`
- `TernaryAxes.scatter <Axes.scatter>`
- `TernaryAxes.fill <Axes.fill>`
- `TernaryAxes.tricontour <Axes.tricontour>`
- `TernaryAxes.tricontourf <Axes.tricontourf>`
- `TernaryAxes.tripcolor <Axes.tripcolor>`
- `TernaryAxes.triplot <Axes.triplot>`

Similarly, the following methods are available by giving,
``t``, ``l``, ``r``, ``dt``, ``dl``, ``dr`` as the first six arguments
instead of ``x``, ``y``, ``dx``, ``dy``:

- `TernaryAxes.arrow <Axes.arrow>`
- `TernaryAxes.quiver <Axes.quiver>`

.. Note::

    In the methods above, by setting the corresponding ``transform``,
    one CAN still pass ``x`` and ``y`` for the plots onto the Cartesian
    coordinates like `data, axes, figure, and display coordinates <https://matplotlib.org/tutorials/advanced/transforms_tutorial.html#sphx-glr-tutorials-advanced-transforms-tutorial-py>`_
    of Matplotlib ``Axes``.

The following methods are for binned plots.
The first three arguments are for ``t``, ``l``, and ``r``, and ``gridsize`` must
be one integer value.

- `.TernaryAxes.hexbin`
- `.TernaryAxes.tribin`

.. Matplotlib

Furthermore, the following methods and attributes are implemented,
which should work as expected from the correspondences of Matplotlib:

- Similarly to `Axes.get_xlabel` and `Axes.get_ylabel`:
    - `.TernaryAxes.get_tlabel`
    - `.TernaryAxes.get_llabel`
    - `.TernaryAxes.get_rlabel`
- Similarly to `Axes.set_xlabel` and `Axes.set_ylabel`:
    - `.TernaryAxes.set_tlabel`
    - `.TernaryAxes.set_llabel`
    - `.TernaryAxes.set_rlabel`
- Similarly to `Axes.axhline` and `Axes.axvline`:
    - `.TernaryAxes.axtline`
    - `.TernaryAxes.axlline`
    - `.TernaryAxes.axrline`
- Similarly to `Axes.axhspan` and `Axes.axvspan`:
    - `.TernaryAxes.axtspan`
    - `.TernaryAxes.axlspan`
    - `.TernaryAxes.axrspan`
- Similarly to `Axes.get_xlim` and `Axes.get_ylim`:
    - `.TernaryAxes.get_tlim`
    - `.TernaryAxes.get_llim`
    - `.TernaryAxes.get_rlim`
- Similarly to `Axes.set_xlim` and `Axes.set_ylim`:
    - `.TernaryAxes.set_tlim`
    - `.TernaryAxes.set_llim`
    - `.TernaryAxes.set_rlim`
- Similarly to `Axes.get_xaxis_transform` and `Axes.get_yaxis_transform`:
    - `.TernaryAxes.get_taxis_transform`
    - `.TernaryAxes.get_laxis_transform`
    - `.TernaryAxes.get_raxis_transform`
- Similarly to `Axes.xaxis` and `Axes.yaxis`:
    - `.TernaryAxes.taxis`
    - `.TernaryAxes.laxis`
    - `.TernaryAxes.raxis`

The following methods set the limits of all the three axes at once:

- `.TernaryAxes.set_ternary_lim`
- `.TernaryAxes.set_ternary_min`
- `.TernaryAxes.set_ternary_max`

The following methods accept ``"t"``, ``"l"``, ``"r"``, and ``"both"`` for ``axis``,
where ``"both"`` is for all the three axes:

- `.TernaryAxes.grid`
- `.TernaryAxes.tick_params`

.. Note::

    All the above methods and attributes are designed to be accessible
    only via the `object-oriented API of Matplotlib
    <https://matplotlib.org/api/index.html#the-object-oriented-api>`_.
    The pyplot API may not work as expected.
