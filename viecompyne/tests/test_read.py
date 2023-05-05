import os
import pathlib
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
