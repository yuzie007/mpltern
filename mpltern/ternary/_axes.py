import matplotlib.collections as mcoll
import matplotlib.colors as mcolors
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import matplotlib.transforms as mtransforms
import numpy as np
from matplotlib import _api, _preprocess_data, cbook

from mpltern import hexbin_helpers, tribin_helpers
from mpltern._ternary_helpers import (
    calc_triangular_max,
    normalize_tlr,
    sort_ternary_lim,
)
from mpltern._ternary_parsers import (
    parse_ternary_multiple,
    parse_ternary_single,
    parse_ternary_vector,
)
from mpltern.ternary._base import TernaryAxesBase


class TernaryAxes(TernaryAxesBase):
    """
    A ternary graph projection, where the input dimensions are *t*, *l*, *r*.
    The plot starts from the top and goes anti-clockwise.
    """
    name = 'ternary'

    text = parse_ternary_single(TernaryAxesBase.text)

    def axtline(self, x=0, ymin=0, ymax=1, **kwargs):
        """
        Add a equi-t line across the axes.

        Parameters
        ----------
        x : float, default: 0
            x position in data coordinates of the equi-t line.

        ymin : float, default: 0
            Should be between 0 and 1, 0 being one end of the plot, 1 the
            other of the plot.

        ymax : float, default: 1
            Should be between 0 and 1, 0 being one end of the plot, 1 the
            other of the plot.

        Returns
        -------
        `matplotlib.lines.Line2D`

        Other Parameters
        ----------------
        **kwargs
            Valid keyword arguments are `matplotlib.lines.Line2D` properties,
            except for 'transform'.

        See Also
        --------
        axtspan : Add a equi-t span across the axis.
        """
        if "transform" in kwargs:
            raise ValueError(
                "'transform' is not allowed as a kwarg;"
                + "axtline generates its own transform.")
        trans = self.get_taxis_transform(which='grid')
        l = mlines.Line2D([x, x], [ymin, ymax], transform=trans, **kwargs)
        self.add_line(l)
        return l

    def axlline(self, x=0, ymin=0, ymax=1, **kwargs):
        """
        Add a equi-l line across the axes.

        Parameters
        ----------
        x : float, default: 0
            x position in data coordinates of the equi-l line.

        ymin : float, default: 0
            Should be between 0 and 1, 0 being one end of the plot, 1 the
            other of the plot.

        ymax : float, default: 1
            Should be between 0 and 1, 0 being one end of the plot, 1 the
            other of the plot.

        Returns
        -------
        `matplotlib.lines.Line2D`

        Other Parameters
        ----------------
        **kwargs
            Valid keyword arguments are `matplotlib.lines.Line2D` properties,
            except for 'transform'.

        See Also
        --------
        axlspan : Add a equi-l span across the axis.
        """
        if "transform" in kwargs:
            raise ValueError(
                "'transform' is not allowed as a kwarg;"
                + "axlline generates its own transform.")
        trans = self.get_laxis_transform(which='grid')
        l = mlines.Line2D([x, x], [ymin, ymax], transform=trans, **kwargs)
        self.add_line(l)
        return l

    def axrline(self, x=0, ymin=0, ymax=1, **kwargs):
        """
        Add a equi-r line across the axes.

        Parameters
        ----------
        x : float, default: 0
            x position in data coordinates of the equi-r line.

        ymin : float, default: 0
            Should be between 0 and 1, 0 being one end of the plot, 1 the
            other of the plot.

        ymax : float, default: 1
            Should be between 0 and 1, 0 being one end of the plot, 1 the
            other of the plot.

        Returns
        -------
        `matplotlib.lines.Line2D`

        Other Parameters
        ----------------
        **kwargs
            Valid keyword arguments are `matplotlib.lines.Line2D` properties,
            except for 'transform'.

        See Also
        --------
        axrspan : Add a equi-r span across the axis.
        """
        if "transform" in kwargs:
            raise ValueError(
                "'transform' is not allowed as a kwarg;"
                + "axrline generates its own transform.")
        trans = self.get_raxis_transform(which='grid')
        l = mlines.Line2D([x, x], [ymin, ymax], transform=trans, **kwargs)
        self.add_line(l)
        return l

    def axline(self, xy1, xy2=None, *, slope=None, **kwargs):
        """
        Add an infinitely long straight line.

        The line can be defined either by two points *xy1* and *xy2*, or
        by one point *xy1* and a *slope*.

        Parameters
        ----------
        xy1, xy2 : (float, float, float)
            Points for the line to pass through in the order of *t*, *l*, *r*.
            Either *xy2* or *slope* has to be given.

        slope : (float, float, float), optional
            The direction of the line, i.e., the changes of *t*, *l*, *r* along
            the line. They should sum to zero.
            Either *xy2* or *slope* has to be given.

        Returns
        -------
        `matplotlib.lines.AxLine`

        Other Parameters
        ----------------
        **kwargs
            Valid keyword arguments are `matplotlib.lines.Line2D` properties.
            If *transform* is for two-dimensional coordinates, e.g.,
            ``ax.transAxes``, *xy1*, *xy2*, and *slope* are given in the same
            way as for `matplotlib.axes.Axes.axline`.

        See Also
        --------
        axtline : Add a equi-t line across the axes.
        """
        k = 'transform'
        if k in kwargs and kwargs[k].input_dims == 2:
            return super().axline(xy1, xy2, slope=slope, **kwargs)

        if k in kwargs and kwargs[k] == self.transTernaryAxes:
            trans = self.transAxesProjection
            trans_xy = self.transAxes
        else:
            trans = self.transProjection
            trans_xy = None

        tlr1 = xy1
        tlr2 = xy2

        xy1 = trans.transform(tlr1)
        if xy2 is not None:
            xy2 = trans.transform(tlr2)
        if slope is not None:
            slope = np.asarray(slope)
            if slope.size != 3:
                raise ValueError("'slope' must be of length 3")
            xy3 = trans.transform(tlr1 + np.asarray(slope))
            dx = xy3[0] - xy1[0]
            dy = xy3[1] - xy1[1]
            if np.allclose(dx, 0.0):
                slope = np.inf
            else:
                slope = dy / dx

        if k in kwargs:
            kwargs['transform'] = trans_xy

        return super().axline(xy1, xy2, slope=slope, **kwargs)

    def axtspan(self, xmin, xmax, ymin=0, ymax=1, **kwargs):
        """
        Add a span for the bottom coordinate.

        Parameters
        ----------
        xmin : float
               Lower limit of the top span in data units.
        xmax : float
               Upper limit of the top span in data units.
        ymin : float, optional, default: 0
               Lower limit of the span from end to end in relative
               (0-1) units.
        ymax : float, optional, default: 1
               Upper limit of the span from end to end in relative
               (0-1) units.

        Returns
        -------
        `matplotlib.patches.Polygon`

        Other Parameters
        ----------------
        **kwargs : `matplotlib.patches.Polygon` properties

        See Also
        --------
        axlspan : Add a span for the left coordinate.
        axrspan : Add a span for the right coordinate.
        """
        trans = self.get_taxis_transform(which='grid')
        verts = (xmin, ymin), (xmin, ymax), (xmax, ymax), (xmax, ymin)
        p = mpatches.Polygon(verts, **kwargs)
        p.set_transform(trans)
        self.add_patch(p)
        return p

    def axlspan(self, xmin, xmax, ymin=0, ymax=1, **kwargs):
        """
        Add a span for the left coordinate.

        Parameters
        ----------
        xmin : float
               Lower limit of the left span in data units.
        xmax : float
               Upper limit of the left span in data units.
        ymin : float, optional, default: 0
               Lower limit of the span from end to end in relative
               (0-1) units.
        ymax : float, optional, default: 1
               Upper limit of the span from end to end in relative
               (0-1) units.

        Returns
        -------
        `matplotlib.patches.Polygon`

        Other Parameters
        ----------------
        **kwargs : `matplotlib.patches.Polygon` properties

        See Also
        --------
        axtspan : Add a span for the top coordinate.
        axrspan : Add a span for the right coordinate.
        """
        trans = self.get_laxis_transform(which='grid')
        verts = (xmin, ymin), (xmin, ymax), (xmax, ymax), (xmax, ymin)
        p = mpatches.Polygon(verts, **kwargs)
        p.set_transform(trans)
        self.add_patch(p)
        return p

    def axrspan(self, xmin, xmax, ymin=0, ymax=1, **kwargs):
        """
        Add a span for the right coordinate.

        Parameters
        ----------
        xmin : float
               Lower limit of the right span in data units.
        xmax : float
               Upper limit of the right span in data units.
        ymin : float, optional, default: 0
               Lower limit of the span from end to end in relative
               (0-1) units.
        ymax : float, optional, default: 1
               Upper limit of the span from end to end in relative
               (0-1) units.

        Returns
        -------
        `matplotlib.patches.Polygon`

        Other Parameters
        ----------------
        **kwargs : `matplotlib.patches.Polygon` properties

        See Also
        --------
        axtspan : Add a span for the top coordinate.
        axlspan : Add a span for the left coordinate.
        """
        trans = self.get_raxis_transform(which='grid')
        verts = (xmin, ymin), (xmin, ymax), (xmax, ymax), (xmax, ymin)
        p = mpatches.Polygon(verts, **kwargs)
        p.set_transform(trans)
        self.add_patch(p)
        return p

    plot = parse_ternary_multiple(TernaryAxesBase.plot)
    scatter = parse_ternary_multiple(TernaryAxesBase.scatter)

    @_preprocess_data(replace_names=["t", "l", "r", "C"])
    def hexbin(self, t, l, r, C=None, gridsize=100, bins=None,
               xscale='linear', yscale='linear', extent=None,
               cmap=None, norm=None, vmin=None, vmax=None,
               alpha=None, linewidths=None, edgecolors='face',
               reduce_C_function=np.mean, mincnt=None, marginals=False,
               *, edge_rule='cyclic', vertex_rule='cyclic',
               center_direction='t',
               **kwargs):
        """
        Make a 2D hexagonal binning plot of points *t*, *l*, *r*.

        If *C* is *None*, the value of the hexagon is determined by the number
        of points in the hexagon. Otherwise, *C* specifies values at the
        coordinate (t[i], l[i], r[i]).
        For each hexagon, these values are reduced using *reduce_C_function*.

        Parameters
        ----------
        t, l, r : array-like
            The data positions. *t*, *l*, and *r* must be of the same length.

        C : array-like, optional
            If given, these values are accumulated in the bins. Otherwise,
            every point has a value of 1. Must be of the same length as *t*,
            *l*, and *r*.

        gridsize : int, default: 100
            Number of hexagons in one direction between min and max.
            In mpltern, all the three directions have the same gridsize.

        bins : 'log' or int or sequence, default: None
            Discretization of the hexagon values.

            - If *None*, no binning is applied; the color of each hexagon
              directly corresponds to its count value.
            - If 'log', use a logarithmic scale for the colormap.
              Internally, :math:`log_{10}(i+1)` is used to determine the
              hexagon color. This is equivalent to ``norm=LogNorm()``.
            - If an integer, divide the counts in the specified number
              of bins, and color the hexagons accordingly.
            - If a sequence of values, the values of the lower bound of
              the bins to be used.

        xscale : {'linear', 'log'}, default: 'linear'
            Ignored in mpltern and always linear scales on all three axes.

        yscale : {'linear', 'log'}, default: 'linear'
            Ignored in mpltern and always linear scales on all three axes.

        mincnt : int >= 0, default: *None*
            If not *None*, only display cells with at least *mincnt*
            number of points in the cell.

        marginals : bool, default: *False*
            Ignored in mpltern.

        extent : 6-tuple of float, default: *None*
            The limits of the bins (tmin, tmax, lmin, lmax, rmin, rmax).
            The default is from 0 to *ternary_sum* for all the three axes,
            irrespective of the limits of the axes.
            The order of the two limits for each axis does not matter.
            If the given limits do not form a triangle but, e.g., a hexagon, the
            bins are made in the triangle given by the lower limits, and
            *gridsize* is for this triangle.

        edge_rule : {'cyclic', 'anticyclic'}, default: 'cyclic'
            Rule to assign points exactly on the edge shared by two hexagons,
            which are equally close to both.

            - 'cyclic': From *t* to *l*, from *l* to *r*, and from *r* to *t*
              on the edges between them.
            - 'anticyclic': The opposite directions.

        vertex_rule : {'cyclic', 'anticyclic'}, default: 'cyclic'
            Rule to assign points exactly on the vertex shared by three
            hexagons, which are equally close to all of them. They are assigned
            along the nearest side of the triangle.

            - 'cyclic': From *t* to *l* along the side of *r* = 0, from *l* to
              *r* along that of *t* = 0, and from *r* to *t* along that of
              *l* = 0.
            - 'anticyclic': The opposite directions.

            These are the directions for the vertices closest to the side. They
            alternate from one line of vertices to the next.

            See *center_direction* for points exactly on the center.

        center_direction : {'t', 'l', 'r'}, default: 't'
            Axis along which points exactly on the center, where three hexagons
            meet, are assigned. The hexagon on the line through the center and
            the corner for this axis is selected. Depending on *gridsize*, it is
            on the side of the corner (e.g., 4) or on the opposite side (e.g., 5).
            This matters only if *gridsize* is not a multiple of 3;
            otherwise, the center is inside a hexagon.

        Returns
        -------
        `matplotlib.collections.PolyCollection`
            A `matplotlib.collections.PolyCollection` defining the hexagonal bins.

            - `matplotlib.collections.PolyCollection.get_offsets` contains a Mx2
              array containing the x, y positions of the M hexagon centers.
            - `matplotlib.collections.PolyCollection.get_array` contains the
              values of the M hexagons.

        Other Parameters
        ----------------
        %(cmap_doc)s

        %(norm_doc)s

        %(vmin_vmax_doc)s

        alpha : float between 0 and 1, optional
            The alpha blending value, between 0 (transparent) and 1 (opaque).

        linewidths : float, default: *None*
            If *None*, defaults to 1.0.

        edgecolors : {'face', 'none', *None*} or color, default: 'face'
            The color of the hexagon edges. Possible values are:

            - 'face': Draw the edges in the same color as the fill color.
            - 'none': No edges are drawn. This can sometimes lead to unsightly
              unpainted pixels between the hexagons.
            - *None*: Draw outlines in the default color.
            - An explicit color.

        reduce_C_function : callable, default: `numpy.mean`
            The function to aggregate *C* within the bins. It is ignored if
            *C* is not given. This must have the signature::

                def reduce_C_function(C: array) -> float

            Commonly used functions are:

            - `numpy.mean`: average of the points
            - `numpy.sum`: integral of the point values
            - `numpy.amax`: value taken from the largest point

        data : indexable object, optional
            DATA_PARAMETER_PLACEHOLDER

        **kwargs : `matplotlib.collections.PolyCollection` properties
            All other keyword arguments are passed on to
            `matplotlib.collections.PolyCollection`.

        See Also
        --------
        tribin : 2D histogram triangular bins
        """
        _api.check_in_list(
            ['cyclic', 'anticyclic'], edge_rule=edge_rule)
        _api.check_in_list(
            ['cyclic', 'anticyclic'], vertex_rule=vertex_rule)
        _api.check_in_list(
            ['t', 'l', 'r'], center_direction=center_direction)

        self._process_unit_info(
            [("t", t), ("l", l), ("r", r)], kwargs, convert=False)

        t, l, r, C = cbook.delete_masked_points(t, l, r, C)

        # Count the number of data in each hexagon
        t = np.asarray(t, float)
        l = np.asarray(l, float)
        r = np.asarray(r, float)

        ternary_sum = self.ternary_sum
        t, l, r = normalize_tlr(t, l, r, ternary_sum)

        if extent is None:
            extent = (0.0, ternary_sum) * 3
        # The bins are made in the triangle given by the lower limits.
        tmin, _, lmin, _, rmin, _ = sort_ternary_lim(*extent, ternary_sum)
        tmax, lmax, rmax = calc_triangular_max(tmin, lmin, rmin, ternary_sum)

        # number of hexagons
        n = (gridsize + 1) * (gridsize + 2) // 2

        st, sl, sr, it, il, ir = hexbin_helpers.calc_ternary_indices(
            t, l, r, gridsize, (tmin, tmax, lmin, lmax, rmin, rmax),
            edge_rule, vertex_rule, center_direction)

        # flat indices, plus one so that out-of-range points go to position 0.
        indices = hexbin_helpers.ternary_to_serial(gridsize, it, il, ir) + 1

        if C is None:  # [1:] drops out-of-range points.
            counts = np.bincount(indices, minlength=1 + n)[1:]
            accum = counts.astype(float)
            if mincnt is not None:
                accum[accum < mincnt] = np.nan
        else:
            # store the C values in a list per hexagon index
            Cs = [[] for _ in range(1 + n)]
            for i in range(len(indices)):
                Cs[indices[i]].append(C[i])
            if mincnt is None:
                mincnt = 1
            accum = np.array(
                [reduce_C_function(acc) if len(acc) >= mincnt else np.nan
                 for acc in Cs[1:]],  # [1:] drops out-of-range points.
                float)

        good_idxs = ~np.isnan(accum)

        _ = hexbin_helpers.serial_to_ternary(gridsize, np.arange(n))
        offsets = np.array(_).T.astype(float)

        # remove accumulation bins with no data
        offsets = offsets[good_idxs, :]
        accum = accum[good_idxs]

        # scale into [0, 1]
        offsets /= gridsize

        # scale into the given extent
        offsets_c = 1.0 - offsets
        offsets[..., 0] = offsets_c[..., 0] * tmin + offsets[..., 0] * tmax
        offsets[..., 1] = offsets_c[..., 1] * lmin + offsets[..., 1] * lmax
        offsets[..., 2] = offsets_c[..., 2] * rmin + offsets[..., 2] * rmax

        polygon = [st, sl, sr] * np.array([
            [-1.0 / 3, -1.0 / 3, +2.0 / 3],
            [+1.0 / 3, -2.0 / 3, +1.0 / 3],
            [+2.0 / 3, -1.0 / 3, -1.0 / 3],
            [+1.0 / 3, +1.0 / 3, -2.0 / 3],
            [-1.0 / 3, +2.0 / 3, -1.0 / 3],
            [-2.0 / 3, +1.0 / 3, +1.0 / 3],
        ]) + (tmax, lmin, rmin)

        if linewidths is None:
            linewidths = [1.0]

        polygon = self.transProjection.transform(polygon)
        offsets = self.transProjection.transform(offsets)

        # shift the reference polygon at (tmax, lmin, rmin) to the origin
        polygon -= self.transProjection.transform([(tmax, lmin, rmin)])

        if True:
            # While `offset_transform` is introduced since `matplotlib>=3.6.0`,
            # here an alias `transOffset` is used for backword compatibility.
            # see matplotlib/matplotlib#21965
            collection = mcoll.PolyCollection(
                [polygon],
                edgecolors=edgecolors,
                linewidths=linewidths,
                offsets=offsets,
                transform=mtransforms.AffineDeltaTransform(self.transData),
                transOffset=self.transData,
            )

        # Set normalizer if bins is 'log'
        if bins == 'log':
            if norm is not None:
                _api.warn_external("Only one of 'bins' and 'norm' arguments "
                                   f"can be supplied, ignoring bins={bins}")
            else:
                norm = mcolors.LogNorm(vmin=vmin, vmax=vmax)
                vmin = vmax = None
            bins = None

        # autoscale the norm with current accum values if it hasn't been set
        if norm is not None:
            if norm.vmin is None and norm.vmax is None:
                norm.autoscale(accum)

        if bins is not None:
            if not np.iterable(bins):
                minimum, maximum = min(accum), max(accum)
                bins -= 1  # one less edge than bins
                bins = minimum + (maximum - minimum) * np.arange(bins) / bins
            bins = np.sort(bins)
            accum = bins.searchsorted(accum)

        collection.set_array(accum)
        collection.set_cmap(cmap)
        collection.set_norm(norm)
        collection.set_alpha(alpha)
        collection.update(kwargs)  # matplotlib/matplotlib#22451
        collection._scale_norm(norm, vmin, vmax)

        # add the collection last
        self.add_collection(collection, autolim=False)
        return collection

    @_preprocess_data(replace_names=["t", "l", "r", "C"])
    def tribin(self, t, l, r, C=None, gridsize=100, bins=None,
               xscale='linear', yscale='linear', extent=None,
               cmap=None, norm=None, vmin=None, vmax=None,
               alpha=None, linewidths=None, edgecolors='face',
               reduce_C_function=np.mean, mincnt=None, marginals=False,
               *, edge_rule='away_from_center', vertex_rule='toward_center',
               center_direction='tcorner',
               **kwargs):
        """
        Make a 2D triangular binning plot of points *t*, *l*, *r*.

        If *C* is *None*, the value of the triangle is determined by the number
        of points in the triangle. Otherwise, *C* specifies values at the
        coordinate (t[i], l[i], r[i]).
        For each triangle, these values are reduced using *reduce_C_function*.

        Parameters
        ----------
        t, l, r : array-like
            The data positions. *t*, *l*, and *r* must be of the same length.

        C : array-like, optional
            If given, these values are accumulated in the bins. Otherwise,
            every point has a value of 1. Must be of the same length as *t*,
            *l*, and *r*.

        gridsize : int, default: 100
            Number of triangles in one direction between min and max.
            In mpltern, all the three directions have the same gridsize.

        bins : 'log' or int or sequence, default: None
            Discretization of the hexagon values.

            - If *None*, no binning is applied; the color of each triangle
              directly corresponds to its count value.
            - If 'log', use a logarithmic scale for the colormap.
              Internally, :math:`log_{10}(i+1)` is used to determine the
              triangle color. This is equivalent to ``norm=LogNorm()``.
            - If an integer, divide the counts in the specified number
              of bins, and color the triangles accordingly.
            - If a sequence of values, the values of the lower bound of
              the bins to be used.

        xscale : {'linear', 'log'}, default: 'linear'
            Ignored in mpltern and always linear scales on all three axes.

        yscale : {'linear', 'log'}, default: 'linear'
            Ignored in mpltern and always linear scales on all three axes.

        mincnt : int >= 0, default: *None*
            If not *None*, only display cells with at least *mincnt*
            number of points in the cell.

        marginals : bool, default: *False*
            Ignored in mpltern.

        extent : 6-tuple of float, default: *None*
            The limits of the bins (tmin, tmax, lmin, lmax, rmin, rmax).
            The default is from 0 to *ternary_sum* for all the three axes,
            irrespective of the limits of the axes.
            The order of the two limits for each axis does not matter.
            If the given limits do not form a triangle but, e.g., a hexagon, the
            bins are made in the triangle given by the lower limits, and
            *gridsize* is for this triangle.

        edge_rule : {'away_from_center', 'toward_center', 'away_from_corner', \
'away_from_side', 'upward', 'downward'}, default: 'away_from_center'
            Rule to assign points exactly on grid edges, which are shared by an
            upward triangle, i.e., one oriented like the whole triangle, and a
            downward triangle. All the options are symmetric with respect to the
            three axes.

            - 'away_from_center': Away from the center of the whole triangle. If
              both the triangles are equally far, the downward one is selected.
            - 'toward_center': Toward the center of the whole triangle. If both the
              triangles are equally near, the upward one is selected.
            - 'away_from_corner': Away from the nearest corner of the whole
              triangle. This mostly gives two edges to each upward triangle and
              one edge to each downward triangle.
            - 'away_from_side': Away from the nearest side of the whole triangle.
              This mostly gives one edge to each upward triangle and two edges to
              each downward triangle.
            - 'upward': Always the upward triangle. Bins thus include their lower
              limits but not their upper limits along each axis, like those of
              `numpy.histogram`. This is the behavior before mpltern 1.1.0.
            - 'downward': Always the downward triangle, except on the sides of the
              whole triangle, where there are only upward triangles.

        vertex_rule : {'toward_center', 'away_from_center', 'away_from_corner', \
'away_from_side'}, default: 'toward_center'
            Rule to assign points exactly on grid vertices, which are shared by up
            to six triangles. All the options are symmetric with respect to the
            three axes except at the center.

            - 'toward_center': Toward the center of the whole triangle. If an upward
              and a downward triangle are equally near, the upward one is selected.
            - 'away_from_center': Away from the center of the whole triangle. If an
              upward and a downward triangle are equally far, the downward one is
              selected. In the middle of a side of the whole triangle, two upward
              triangles are equally far, and the downward one between them is
              selected.
            - 'away_from_corner': Away from the nearest corner of the whole
              triangle, or from both if two are equally near. This mostly selects
              upward triangles.
            - 'away_from_side': Away from the nearest side of the whole triangle,
              or from both if two are equally near. This mostly selects downward
              triangles.

            The defaults of *edge_rule* and *vertex_rule* are complementary. If the
            points are on all the vertices and the midpoints of all the edges, they
            are distributed evenly among the triangles.

        center_direction : {'tcorner', 'lcorner', 'rcorner', 'tside', 'lside', \
'rside'}, default: 'tcorner'
            Direction in which points exactly on the center of the whole triangle are
            assigned. There, all the adjacent triangles as well as all the three
            corners and sides are equally near, and hence *vertex_rule* cannot
            select a triangle.
            This matters only if *gridsize* is a multiple of 3.

            - 'tcorner', 'lcorner', 'rcorner': Toward this corner of the whole
              triangle, which selects a downward triangle.
            - 'tside', 'lside', 'rside': Toward this side of the whole triangle,
              i.e., the one opposite to the corner for this axis, which selects an
              upward triangle.

        Returns
        -------
        `matplotlib.collections.PolyCollection`
            A `matplotlib.collections.PolyCollection` defining the triangular bins.

            - `matplotlib.collections.PolyCollection.get_offsets` contains a Mx2
              array containing the x, y positions of the M triangle centers.
            - `matplotlib.collections.PolyCollection.get_array` contains the
              values of the M triangles.

        Other Parameters
        ----------------
        %(cmap_doc)s

        %(norm_doc)s

        %(vmin_vmax_doc)s

        alpha : float between 0 and 1, optional
            The alpha blending value, between 0 (transparent) and 1 (opaque).

        linewidths : float, default: *None*
            If *None*, defaults to 1.0.

        edgecolors : {'face', 'none', *None*} or color, default: 'face'
            The color of the triangle edges. Possible values are:

            - 'face': Draw the edges in the same color as the fill color.
            - 'none': No edges are drawn. This can sometimes lead to unsightly
              unpainted pixels between the triangles.
            - *None*: Draw outlines in the default color.
            - An explicit color.

        reduce_C_function : callable, default: `numpy.mean`
            The function to aggregate *C* within the bins. It is ignored if
            *C* is not given. This must have the signature::

                def reduce_C_function(C: array) -> float

            Commonly used functions are:

            - `numpy.mean`: average of the points
            - `numpy.sum`: integral of the point values
            - `numpy.amax`: value taken from the largest point

        data : indexable object, optional
            DATA_PARAMETER_PLACEHOLDER

        **kwargs : `matplotlib.collections.PolyCollection` properties
            All other keyword arguments are passed on to
            `matplotlib.collections.PolyCollection`.

        See Also
        --------
        hexbin : 2D histogram hexagonal bins
        """
        _api.check_in_list(
            ['away_from_center', 'toward_center', 'away_from_corner',
             'away_from_side', 'upward', 'downward'],
            edge_rule=edge_rule)
        _api.check_in_list(
            ['toward_center', 'away_from_center', 'away_from_corner',
             'away_from_side'],
            vertex_rule=vertex_rule)
        _api.check_in_list(
            ['tcorner', 'lcorner', 'rcorner', 'tside', 'lside', 'rside'],
            center_direction=center_direction)

        self._process_unit_info(
            [("t", t), ("l", l), ("r", r)], kwargs, convert=False)

        t, l, r, C = cbook.delete_masked_points(t, l, r, C)

        # Count the number of data in each triangle
        t = np.asarray(t, float)
        l = np.asarray(l, float)
        r = np.asarray(r, float)

        ternary_sum = self.ternary_sum
        t, l, r = normalize_tlr(t, l, r, ternary_sum)

        if extent is None:
            extent = (0.0, ternary_sum) * 3
        # The bins are made in the triangle given by the lower limits.
        tmin, _, lmin, _, rmin, _ = sort_ternary_lim(*extent, ternary_sum)
        tmax, lmax, rmax = calc_triangular_max(tmin, lmin, rmin, ternary_sum)

        # number of triangles
        n = gridsize ** 2

        st, sl, sr, it, il, ir = tribin_helpers.calc_ternary_indices(
            t, l, r, gridsize, (tmin, tmax, lmin, lmax, rmin, rmax),
            edge_rule, vertex_rule, center_direction)

        # flat indices, plus one so that out-of-range points go to position 0.
        indices = tribin_helpers.ternary_to_serial(gridsize, it, il, ir) + 1

        if C is None:  # [1:] drops out-of-range points.
            counts = np.bincount(indices, minlength=1 + n)[1:]
            accum = counts.astype(float)
            if mincnt is not None:
                accum[accum < mincnt] = np.nan
        else:
            # store the C values in a list per hexagon index
            Cs = [[] for _ in range(1 + n)]
            for i in range(len(indices)):
                Cs[indices[i]].append(C[i])
            if mincnt is None:
                mincnt = 1
            accum = np.array(
                [reduce_C_function(acc) if len(acc) >= mincnt else np.nan
                 for acc in Cs[1:]],  # [1:] drops out-of-range points.
                float)

        good_idxs = ~np.isnan(accum)

        _ = tribin_helpers.serial_to_ternary(gridsize, np.arange(n))
        offsets = np.array(_).T.astype(float)

        # remove accumulation bins with no data
        offsets = offsets[good_idxs, :]
        accum = accum[good_idxs]

        polygons = np.repeat(offsets[:, None, :], 3, axis=1)

        # number of upward triangles that remain after the removal above
        nup = np.count_nonzero(good_idxs[:gridsize * (gridsize + 1) // 2])

        # upward triangles
        polygons[:nup, 0, :] += [1, 0, 0]
        polygons[:nup, 1, :] += [0, 1, 0]
        polygons[:nup, 2, :] += [0, 0, 1]

        # downward triangles
        polygons[nup:, 0, :] += [0, 1, 1]
        polygons[nup:, 1, :] += [1, 0, 1]
        polygons[nup:, 2, :] += [1, 1, 0]

        # scale into [0, 1]
        polygons /= gridsize

        # scale into the given extent
        polygons_c = 1.0 - polygons
        polygons[..., 0] = polygons_c[..., 0] * tmin + polygons[..., 0] * tmax
        polygons[..., 1] = polygons_c[..., 1] * lmin + polygons[..., 1] * lmax
        polygons[..., 2] = polygons_c[..., 2] * rmin + polygons[..., 2] * rmax

        if linewidths is None:
            linewidths = [1.0]

        polygons = polygons.reshape(-1, 3)
        polygons = self.transProjection.transform(polygons)
        polygons = polygons.reshape(-1, 3, 2)

        collection = mcoll.PolyCollection(
            polygons,
            edgecolors=edgecolors,
            linewidths=linewidths,
        )

        # Set normalizer if bins is 'log'
        if bins == 'log':
            if norm is not None:
                _api.warn_external("Only one of 'bins' and 'norm' arguments "
                                   f"can be supplied, ignoring bins={bins}")
            else:
                norm = mcolors.LogNorm(vmin=vmin, vmax=vmax)
                vmin = vmax = None
            bins = None

        # autoscale the norm with current accum values if it hasn't been set
        if norm is not None:
            if norm.vmin is None and norm.vmax is None:
                norm.autoscale(accum)

        if bins is not None:
            if not np.iterable(bins):
                minimum, maximum = min(accum), max(accum)
                bins -= 1  # one less edge than bins
                bins = minimum + (maximum - minimum) * np.arange(bins) / bins
            bins = np.sort(bins)
            accum = bins.searchsorted(accum)

        collection.set_array(accum)
        collection.set_cmap(cmap)
        collection.set_norm(norm)
        collection.set_alpha(alpha)
        collection.update(kwargs)  # matplotlib/matplotlib#22451
        collection._scale_norm(norm, vmin, vmax)

        # add the collection last
        self.add_collection(collection, autolim=False)
        return collection

    arrow = parse_ternary_vector(TernaryAxesBase.arrow)
    quiver = parse_ternary_vector(TernaryAxesBase.quiver)
    barbs = parse_ternary_vector(TernaryAxesBase.barbs)
    fill = parse_ternary_multiple(TernaryAxesBase.fill)
    hist2d = parse_ternary_single(TernaryAxesBase.hist2d)
    tricontour = parse_ternary_single(TernaryAxesBase.tricontour)
    tricontourf = parse_ternary_single(TernaryAxesBase.tricontourf)
    tripcolor = parse_ternary_single(TernaryAxesBase.tripcolor)
    triplot = parse_ternary_single(TernaryAxesBase.triplot)
