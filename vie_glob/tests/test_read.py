import pathlib

import numpy as np
import scipy.io

from vie_glob.FUNCTIONS import read


TEST_FILES_PATH = pathlib.Path("vie_glob/tests/test_files")


def test_read_sinex():
    snx_filename = "21FEB10XA_vie2023a.snx"
    snx = read.readSNX(TEST_FILES_PATH, snx_filename)
    assert isinstance(snx, read.SINEX)
    N = np.array(snx.NormalEquationMatrix)

    mat_file = TEST_FILES_PATH / "N_21FEB10XA.mat"
    N_from_mat = scipy.io.loadmat(mat_file)["N"]
    assert np.allclose(N, N_from_mat, rtol=1e-6, atol=1)
