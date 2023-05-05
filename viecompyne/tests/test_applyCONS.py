import pathlib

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
@pytest.mark.xfail
def test_apply_soft():
    params = getGSParam.getGSparameter(TEST_FILES_PATH / "parameterGS.txt")
    path_params = getGSParam.getGSpath(TEST_FILES_PATH / "pathGS.txt")
    global_parameters = read.readGSParam(params, path_params)
    N = scipy.io.loadmat(TEST_FILES_PATH / "N_21FEB10XA.mat")["N"]
    N_per_session = {
        "21FEB10XA": N,
    }
    b_per_session = {"21FEB10XA": np.ones(N.shape[0])}
    got = applyCONS.applySOFT(N_per_session, b_per_session, params, global_parameters)
