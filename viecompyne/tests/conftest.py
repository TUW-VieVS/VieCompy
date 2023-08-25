import pathlib
import pytest

from viecompyne.FUNCTIONS import read

TEST_FILES_PATH = pathlib.Path("viecompyne/tests/test_files")


@pytest.fixture
def icrf3sx():
    return read.readCRF(TEST_FILES_PATH / "crf", "icrf3sx", source_in_SNX_IERS=None)
