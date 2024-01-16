import copy
import itertools
import logging
import logging.config
import multiprocessing
import os

import toml
from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget, QVBoxLayout, QWidget
from PyQt5 import QtGui
import sys

import gui.configs.gui
import gui.configs.logs
import main
from gui import common
from gui import start
from gui import general
from gui import parameters
from gui import run
import main

logging.config.dictConfig(gui.configs.logs.LOGGING_CONFIG)
LOGGER = logging.getLogger(__name__)

SETTINGS_TO_CALL = {
    "QCheckBox": "{key:s}.setChecked({value:1.0f})",
    "QComboBox": "{key:s}.setCurrentText('{value:s}')",
    "QLineEdit": "{key:s}.setText('{value:s}')",
    "QRadioButton": "{key:s}.setChecked({value:1.0f})",
}

SETTINGS_TO_CALL_GET = {
    "QCheckBox": "{key:s}.isChecked()",
    "QComboBox": "{key:s}.currentText()",
    "QLineEdit": "{key:s}.text()",
    "QRadioButton": "{key:s}.isChecked()",
}


def run_main_script(parameter_file: str, paths_file: str):
    """Call the main argparse script (from gui)."""
    parser = main.get_parser()
    args = parser.parse_args(
        [
            "--parameter_file",
            parameter_file,
            "--paths_file",
            paths_file,
        ]
    )
    LOGGER.info(f"Calling main script with arguments: {args}")
    main.main(args, main.VieCompy)


if __name__ == "__main__":

    class Window(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("VieCompy")
            icon = QtGui.QIcon("viecompy/gui/VieCompy_signet.png")
            self.setWindowIcon(icon)
            self.setGeometry(300, 200, 1200, 600)

            # generate tabs
            self.current_gui_settings = copy.deepcopy(gui.configs.gui.GUI_DEFAULTS)
            self.tab_start = start.Main()
            self.tab_general = general.Main(self.write_gui_settings)
            self.tab_param_general = parameters.Main(self.write_gui_settings)
            self.tab_param_datum = parameters.Datum(self.write_gui_settings)

            self.tabs = QTabWidget()
            self.tabs.addTab(self.tab_start, "Start")
            self.tabs.addTab(self.tab_general, "General settings")
            self.tabs.addTab(self.tab_param_general, "Parameterization/General")
            self.tabs.addTab(self.tab_param_datum, "Parameterization/Datum")

            ## connect input of tabs
            ### check if station coordinates are estimated + estimate velocities
            self.tab_param_general.general.rb_ant_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_param_general.general.rb_ant_coords_est.isChecked(),
                    self.tab_param_general.additional.cb_estimate_STAVAR,
                    self.tab_param_general.additional.cb_estimate_AR,
                    self.tab_param_general.additional.cb_estimate_AE,
                    self.tab_param_general.additional.cb_estimate_AN,
                    self.tab_param_general.additional.path_STAVAR,
                    self.tab_param_general.additional.cb_estimate_STAVEL,
                    self.tab_param_general.additional.le_estimate_STAVEL,
                    self.tab_param_general.additional.cb_criteria_for_global_est,
                    self.tab_param_general.additional.label_num_sess,
                    self.tab_param_general.additional.le_num_sess,
                    self.tab_param_general.additional.label_obs_period,
                    self.tab_param_general.additional.le_obs_period,
                )
            )
            self.tab_param_general.additional.cb_estimate_AR.setEnabled(False)
            self.tab_param_general.additional.cb_estimate_AE.setEnabled(False)
            self.tab_param_general.additional.cb_estimate_AN.setEnabled(False)
            self.tab_param_general.additional.path_STAVAR.setEnabled(False)
            self.tab_param_general.additional.le_estimate_STAVEL.setEnabled(False)

            ### check if source coordinates are estimated + estimate velocities
            self.tab_param_general.general.rb_source_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_param_general.general.rb_source_coords_est.isChecked(),
                    self.tab_param_general.additional.cb_estimate_SOUVEL,
                )
            )
            self.tab_param_general.additional.cb_estimate_SOUVEL.setEnabled(False)

            ### check if station coordinates are estimated -> activate TRF parameterization
            self.tab_param_general.general.rb_ant_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_param_general.general.rb_ant_coords_est.isChecked(),
                    self.tab_general.others.cb_catalog,
                    self.tab_param_datum.trf.label_path_datum_stations,
                    self.tab_param_datum.trf.path_datum_stations,
                    self.tab_param_datum.trf.cb_reduce_stations,
                    self.tab_param_datum.trf.cb_additional_breaks,
                    self.tab_param_datum.trf.cb_constant_velocity,
                    self.tab_param_datum.trf.cb_velocity_ties,
                    self.tab_param_datum.constraints.cb_apply_TRF_NNT,
                    self.tab_param_datum.constraints.cb_apply_TRF_NNR,
                    self.tab_param_datum.constraints.cb_apply_TRF_NNS,
                    self.tab_param_datum.constraints.trf_scale_transl,
                    self.tab_param_datum.constraints.trf_scale_rot,
                )
            )

            ### check if source coordinates are estimated -> activate TRF parameterization
            self.tab_param_general.general.rb_source_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_param_general.general.rb_source_coords_est.isChecked(),
                    self.tab_general.others.cb_catalog,
                    self.tab_param_datum.crf.label_path_datum_sources,
                    self.tab_param_datum.crf.path_datum_sources,
                    self.tab_param_datum.crf.cb_reduce_sources,
                    self.tab_param_datum.crf.path_reduced_sources,
                    self.tab_param_datum.crf.cb_fix_sources,
                    self.tab_param_datum.crf.path_fixed_sources,
                    self.tab_param_datum.constraints.cb_apply_CRF_NNR,
                    self.tab_param_datum.constraints.cb_apply_CRF_dz,
                    self.tab_param_datum.constraints.crf_scale_rot,
                )
            )
            self.tab_param_datum.crf.label_path_datum_sources.setEnabled(False)
            self.tab_param_datum.crf.path_datum_sources.setEnabled(False)
            self.tab_param_datum.crf.cb_reduce_sources.setEnabled(False)
            self.tab_param_datum.crf.path_reduced_sources.setEnabled(False)
            self.tab_param_datum.crf.cb_fix_sources.setEnabled(False)
            self.tab_param_datum.crf.path_fixed_sources.setEnabled(False)
            self.tab_param_datum.constraints.cb_apply_CRF_NNR.setEnabled(False)
            self.tab_param_datum.constraints.cb_apply_CRF_dz.setEnabled(False)
            self.tab_param_datum.constraints.crf_scale_rot.setEnabled(False)

            ### check if station or source coordinates are estimated + datum definition
            self.tab_param_general.general.rb_ant_coords_est.toggled.connect(
                lambda: common.disable_on_2buttons_checked_OR(
                    self.tab_param_general.general.rb_ant_coords_est.isChecked(),
                    self.tab_param_general.general.rb_source_coords_est.isChecked(),
                    self.tab_param_datum.constraints.dd_method,
                )
            )

            self.tab_param_general.general.rb_source_coords_est.toggled.connect(
                lambda: common.disable_on_2buttons_checked_OR(
                    self.tab_param_general.general.rb_source_coords_est.isChecked(),
                    self.tab_param_general.general.rb_ant_coords_est.isChecked(),
                    self.tab_param_datum.constraints.dd_method,
                )
            )

            ### check if Checkbox "Use for all EOP" is checked -> use checkbox input from XPO for all EOP
            self.tab_param_general.general.cb_all_eop.toggled.connect(
                lambda: common.combine_radiobuttons_on_check(
                    self.tab_param_general.general.cb_all_eop.isChecked(),
                    [
                        self.tab_param_general.general.rb_xpo_fix,
                        self.tab_param_general.general.rb_xpo_est,
                        self.tab_param_general.general.rb_xpo_red,
                    ],
                    [
                        self.tab_param_general.general.rb_ypo_fix,
                        self.tab_param_general.general.rb_ut1_fix,
                        self.tab_param_general.general.rb_nutdx_fix,
                        self.tab_param_general.general.rb_nutdy_fix,
                    ],
                    [
                        self.tab_param_general.general.rb_ypo_est,
                        self.tab_param_general.general.rb_ut1_est,
                        self.tab_param_general.general.rb_nutdx_est,
                        self.tab_param_general.general.rb_nutdy_est,
                    ],
                    [
                        self.tab_param_general.general.rb_ypo_red,
                        self.tab_param_general.general.rb_ut1_red,
                        self.tab_param_general.general.rb_nutdx_red,
                        self.tab_param_general.general.rb_nutdy_red,
                    ],
                )
            )

            # define layout
            vbox_main = QVBoxLayout()
            vbox_main.addWidget(self.tabs)
            vbox_main.addWidget(run.Run(self.run))

            central_widget = QWidget()
            central_widget.setLayout(vbox_main)

            self.setCentralWidget(central_widget)

            # gui_settings = toml.load(gui.configs.gui.GUI_SETTINGS_FILE)
            gui_settings = {}
            self.load_gui_settings(gui_settings, defaults=gui.configs.gui.GUI_DEFAULTS)
            self.show()

        def load_gui_settings(self, settings: dict, defaults: dict = None):
            if len(settings) == 0:
                LOGGER.debug("Loading default GUI settings")
            else:
                LOGGER.debug("Loading custom GUI settings")

            # make empty settings (if gui settings file not exist) work -> add defaults
            dict_with_defaults = {**defaults, **settings}
            for widget_type, settings_to_call in SETTINGS_TO_CALL.items():
                for k, v in dict_with_defaults[widget_type].items():
                    call = settings_to_call.format(key=k, value=v)
                    try:
                        eval(call)
                    except Exception as e:
                        LOGGER.debug(
                            f"Failing to assign GUI setting {k} on {v} with {call}. "
                            f"Try defaults? {'Yes' if defaults else 'No'}"
                        )
                        if defaults:
                            try:
                                call = settings_to_call.format(
                                    k, defaults[widget_type][k]
                                )
                                eval(call)
                            except Exception as e:
                                LOGGER.warning(f"Failing to assign defaults!")

        def get_errors(self) -> list:
            errors = []
            for tab_ind in range(self.tabs.count()):
                if hasattr(self.tabs.widget(0), "check"):
                    errors.append(self.tabs.widget(tab_ind).check())
            errors_flat = list(itertools.chain.from_iterable(errors))
            return errors_flat

        def run(self):
            # perform checks
            LOGGER.info("Start checking GUI settings")
            errors = self.get_errors()
            LOGGER.info(f"Checks finished: {len(errors)} errors")
            if errors:
                for ind, e in enumerate(errors):
                    LOGGER.error(f"{ind + 1}: {e}")
                LOGGER.info("Returning from run since errors found")
                return

            # transform gui input to parameter
            params: dict = run.gui_to_parameters(self)
            autosave_params_file = os.path.join(
                gui.configs.gui.AUTOSAVE_FOLDER, run.filename_autosave()
            )
            common.write_to_toml(autosave_params_file, params)
            LOGGER.info(f"Auto-saved '{autosave_params_file}'")

            paths: dict = run.gui_to_paths(self)
            autosave_paths_file = os.path.join(
                gui.configs.gui.AUTOSAVE_FOLDER, run.filename_autosave("pathsGS")
            )
            common.write_to_toml(autosave_paths_file, paths)
            LOGGER.info(f"Auto-saved '{autosave_paths_file}'")

            multiprocessing.Process(
                target=run_main_script, args=(autosave_params_file, autosave_paths_file)
            ).start()

        def write_gui_settings(self):
            for widget_type, vals in self.current_gui_settings.items():
                for widget_name, current_val in vals.items():
                    call = SETTINGS_TO_CALL_GET[widget_type].format(key=widget_name)
                    self.current_gui_settings[widget_type][widget_name] = eval(call)
            with open(gui.configs.gui.GUI_SETTINGS_FILE, "w") as f:
                toml.dump(self.current_gui_settings, f)

    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
