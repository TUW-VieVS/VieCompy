import pathlib
import pickle

import numpy as np
import pytest
import scipy.io

from viecompyne.FUNCTIONS import applyCONS
from viecompyne.FUNCTIONS import getGSParam
from viecompyne.FUNCTIONS import read


TEST_FILES_PATH = pathlib.Path("viecompyne/tests/test_files")


@pytest.mark.parametrize(
    "value,unit_in,unit_out,exp_value_out",
    (
        [3, "cm", "m", 0.03],
        [3, "mas", "ms", 3 / 15],
        [3, "mas", "rad", 3 / 1000 / 60 / 60 * np.pi / 180],
    ),
)
def test_change_unit(value, unit_in, unit_out, exp_value_out):
    assert applyCONS.changeCONSUnit(value, unit_in, unit_out) == exp_value_out


@pytest.mark.parametrize(
    "unit_in,unit_out",
    [
        ("cm", "km"),
        ("km", "cm"),
    ],
)
def test_change_unit_raise(unit_in, unit_out):
    with pytest.raises(NotImplementedError):
        applyCONS.changeCONSUnit(5.5, unit_in, unit_out)


def test_change_unit_equal():
    assert applyCONS.changeCONSUnit(1.23456, "cm", "cm") == 1.23456


# WIP, not working yet
def test_apply_soft():
    def _load_pickle(f: str):
        with open(f, "rb") as pickle_file:
            content = pickle.load(pickle_file)
        return content

    glob_N = _load_pickle(TEST_FILES_PATH / "apply_soft" / "glob_N.pickle")
    glob_b = _load_pickle(TEST_FILES_PATH / "apply_soft" / "glob_b.pickle")
    ParamGS = _load_pickle(TEST_FILES_PATH / "apply_soft" / "ParamGS.pickle")
    GLOB_info = _load_pickle(TEST_FILES_PATH / "apply_soft" / "GLOB_info.pickle")
    out_N, out_b, applied_cons, num_cons_soft = applyCONS.applySOFT(
        glob_N, glob_b, ParamGS, GLOB_info
    )

    expected_keys = [
        "17DEC01XB",
        "17DEC02XB",
        "17DEC03XB",
        "17DEC04XB",
        "17DEC05XB",
        "17DEC06XB",
        "17DEC07XB",
        "17DEC08XB",
        "17DEC09XB",
        "17DEC10XB",
        "17DEC11XB",
        "17DEC12XB",
        "17NOV28XB",
        "17NOV29XB",
        "17NOV30XB",
    ]
    expected_applied_cons = {
        "YPO": {"rel": "10 mas"},
        "XPO": {"rel": "10 mas"},
        "TROTOT": {"rel": "1.5 cm"},
        "NUT_Y": {"rel": "0.0001 mas"},
        "TGNTOT": {"rel": "0.05 cm"},
        "TGETOT": {"rel": "0.05 cm"},
        "UT": {"rel": "10 mas"},
        "NUT_X": {"rel": "0.0001 mas"},
    }

    assert list(out_N.keys()) == expected_keys
    assert out_N["17DEC01XB"].shape == (1130, 1130)

    assert list(out_b.keys()) == expected_keys
    assert out_b["17DEC01XB"].shape == (1130,)

    assert applied_cons == expected_applied_cons

    assert num_cons_soft == 12973
