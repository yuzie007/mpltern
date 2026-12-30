import numpy as np
import pytest

from mpltern._ternary_helpers import normalize_tlr


@pytest.mark.parametrize("ternary_sum", [1.0, 100.0, -1.0])
def test_normalize_tlr(ternary_sum):
    """Test if the values are normalized without modifying the input."""
    tlr = np.array([[1.0, 2.0], [1.0, 3.0], [2.0, 5.0]])
    tlr_ref = tlr.copy()
    normalized = normalize_tlr(*tlr, ternary_sum)
    expected = np.array([[0.25, 0.2], [0.25, 0.3], [0.5, 0.5]]) * ternary_sum
    np.testing.assert_allclose(normalized, expected)
    np.testing.assert_array_equal(tlr, tlr_ref)
