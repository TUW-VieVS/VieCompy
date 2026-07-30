import copy
import itertools
import logging
import logging.config
import multiprocessing
import os

import toml
from PyQt5.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget
from PyQt5 import QtGui, QtCore, QtWidgets
import sys

import gui.configs.gui
import gui.configs.logs
from gui import common
from gui import tab_start
from gui import tab_general
from gui import tab_estimation
from gui import tab_trfcrf_datum
from gui import tab_combination
from gui import run
import main
from FUNCTIONS import common as com

logging.config.fileConfig(
    os.path.join("viecompy", "logging.conf"), disable_existing_loggers=False
)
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
    main.main(args, com.VieCompy)


if __name__ == "__main__":

    class Window(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("VieCompy")
            icon = QtGui.QIcon("viecompy/gui/VieCompy_signet.png")
            self.setWindowIcon(icon)
            # self.setGeometry(300, 200, 1200, 600)

            # generate tabs
            self.current_gui_settings = copy.deepcopy(gui.configs.gui.GUI_DEFAULTS)
            self.tab_start = tab_start.Main()
            self.tab_general = tab_general.Main(self.write_gui_settings)
            self.tab_estimation = tab_estimation.Main(self.write_gui_settings)
            self.tab_trfcrf_datum = tab_trfcrf_datum.Main(self.write_gui_settings)
            self.tab_combination = tab_combination.Main(self.write_gui_settings)

            self.tabs = QTabWidget()
            self.tabs.addTab(self.tab_start, "Start")
            self.tabs.addTab(self.tab_general, "General")
            self.tabs.addTab(self.tab_estimation, "Estimation")
            self.tabs.addTab(self.tab_trfcrf_datum, "TRF/CRF && Datum")
            # self.tabs.addTab(self.tab_combination, "Combination")

            ## connect input of tabs
            ### check if more than one technique selected to enable introduction of ties
            # self.tab_general.input.cb_VLBI.toggled.connect(
            #     lambda: common.disable_on_2buttons_checked_AND(
            #         self.tab_general.input.cb_VLBI.isChecked(),
            #         self.tab_general.input.cb_SLR.isChecked(),
            #         self.tab_combination.ties.cb_local_ties,
            #         self.tab_combination.ties.path_local_ties,
            #         # self.tab_combination.ties.cb_global_ties,
            #     )
            # )
            # self.tab_combination.ties.cb_local_ties.setEnabled(False)
            # self.tab_combination.ties.path_local_ties.setEnabled(False)
            # self.tab_combination.ties.cb_global_ties.setEnabled(False)

            # self.tab_general.input.cb_SLR.toggled.connect(
            #     lambda: common.disable_on_2buttons_checked_AND(
            #         self.tab_general.input.cb_VLBI.isChecked(),
            #         self.tab_general.input.cb_SLR.isChecked(),
            #         self.tab_combination.ties.cb_local_ties,
            #         self.tab_combination.ties.path_local_ties,
            #         # self.tab_combination.ties.cb_global_ties,
            #     )
            # )
            # self.tab_combination.ties.cb_local_ties.setEnabled(False)
            # self.tab_combination.ties.path_local_ties.setEnabled(False)
            # self.tab_combination.ties.cb_global_ties.setEnabled(False)

            ### check if single-session solution is checked and disable global features
            self.tab_general.others.cb_sss.toggled.connect(
                lambda: common.disable_on_button_checked(
                    not self.tab_general.others.cb_sss.isChecked(),
                    self.tab_general.others.cb_max_variance,
                    self.tab_general.others.cb_catalog,
                    self.tab_general.others.cb_plot,
                    self.tab_estimation.additional.cb_fix_EOP,
                    self.tab_estimation.additional.cb_criteria_for_global_est,
                    self.tab_estimation.additional.label_num_sess,
                    self.tab_estimation.additional.le_num_sess,
                    self.tab_estimation.additional.label_obs_period,
                    self.tab_estimation.additional.le_obs_period,
                    self.tab_estimation.additional.cb_estimate_STAVAR,
                    self.tab_estimation.additional.cb_estimate_AR,
                    self.tab_estimation.additional.cb_estimate_AE,
                    self.tab_estimation.additional.cb_estimate_AN,
                    self.tab_estimation.additional.path_STAVAR,
                    self.tab_estimation.additional.cb_estimate_STAVEL,
                    self.tab_estimation.additional.le_estimate_STAVEL,
                    self.tab_estimation.additional.cb_ntsl_reverse,
                    self.tab_trfcrf_datum.trf.label_path_datum_stations,
                    self.tab_trfcrf_datum.trf.path_datum_stations,
                    self.tab_trfcrf_datum.trf.cb_station_reduce_selection,
                    self.tab_trfcrf_datum.trf.cb_additional_breaks,
                    self.tab_trfcrf_datum.trf.cb_velocity_ties,
                    self.tab_trfcrf_datum.trf.cb_constant_velocity,
                    self.tab_trfcrf_datum.crf.cb_source_reduce_selection,
                    self.tab_trfcrf_datum.crf.cb_source_fix_selection,
                    # self.tab_combination.ties.label_ties,
                )
            )
            self.tab_general.others.cb_sss.toggled.connect(
                lambda: common.display_if_checked(
                    self.tab_general.others.cb_sss.isChecked(),
                    self.tab_estimation.general.sss_globalest_warning,
                )
            )
            self.tab_general.others.cb_sss.toggled.connect(
                lambda: common.display_if_checked(
                    self.tab_general.others.cb_sss.isChecked(),
                    self.tab_estimation.add_vlbi2sat.sss_globalest_warning,
                )
            )
            self.tab_general.others.cb_sss.toggled.connect(self.set_sss_estimation_mode)

            ### check if estimates from VLBI observations to satellite are handled separately
            self.tab_general.advancedsettings.advanced_vlbi2satellite.cobo_vlbi2sat_estmode.currentIndexChanged.connect(
                lambda: common.toggle_label_le_visibility(
                    self.tab_general.advancedsettings.advanced_vlbi2satellite.cobo_vlbi2sat_estmode,
                    ["separate"],
                    self.tab_trfcrf_datum.constraints.label_TRF_advancedV2S,
                    self.tab_trfcrf_datum.constraints.cb_apply_TRF_advancedV2S_NNT,
                    self.tab_trfcrf_datum.constraints.cb_apply_TRF_advancedV2S_NNR,
                    self.tab_trfcrf_datum.constraints.cb_apply_TRF_advancedV2S_NNS,
                )
            )

            ### check if station coordinates are estimated + estimate velocities
            self.tab_estimation.general.rb_ant_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_estimation.general.rb_ant_coords_est.isChecked(),
                    self.tab_general.others.cb_catalog,
                    self.tab_trfcrf_datum.trf.label_path_datum_stations,
                    self.tab_trfcrf_datum.trf.path_datum_stations,
                    self.tab_trfcrf_datum.trf.cb_station_reduce_selection,
                    self.tab_trfcrf_datum.trf.cb_additional_breaks,
                    self.tab_trfcrf_datum.trf.cb_constant_velocity,
                    self.tab_trfcrf_datum.trf.cb_velocity_ties,
                    self.tab_trfcrf_datum.constraints.cb_apply_TRF_NNS,
                    self.tab_trfcrf_datum.constraints.cobo_trf_scale_translation,
                    self.tab_trfcrf_datum.constraints.cobo_trf_scale_rotation,
                )
            )
            self.tab_estimation.additional.cb_estimate_AR.setEnabled(False)
            self.tab_estimation.additional.cb_estimate_AE.setEnabled(False)
            self.tab_estimation.additional.cb_estimate_AN.setEnabled(False)
            self.tab_estimation.additional.path_STAVAR.setEnabled(False)
            self.tab_estimation.additional.le_estimate_STAVEL.setEnabled(False)

            self.tab_general.others.cb_sss.toggled.connect(self.update_datum_controls)

            self.tab_estimation.general.rb_ant_coords_est.toggled.connect(
                self.update_datum_controls
            )

            self.tab_estimation.general.rb_source_coords_est.toggled.connect(
                self.update_datum_controls
            )

            self.tab_general.advancedsettings.advanced_vlbi2satellite.cobo_vlbi2sat_estmode.currentIndexChanged.connect(
                self.update_datum_controls
            )

            ### check if source coordinates are estimated + estimate velocities
            self.tab_estimation.general.rb_source_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_estimation.general.rb_source_coords_est.isChecked(),
                    self.tab_estimation.additional.cb_estimate_SOUVEL,
                )
            )
            self.tab_estimation.additional.cb_estimate_SOUVEL.setEnabled(False)

            ### check if station coordinates are estimated -> activate TRF parameterization
            self.tab_estimation.general.rb_ant_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_estimation.general.rb_ant_coords_est.isChecked(),
                    self.tab_general.others.cb_catalog,
                    self.tab_trfcrf_datum.trf.label_path_datum_stations,
                    self.tab_trfcrf_datum.trf.path_datum_stations,
                    self.tab_trfcrf_datum.trf.cb_station_reduce_selection,
                    self.tab_trfcrf_datum.trf.cb_additional_breaks,
                    self.tab_trfcrf_datum.trf.cb_constant_velocity,
                    self.tab_trfcrf_datum.trf.cb_velocity_ties,
                    self.tab_trfcrf_datum.constraints.cobo_trf_scale_translation,
                    self.tab_trfcrf_datum.constraints.cobo_trf_scale_rotation,
                )
            )

            ### check if source coordinates are estimated -> activate CRF parameterization
            self.tab_estimation.general.rb_source_coords_est.toggled.connect(
                lambda: common.disable_on_button_checked(
                    self.tab_estimation.general.rb_source_coords_est.isChecked(),
                    self.tab_general.others.cb_catalog,
                    self.tab_trfcrf_datum.crf.label_path_datum_sources,
                    self.tab_trfcrf_datum.crf.path_datum_sources,
                    self.tab_trfcrf_datum.crf.path_reduced_sources,
                    self.tab_trfcrf_datum.crf.path_fixed_sources,
                    self.tab_trfcrf_datum.constraints.cobo_crf_scale_rotation,
                )
            )
            self.tab_trfcrf_datum.crf.label_path_datum_sources.setEnabled(False)
            self.tab_trfcrf_datum.crf.path_datum_sources.setEnabled(False)
            self.tab_trfcrf_datum.crf.path_reduced_sources.setEnabled(False)
            self.tab_trfcrf_datum.crf.path_fixed_sources.setEnabled(False)
            self.tab_trfcrf_datum.constraints.cb_apply_CRF_NNR.setEnabled(False)
            self.tab_trfcrf_datum.constraints.cb_apply_CRF_dz.setEnabled(False)
            self.tab_trfcrf_datum.constraints.cobo_crf_scale_rotation.setEnabled(False)

            ### check if station or source coordinates are estimated + datum definition
            self.tab_estimation.general.rb_ant_coords_est.toggled.connect(
                lambda: common.disable_on_2buttons_checked_OR(
                    self.tab_estimation.general.rb_ant_coords_est.isChecked(),
                    self.tab_estimation.general.rb_source_coords_est.isChecked(),
                    self.tab_trfcrf_datum.constraints.cobo_datum_method,
                )
            )

            self.tab_estimation.general.rb_source_coords_est.toggled.connect(
                lambda: common.disable_on_2buttons_checked_OR(
                    self.tab_estimation.general.rb_source_coords_est.isChecked(),
                    self.tab_estimation.general.rb_ant_coords_est.isChecked(),
                    self.tab_trfcrf_datum.constraints.cobo_datum_method,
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
            self.update_datum_controls()
            self.resize(1200, 800)
            self.move(150, 50)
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
                gui.configs.gui.AUTOSAVE_FOLDER, run.filename_autosave("path")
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

        def set_sss_estimation_mode(self, checked):
            reduce_buttons = [
                self.tab_estimation.general.rb_ant_coords_red,
                self.tab_estimation.general.rb_source_coords_red,
                self.tab_estimation.general.rb_xpo_red,
                self.tab_estimation.general.rb_ypo_red,
                self.tab_estimation.general.rb_ut1_red,
                self.tab_estimation.general.rb_nutdx_red,
                self.tab_estimation.general.rb_nutdy_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbsma_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbecc_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbinc_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbran_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbaop_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbaol_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbd0_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orby0_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbb0_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbdc_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbyc_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbbc_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbds_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbys_red,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbbs_red,
            ]

            estimate_buttons = [
                self.tab_estimation.general.rb_ant_coords_est,
                self.tab_estimation.general.rb_source_coords_est,
                self.tab_estimation.general.rb_xpo_est,
                self.tab_estimation.general.rb_ypo_est,
                self.tab_estimation.general.rb_ut1_est,
                self.tab_estimation.general.rb_nutdx_est,
                self.tab_estimation.general.rb_nutdy_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbsma_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbecc_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbinc_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbran_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbaop_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbaol_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbd0_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orby0_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbb0_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbdc_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbyc_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbbc_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbds_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbys_est,
                self.tab_estimation.add_vlbi2sat.rb_vlbi_orbbs_est,
            ]

            if checked:
                for rb in reduce_buttons:
                    rb.setEnabled(True)
                    rb.setChecked(True)

            for rb in estimate_buttons:
                rb.setEnabled(not checked)

            self.update_datum_controls()

        def update_datum_controls(self):
            sss_enabled = self.tab_general.others.cb_sss.isChecked()

            station_estimated = (
                self.tab_estimation.general.rb_ant_coords_est.isChecked()
            )
            source_estimated = (
                self.tab_estimation.general.rb_source_coords_est.isChecked()
            )

            separate_enabled = (
                self.tab_general.advancedsettings.advanced_vlbi2satellite.cobo_vlbi2sat_estmode.currentText()
                == "separate"
            )

            # ---------------- TRF ----------------
            trf_enabled = station_estimated or sss_enabled

            for cb in (
                self.tab_trfcrf_datum.constraints.cb_apply_TRF_NNT,
                self.tab_trfcrf_datum.constraints.cb_apply_TRF_NNR,
                self.tab_trfcrf_datum.constraints.cb_apply_TRF_NNS,
            ):
                cb.setEnabled(trf_enabled)

            satellite_trf_enabled = separate_enabled and trf_enabled

            for cb in (
                self.tab_trfcrf_datum.constraints.cb_apply_TRF_advancedV2S_NNT,
                self.tab_trfcrf_datum.constraints.cb_apply_TRF_advancedV2S_NNR,
                self.tab_trfcrf_datum.constraints.cb_apply_TRF_advancedV2S_NNS,
            ):
                cb.setEnabled(satellite_trf_enabled)

            # ---------------- CRF ----------------
            crf_enabled = source_estimated or sss_enabled

            for cb in (
                self.tab_trfcrf_datum.constraints.cb_apply_CRF_NNR,
                self.tab_trfcrf_datum.constraints.cb_apply_CRF_dz,
            ):
                cb.setEnabled(crf_enabled)

    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)

    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    font = QtGui.QFont("Segoe UI", 8)
    app.setFont(font)
    app.setStyleSheet("""
        QGroupBox::title {
            font-weight: 600;      /* or: font: bold; */
        }
    """)

    window = Window()
    window.show()
    sys.exit(app.exec_())
