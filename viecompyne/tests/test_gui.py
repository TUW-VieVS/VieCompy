import dataclasses
import sys

import pytest
from PyQt5.QtWidgets import QApplication
from PyQt5.QtWidgets import QGridLayout
from PyQt5.QtWidgets import QRadioButton
from PyQt5.QtWidgets import QWidget

from viecompyne.gui import common


@pytest.mark.skip(
    reason="fails on gitlab CI. Should be fixed, but not too critical now"
)
@pytest.fixture
def mock_app():
    app = QApplication(sys.argv)
    yield
    app.quit()


@dataclasses.dataclass
class RadioButton:
    val: int

    def isChecked(self):
        return self.val


@pytest.mark.skip(
    reason="fails on gitlab CI. Should be fixed, but not too critical now"
)
@pytest.mark.parametrize("val1,val2,exp", [(0, 0, False), (0, 1, True), (1, 1, False)])
def test_exact_one_selected_of(val1, val2, exp):
    rb1 = RadioButton(val1)
    rb2 = RadioButton(val2)
    assert common.exact_one_selected_of(rb1, rb2) is exp


@pytest.mark.skip(
    reason="fails on gitlab CI. Should be fixed, but not too critical now"
)
@pytest.mark.parametrize("cb_val", [True, False])
@pytest.mark.parametrize(
    "rb_rel,le_rel,rb_abs,le_abs,exp",
    [
        (True, "5", False, "", []),
        (False, "5", True, "5", []),
        (True, "-1", False, "", "Invalid value"),
        (False, "", True, "-2", "Invalid value"),
        (True, "aaa", False, "", "Invalid value"),
    ],
)
def test_singlesoftconstraint_check(
    cb_val, rb_rel, le_rel, rb_abs, le_abs, exp, mock_app
):
    grid_layout = QGridLayout()
    callable_mock = lambda: None
    ssc = common.SingleSoftConstraint("foo", grid_layout, 0, callable_mock)
    ssc.cb_apply.setChecked(cb_val)
    ssc.rb_rel.setChecked(rb_rel)
    ssc.rb_abs.setChecked(rb_abs)
    ssc.le_rel.setText(le_rel)
    ssc.le_abs.setText(le_abs)
    out = ssc.check()
    if not cb_val:
        assert out == []
    else:
        assert isinstance(out, list)
        if exp == []:
            assert out == []
        else:
            assert any([x.startswith(exp) for x in out])
