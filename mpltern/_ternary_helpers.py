"""Helper functions for ternary coordinates."""


def sort_ternary_lim(tmin, tmax, lmin, lmax, rmin, rmax, ternary_sum):
    """Sort the two limits for each axis.

    The order is ascending for positive *ternary_sum* and descending for negative
    *ternary_sum*, e.g., (0, 1) and (0, -1) for the whole triangle.
    """
    reverse = ternary_sum < 0.0
    tmin, tmax = sorted((tmin, tmax), reverse=reverse)
    lmin, lmax = sorted((lmin, lmax), reverse=reverse)
    rmin, rmax = sorted((rmin, rmax), reverse=reverse)
    return tmin, tmax, lmin, lmax, rmin, rmax


def calc_triangular_max(tmin, lmin, rmin, ternary_sum):
    """Calculate the upper limits of the triangle given by the lower limits.

    Parameters
    ----------
    tmin, lmin, rmin : float
        Lower limits. If *ternary_sum* is negative, they are the limits closer
        to zero, e.g., 0 for the whole triangle.
    ternary_sum : float
        Sum of the ternary coordinates.

    Returns
    -------
    tmax, lmax, rmax : float
        Upper limits.
    """
    tmax = ternary_sum - lmin - rmin
    lmax = ternary_sum - rmin - tmin
    rmax = ternary_sum - tmin - lmin
    return tmax, lmax, rmax


def normalize_tlr(t, l, r, ternary_sum):
    """Normalize ternary values without modifying the input.

    This is used only in `hexbin` and `tribin` because in these methods ternary
    values must be analyzed inside.
    In the other methods ternary values are normalized in parsers beforehand.
    """
    scale = ternary_sum / (t + l + r)
    return t * scale, l * scale, r * scale
