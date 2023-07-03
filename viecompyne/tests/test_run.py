from unittest.mock import MagicMock
from viecompyne.gui import run


def test_gui_to_parameters():
    self = MagicMock()
    self.tab_param.general.rb_grad_red.isChecked.return_value = True
    self.tab_param.general.rb_ant_vel_fix.isChecked.return_value = False
    self.tab_param.general.rb_ant_vel_est.isChecked.return_value = True

    # soft constraints
    # checkbox yes, relative
    self.tab_param.soft.trop.cb_apply.isChecked.return_value = True
    self.tab_param.soft.trop.rb_rel.isChecked.return_value = True
    self.tab_param.soft.trop.le_rel.text.return_value = "1.234"
    self.tab_param.soft.trop.rb_abs.isChecked.return_value = False

    # checkbox yes, absolute
    self.tab_param.soft.grad_e.cb_apply.isChecked.return_value = True
    self.tab_param.soft.grad_e.rb_rel.isChecked.return_value = False
    self.tab_param.soft.grad_e.rb_abs.isChecked.return_value = True
    self.tab_param.soft.grad_e.le_abs.text.return_value = "9.876"

    # checkbox no, relative
    self.tab_param.soft.grad_n.cb_apply.isChecked.return_value = False
    self.tab_param.soft.grad_n.rb_rel.isChecked.return_value = True
    self.tab_param.soft.grad_n.le_rel.text.return_value = "1.234"
    self.tab_param.soft.grad_n.rb_abs.isChecked.return_value = False

    # checkboxes
    self.tab_datum.constraints.apply_mc.isChecked.return_value = False
    self.tab_input.others.bws.isChecked.return_value = True

    # dropdown
    self.tab_datum.constraints.method.currentText.return_value = "None"

    params = run.gui_to_parameters(self)
    assert isinstance(params, dict)

    assert params["PWCK"] == 2  # one example of the constants
    assert params["TGNTOT"] == 2  # one example of the fix/est/red
    assert params["VELX"] == 1

    # soft constraints
    assert params["cons_TROTOT_rel_cm"] == "1.234"
    assert "cons_TROTOT_abs_cm" not in params

    assert "cons_TGETOT_rel_cm" not in "1.234"
    assert params["cons_TGETOT_abs_cm"] == "9.876"

    assert "cons_TGNTOT_rel_cm" not in params
    assert "cons_TGNTOT_abs_cm" not in params

    # checkboxes
    assert params["cons_datum_apply_MC"] == 0
    assert params["est_BWS"] == 1

    # dropdowns
    assert params["cons_datum_method"] == "None"


def test_gui_to_paths():
    self = MagicMock()
    self.tab_input.input.path_sinex.edit.text.return_value = "sinex/path"

    paths = run.gui_to_paths(self)
    assert isinstance(paths, dict)

    assert paths["out"] == "CONT17XB"
    assert paths["in"] == "sinex/path"
