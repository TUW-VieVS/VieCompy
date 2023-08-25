import pathlib
import pickle
import pytest
import time

from viecompyne.FUNCTIONS import adaptNEQ
from viecompyne.FUNCTIONS import SINEX2Session

TEST_FILES_PATH = pathlib.Path("viecompyne/tests/test_files")


def test_reduceNEQ(mocker, icrf3sx):
    """Runtime of reduceNEQ (15 sessions)
    1) Original (sequential): 23.3s
    2) Original (parallel): 19.8
    3) Remove one filter (sequential): 18.2
    4) Use stored filtered N: 17.3
    5) Parallel with all above: 20s (strange that there is no improvement, maybe overhead of process is
       more time-consuming than the improvements)
    """
    mocker.patch("viecompyne.FUNCTIONS.read.readCRF", return_value=icrf3sx)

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
        GLOB_sessions=[],
        list_of_sinex_files=list_of_sinex_files,
        ParamGS=ParamGS,
        PathGS=PathGS,
        GLOB_info=GLOB_info,
    )

    # import cProfile
    # import pstats
    start_time = time.time()
    # with cProfile.Profile() as pr:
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
    # ps = pstats.Stats(pr).sort_stats(pstats.SortKey.CUMULATIVE).print_stats(20)
    # pr.print_stats(20)
    print(f"time elapsed for reduceNEQ: {time.time()-start_time}")
    assert number_estimated == 224
    assert number_reduced == 13663
    assert number_fixed == 0
    assert len(N_red) == 15
    assert len(b_red) == 15
    assert len(lTPl_red) == 15
    assert lTPl_red["17DEC01XB"] == pytest.approx(18413.35718634166)
