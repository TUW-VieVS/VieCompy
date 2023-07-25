import os
import pathlib
import pickle
import timeit

import numpy as np
import scipy.io

from viecompyne.FUNCTIONS import read


TEST_FILES_PATH = pathlib.Path("viecompyne/tests/test_files")


def test_read_sinex():
    snx_filename = "21FEB10XA_vie2023a.snx"
    snx = read.readSNX(TEST_FILES_PATH, snx_filename)
    assert isinstance(snx, read.SINEX)
    N = np.array(snx.NormalEquationMatrix)

    mat_file = TEST_FILES_PATH / "N_21FEB10XA.mat"
    N_from_mat = scipy.io.loadmat(mat_file)["N"]
    assert np.allclose(N, N_from_mat, rtol=1e-6, atol=1)


def test_read_several_files():
    """Idea: Speed-up reading of sinex files"""
    # For the record:
    #  * Initial version (sequential)
    #    31.5s (26 files; read.readSNX() for 26 files)
    #  * Using ProcessPoolExecutor
    #    18.7s
    #  * Using ThreadPoolExecutor
    #    27.1s
    filepath = TEST_FILES_PATH / "SINEX"
    files = next(os.walk(filepath))[2]
    files = files[:4]  # spped-up actual tests

    t0 = timeit.default_timer()
    snx_process = read.readSNX_parallel(filepath, files)
    time_elapsed_processpool = timeit.default_timer() - t0

    t0 = timeit.default_timer()
    snx = [read.readSNX(filepath, f) for f in files]
    time_elapsed_initial = timeit.default_timer() - t0

    filenames_old = [f.filename for f in snx]
    filenames_parallel = [f.filename for f in snx_process]
    assert filenames_old == filenames_parallel


def test_read_crf():
    # ICRF3, ICRF3, ICRF3 defining, IVS (not in ICRF3)
    sources = ["2357-326", "2358+406", "2250+190", "2357+811"]
    crf = read.readCRF(TEST_FILES_PATH / "crf", "icrf3sx", sources)

    expected = {
        "2357-326": {
            "ref_frame": "icrf3sx",
            "start_epoch": 52306.7,
            "end_epoch": 57776.0,
            "epoch": 2000,
            "ICRF_designation": "J000020.3-322101",
            "defining_source": 0,
            "mean_epoch": 56559.8,
        },
        "2358+406": {
            "ref_frame": "icrf3sx",
            "start_epoch": 50242.8,
            "end_epoch": 57809.9,
            "epoch": 2000,
            "ICRF_designation": "J000053.0+405401",
            "defining_source": 0,
            "mean_epoch": 56460.2,
        },
        "2250+190": {
            "ref_frame": "icrf3sx",
            "start_epoch": 50085.5,
            "end_epoch": 58205.8,
            "epoch": 2000,
            "ICRF_designation": "J225307.3+194234",
            "defining_source": 1,
            "mean_epoch": 55127.7,
        },
        "2357+811": {
            "ref_frame": "IVS_SrcNamesTable",
            "start_epoch": 0,
            "end_epoch": 99999,
            "epoch": 0,
            "ICRF_designation": "J000024.5+812348",
            "mean_epoch": 0,
        },
    }
    expected_rightas = (
        2
        * np.pi
        / 24
        * np.array(
            [
                20.39997606 / 60 / 60,
                53.08106320 / 60 / 60,
                22 + 53 / 60 + 7.36916889 / 60 / 60,
                24.58 / 60 / 60,
            ]
        )
    )
    expected_declinations = (
        np.pi
        / 180
        * np.array(
            [
                -1 * (32 + 21 / 60 + 1.2337415 / 60 / 60),
                (40 + 54 / 60 + 1.8096518 / 60 / 60),
                19 + 42 / 60 + 34.6286731 / 60 / 60,
                81 + 23 / 60 + 48.8 / 60 / 60,
            ]
        )
    )
    for ind, s in enumerate(sources):
        np.testing.assert_array_equal(
            crf[s]["x0"]["RS_RA"].values, expected_rightas[ind]
        )
        np.testing.assert_array_equal(
            crf[s]["x0"]["RS_DE"].values, expected_declinations[ind]
        )
        for key in expected[s]:
            assert crf[s][key] == expected[s][key]


def test_read_crf_all():
    crf = read.readCRF(TEST_FILES_PATH / "crf", "icrf3sx", None)
    assert len(crf.keys()) == 7056
    pickled_crf = TEST_FILES_PATH / "crf" / "crf.pickle"
    if not pickled_crf.exists():
        with open(pickled_crf, "wb") as f:
            pickle.dump(crf, f)
