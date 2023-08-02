import pathlib
import pickle
import pytest

from viecompyne.FUNCTIONS import adaptNEQ
from viecompyne.FUNCTIONS import SINEX2Session

TEST_FILES_PATH = pathlib.Path("viecompyne/tests/test_files")


@pytest.mark.xfail
def test_reduceNEQ():
    def _load_pickle(f: str):
        with open(str(f), "rb") as pickle_file:
            content = pickle.load(pickle_file)
        return content

    glob_N = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "glob_N.pickle")
    glob_b = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "glob_b.pickle")
    # GLOB_sessions = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "GLOB_sessions.pickle")

    index_est = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "index_est.pickle")
    index_red = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "index_red.pickle")
    index_fix = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "index_fix.pickle")
    ParamGS = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "ParamGS.pickle")

    GLOB_info = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "GLOB_info.pickle")
    list_of_sinex_files = _load_pickle(
        TEST_FILES_PATH / "adapt_neq" / "list_of_sinex_files.pickle"
    )
    PathGS = _load_pickle(TEST_FILES_PATH / "adapt_neq" / "PathGS.pickle")
    PathGS["in"] = pathlib.Path("viecompyne") / "tests" / "test_files" / "SINEX"
    GLOB_sessions = SINEX2Session.SINEX2Session(
        list_of_sinex_files=list_of_sinex_files,
        ParamGS=ParamGS,
        PathGS=PathGS,
        GLOB_info=GLOB_info,
    )
    (
        N_red,
        b_red,
        lTPl_red,
        GLOB_sessions,
        number_estimated,
        number_reduced,
        number_fixed,
    ) = adaptNEQ.reduceNEQ(
        glob_N=glob_N,
        glob_b=glob_b,
        GLOB_sessions=GLOB_sessions,
        index_est=index_est,
        index_red=index_red,
        index_fix=index_fix,
        ParamGS=ParamGS,
    )
