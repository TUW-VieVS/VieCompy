from datetime import datetime
from typing import Callable

from PyQt5.QtWidgets import QPushButton
from . import common
from .configs.gui import GUI_TO_PARAMS
from .configs.gui import GUI_TO_PATHS


class Run(QPushButton):
    def __init__(self, run_callback: Callable):
        super().__init__("Run")
        self.pressed.connect(run_callback)


def gui_to_parameters(self) -> dict:
    """Create dict of parameterGS.txt file (that is needed for main run script)."""
    params = {}

    # add constants
    params.update(GUI_TO_PARAMS["constants"])

    # check estimation - reduction - fix
    for param_name, rb_fix, rb_est, rb_red in GUI_TO_PARAMS["fix_est_red"]:
        params[param_name] = common.radiobuttons_to_fix_est_red(
            None if not rb_fix else eval(f"self.{rb_fix}"),
            None if not rb_est else eval(f"self.{rb_est}"),
            None if not rb_red else eval(f"self.{rb_red}"),
        )

    # check soft constraints
    for param_name, checkbox_field, lineedit_field in GUI_TO_PARAMS["soft_constraints"]:
        rel_abs = "_rel" if "rel" in param_name else "_abs"
        p = param_name.split("cons_")[1].split(rel_abs, 1)[0]
        if p in params and params[p] != 0:  # check is parameter is not fixed
            if eval(f"self.{checkbox_field}").isChecked():
                params[param_name] = float(eval(f"self.{lineedit_field}").text())
    del rel_abs
    # others
    for param_name, checkbox_field in GUI_TO_PARAMS["checkboxes"]:
        val = eval(f"self.{checkbox_field}").isChecked()
        if param_name in [
            "STAAR",
            "STAAE",
            "STAAN",
            "VELXYZ",
            "STA_additional_breaks",
            "STA_velcons",
            "STA_velties",
            "cons_datum_TRF_NNT",
            "cons_datum_TRF_NNR",
            "cons_datum_TRF_NNS",
        ]:
            if not params["STAXYZ"]:
                val = False
        if param_name in ["VELRADE", "cons_datum_CRF_NNR", "cons_datum_CRF_dz"]:
            if not params["SOURADE"]:
                val = False
        params[param_name] = int(val)

    for param_name, dropdown_field in GUI_TO_PARAMS["dropdowns"]:
        val: str = eval(f"self.{dropdown_field}").currentText()
        params[param_name] = val

    for param_name, checkbox_field, lineedit_field in GUI_TO_PARAMS[
        "checkbox_lineedits"
    ]:
        if param_name == "STA_criteria_global_est" and not params["STAXYZ"]:
            val = [0, 0]
        elif eval(f"self.{checkbox_field}").isChecked():
            if isinstance(lineedit_field, list):
                val = []
                for lef in lineedit_field:
                    val.append(float(eval(f"self.{lef}").text()))
            else:
                val = float(eval(f"self.{lineedit_field}").text())
        elif param_name == "maxRMS":
            val = 9e99
        elif param_name == "STA_criteria_global_est":
            val = [0, 0]
        else:
            val = 0
        params[param_name] = val

    for param_name, checkbox_field, dropdown_field in GUI_TO_PARAMS[
        "checkbox_dropdown"
    ]:
        field: str = eval(f"self.{dropdown_field}").currentText()
        if eval(f"self.{checkbox_field}").isChecked():
            params[param_name] = field

    for param_name, dropdown_field, lineedit_field in GUI_TO_PARAMS[
        "dropdown_lineedits"
    ]:
        field: str = eval(f"self.{dropdown_field}").currentText()
        if field != "Helmert Rendering":
            val = float(eval(f"self.{lineedit_field}").text())
            params[param_name] = val
        else:
            params[param_name] = 0
    return params


def gui_to_paths(self) -> dict:
    """Returns path information to be written to pathGS file."""
    paths = {}
    for param_name, value in GUI_TO_PATHS["constants"]:
        paths[param_name] = value
    for param_name, edit_field in GUI_TO_PATHS["lineedits"]:
        paths[param_name] = eval(f"self.{edit_field}").text()

    return paths


def filename_autosave(subname="parameterGS") -> str:
    """Return filename for autosave parameterGS.txt file."""
    now = datetime.now()
    return f"autosave_{subname}_{now.strftime('%Y%m%d%H%M%S')}.toml"
