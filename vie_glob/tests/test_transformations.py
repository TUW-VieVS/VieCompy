import math

import pytest

from vie_glob import transformations


def test_deg2rad():
    got = transformations.deg2rad(5, 10, 3)
    assert got == (5 + 10 / 60 + 3 / 60 / 60) * math.pi / 180


# Todo: Wrong types should actually raise a proper error
@pytest.mark.xfail
def test_deg2rad_wrong_input_types():
    with pytest.raises(AttributeError):
        transformations.deg2rad("foo", "bar", [])
