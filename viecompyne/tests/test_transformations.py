import math

import pytest

from viecompyne.FUNCTIONS import transform


def test_deg2rad():
    got = transform.deg2rad(5, 10, 3)
    assert got == (5 + 10 / 60 + 3 / 60 / 60) * math.pi / 180


# Todo: Wrong types should actually raise a proper error
@pytest.mark.xfail
def test_deg2rad_wrong_input_types():
    with pytest.raises(AttributeError):
        transform.deg2rad("foo", "bar", [])
