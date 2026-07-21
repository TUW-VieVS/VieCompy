import logging
import os
from typing import Callable
from typing import List
import glob

from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QComboBox
from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QGridLayout
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QSizePolicy
from PyQt5.QtWidgets import QSpacerItem
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt

from .common import add_connect_radiobutton
from .common import display_cb_options_button_checked
from .common import FileSelect
from .common import disable_on_button_checked
from .common import display_if_checked
from .common import get_folder
from .common import get_file
from .common import toggle_label_le_visibility

LOGGER = logging.getLogger(__name__)


class Main(QWidget):
    def __init__(self, write_gui_settings: Callable):
        super().__init__()
        self.input = InputOutputFiles(write_gui_settings)
        self.others = Others(write_gui_settings)
        self.advancedsettings = AdvancedSettings(write_gui_settings)
        vbox = QVBoxLayout()
        vbox.addWidget(self.input, 0)
        vbox.addWidget(self.others, 1)
        vbox.addWidget(self.advancedsettings, 0)
        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        for widget_ind in range(self.layout().count()):
            errors.extend(self.layout().itemAt(widget_ind).widget().check())
        return errors


class InputOutputFiles(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Input/Output folder")
        self.setStyleSheet("QGroupBox::title { font-weight: bold; }")

        # input
        self.label_path_in = QLabel(
            "Input techniques and respective folders (path to folder with SINEX files):"
        )

        ## VLBI
        self.cb_VLBI = QCheckBox("VLBI")
        self.cb_VLBI.toggled.connect(lambda: write_gui_settings())

        self.path_VLBI = FileSelect(write_gui_settings, get_function=get_folder)
        self.la_VLBI_codes = QLabel("ns-codes:")
        self.path_VLBI_codes = FileSelect(write_gui_settings, get_function=get_file)
        self.cb_VLBI.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_VLBI.isChecked(),
                self.path_VLBI.edit,
                self.path_VLBI.load,
            )
        )
        self.cb_VLBI.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_VLBI.isChecked(),
                self.path_VLBI_codes.edit,
                self.path_VLBI_codes.load,
            )
        )

        ## SLR
        self.cb_SLR = QCheckBox("SLR")
        self.cb_SLR.toggled.connect(lambda: write_gui_settings())
        self.cb_SLR.setEnabled(False)

        self.path_SLR = FileSelect(write_gui_settings, get_function=get_folder)
        self.path_SLR.setEnabled(False)
        self.cb_SLR.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_SLR.isChecked(),
                self.path_SLR.edit,
                self.path_SLR.load,
            )
        )

        # output
        self.label_path_out = QLabel("Output folder:")
        self.path_out = QLineEdit()
        self.path_out.textChanged.connect(lambda: write_gui_settings())

        # add widgets
        # layout
        grid_layout = QGridLayout()

        grid_layout.setContentsMargins(10, 10, 10, 10)
        grid_layout.setHorizontalSpacing(8)
        grid_layout.setVerticalSpacing(8)

        grid_layout.addWidget(self.label_path_in, 0, 0)

        grid_layout.addWidget(self.cb_VLBI, 0, 1)
        grid_layout.addWidget(self.path_VLBI, 0, 2)

        grid_layout.addWidget(self.la_VLBI_codes, 1, 1)
        grid_layout.addWidget(self.path_VLBI_codes, 1, 2)

        grid_layout.addWidget(self.cb_SLR, 2, 1)
        grid_layout.addWidget(self.path_SLR, 2, 2)

        grid_layout.addWidget(self.label_path_out, 3, 0)
        grid_layout.addWidget(self.path_out, 3, 2)

        grid_layout.setColumnStretch(2, 1)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        for input_path, cb in zip(
            [self.path_VLBI, self.path_SLR], [self.cb_VLBI, self.cb_SLR]
        ):
            if cb.isChecked():
                if os.path.isdir(input_path.edit.text()):
                    if len(glob.glob(input_path.edit.text() + "/*.snx")) == 0:
                        errors.append("Input path includes no SINEX files!")
                else:
                    errors.append("Input path is not a directory")
        if self.path_out.text() == "":
            errors.append("Output folder is not defined")

        return errors


class Others(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Others")

        # max a posteriori variance
        self.cb_max_variance = QCheckBox(
            "Exclude sessions with high a posteriori variances (maximum RMS)"
        )
        self.cb_max_variance.toggled.connect(lambda: write_gui_settings())
        self.max_variance = QLineEdit()
        self.max_variance.textChanged.connect(lambda: write_gui_settings())

        self.cb_max_variance.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_max_variance.isChecked(),
                self.max_variance,
            )
        )
        self.max_variance.setEnabled(False)

        ## warning label
        max_variance_warning = (
            "Warning! It is not recommended to exclude sessions due to high RMS!"
        )
        self.max_variance_warning = QLabel(max_variance_warning, self)
        self.max_variance_warning.setStyleSheet("color: red")
        self.max_variance_warning.setVisible(False)

        self.cb_max_variance.stateChanged.connect(
            lambda: display_if_checked(
                self.cb_max_variance.isChecked(), self.max_variance_warning
            )
        )
        add_connect_radiobutton(write_gui_settings, self.cb_max_variance)

        # generate TRF/CRF catalogs
        self.cb_catalog = QCheckBox("Generate TRF/CRF catalogs")

        # create plots
        self.cb_plot = QCheckBox("Generate plots (station/source activity and network)")

        # estimate backward solution
        self.cb_bws = QCheckBox("Perform a Backward Solution")

        # estimate single-session solution
        self.cb_sss = QCheckBox("Perform Single-Session Solutions")

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_catalog,
            self.cb_plot,
            self.cb_bws,
            self.cb_sss,
        )
        self.others_backwardsolution = OthersBackwardSolution(write_gui_settings)
        self.others_backwardsolution.setEnabled(False)
        self.cb_bws.toggled.connect(self.others_backwardsolution.setEnabled)
        self.others_singlesessionsolution = OthersSingleSessionSolution(
            write_gui_settings
        )
        self.others_singlesessionsolution.setEnabled(False)
        self.cb_sss.toggled.connect(self.others_singlesessionsolution.setEnabled)

        self.cb_bws.toggled.connect(self.cb_sss.setDisabled)
        self.cb_sss.toggled.connect(self.cb_bws.setDisabled)

        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.cb_max_variance, 0, 0)
        grid_layout.addWidget(self.max_variance, 0, 1)
        grid_layout.addWidget(self.max_variance_warning, 0, 2, 1, 3)

        grid_layout.addWidget(self.cb_catalog, 1, 0)
        grid_layout.addWidget(self.cb_plot, 2, 0)

        grid_layout.addWidget(self.cb_bws, 3, 0)
        grid_layout.addWidget(self.others_backwardsolution, 4, 0, 1, 7)

        grid_layout.addWidget(self.cb_sss, 5, 0)
        grid_layout.addWidget(self.others_singlesessionsolution, 6, 0, 1, 7)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 1)
        grid_layout.setColumnStretch(3, 1)
        grid_layout.setColumnStretch(4, 1)
        grid_layout.setColumnStretch(5, 1)
        grid_layout.setColumnStretch(6, 1)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        if self.cb_max_variance.isChecked():
            err_msg = "Invalid value for max variance"
            try:
                max_var = float(self.max_variance.text())
            except ValueError:
                errors.append(err_msg)
            else:
                if max_var <= 0:
                    errors.append(err_msg)
        return errors


class OthersBackwardSolution(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Backward Solution")
        self.label_bws = QLabel(
            "Alongside the global/combined solution, parameters reduced from the equations are implicitly estimated on a per-session basis."
        )
        self.label_bws.setStyleSheet("color: gray; font-style: italic;")

        # generate BWs output
        self.label_bws_out = QLabel("Generate output files for:  ")

        ## TRF output
        self.cb_out_backward_solution_trf = QCheckBox("station coordinates")
        ## EOP output
        self.cb_out_backward_solution_eop = QCheckBox("EOP")
        ## TRO output
        self.cb_out_backward_solution_tropo = QCheckBox("troposphere")

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_out_backward_solution_trf,
            self.cb_out_backward_solution_eop,
            self.cb_out_backward_solution_tropo,
        )

        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_bws, 0, 1, 1, 5)
        grid_layout.addWidget(self.label_bws_out, 1, 1)
        grid_layout.addWidget(self.cb_out_backward_solution_trf, 1, 2)
        grid_layout.addWidget(self.cb_out_backward_solution_tropo, 1, 3)
        grid_layout.addWidget(self.cb_out_backward_solution_eop, 1, 4)

        grid_layout.setColumnMinimumWidth(1, 420)  # same note width in both boxes
        for c in (2, 3, 4, 5):
            grid_layout.setColumnStretch(c, 1)
        grid_layout.setContentsMargins(6, 6, 6, 6)
        grid_layout.setHorizontalSpacing(12)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        return errors


class OthersSingleSessionSolution(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Single-Session Solution")
        self.label_sss = QLabel(
            '<span style="color: gray; font-style: italic;">'
            "Independent solutions for the individual sessions are computed. This mode is "
            "intended for “regular” single-session processing and quality control. No "
            "global/combined solution is derived.<br><u>Note:</u> The parameterization follows "
            "the options selected in the GUI.</span>"
        )

        self.label_sss.setStyleSheet("color: gray; font-style: italic;")

        # datum mode for Single-session solution
        self.label_sss_dd = QLabel("Apply datum conditions/constraints on:")
        self.label_sss_dd_trf = QLabel("TRF:")
        self.cobo_sss_datum_method_trf = QComboBox()
        self.cobo_sss_datum_method_trf.addItems(
            (
                "all",
                "TRF",
            )
        )
        self.label_sss_dd_crf = QLabel("CRF:")
        self.cobo_sss_datum_method_crf = QComboBox()
        self.cobo_sss_datum_method_crf.addItems(
            (
                "all",
                "CRF",
            )
        )
        self.cobo_sss_datum_method_trf.activated.connect(write_gui_settings)
        self.cobo_sss_datum_method_crf.activated.connect(write_gui_settings)

        # generate SSS output
        self.label_sss_out = QLabel("Generate output files for:  ")
        ## TRF output
        self.cb_out_singlesession_solution_trf = QCheckBox("station coordinates")
        ## EOP output
        self.cb_out_singlesession_solution_eop = QCheckBox("EOP")
        ## TRO output
        self.cb_out_singlesession_solution_tropo = QCheckBox("troposphere")

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_out_singlesession_solution_trf,
            self.cb_out_singlesession_solution_eop,
            self.cb_out_singlesession_solution_tropo,
        )

        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_sss, 0, 1, 1, 4)

        grid_layout.addWidget(self.label_sss_dd, 1, 1)
        grid_layout.addWidget(self.label_sss_dd_trf, 1, 2)
        grid_layout.addWidget(self.cobo_sss_datum_method_trf, 1, 3, 1, 1)
        grid_layout.addWidget(self.label_sss_dd_crf, 1, 4)
        grid_layout.addWidget(self.cobo_sss_datum_method_crf, 1, 5, 1, 1)

        grid_layout.addWidget(self.label_sss_out, 2, 1)
        grid_layout.addWidget(self.cb_out_singlesession_solution_trf, 2, 2)
        grid_layout.addWidget(self.cb_out_singlesession_solution_tropo, 2, 3)
        grid_layout.addWidget(self.cb_out_singlesession_solution_eop, 2, 4)
        grid_layout.addItem(
            QSpacerItem(0, 0, QSizePolicy.Expanding, QSizePolicy.Minimum), 2, 5
        )

        grid_layout.setColumnMinimumWidth(1, 420)  # must match the other box
        for c in (2, 3, 4, 5):
            grid_layout.setColumnStretch(c, 1)
        grid_layout.setContentsMargins(6, 6, 6, 6)
        grid_layout.setHorizontalSpacing(12)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        return errors


class AdvancedSettings(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Advanced settings")

        self.cb_vlbi2sat = QCheckBox(
            "Estimates derived from VLBI observations to a satellite are included in NEQ"
        )

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_vlbi2sat,
        )
        self.advanced_vlbi2satellite = AdvancedVLBI2Satellite(write_gui_settings)
        self.advanced_vlbi2satellite.setEnabled(False)
        self.cb_vlbi2sat.toggled.connect(self.advanced_vlbi2satellite.setEnabled)

        grid_layout = QGridLayout()

        grid_layout.addWidget(self.cb_vlbi2sat, 0, 0)
        grid_layout.addWidget(self.advanced_vlbi2satellite, 4, 0, 1, 7)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        return errors


class AdvancedVLBI2Satellite(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("VLBI observation to satellite")
        self.label_advancedvlbi2sat = QLabel(
            "If estimates derived from VLBI observations to a satellite are included "
            "in the NEQ (e.g., STAX_S, STAY_S, STAZ_S), they can either be handled "
            "separately or they are combined in the process."
        )
        self.label_advancedvlbi2sat.setStyleSheet("color: gray; font-style: italic;")

        # estimation mode
        self.label_vlbi2sat = QLabel("Select estimation mode:")
        self.cobo_vlbi2sat_estmode = QComboBox()
        self.cobo_vlbi2sat_estmode.addItems(
            (
                "combined",
                "separate",
            )
        )
        self.cobo_vlbi2sat_estmode.activated.connect(write_gui_settings)

        ## information label
        self.label_vlbi2sat_separate = QLabel(
            '<span style="color: gray; font-style: italic;">'
            "<u>Note:</u> The parameterization of estimates derived from satellite "
            "observations is the same as for <br>quasar observations; only the datum "
            "can be defined independently.</span>"
        )
        self.label_vlbi2sat_separate.setVisible(False)

        self.cobo_vlbi2sat_estmode.currentIndexChanged.connect(
            lambda: toggle_label_le_visibility(
                self.cobo_vlbi2sat_estmode, ["separate"], self.label_vlbi2sat_separate
            )
        )

        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_advancedvlbi2sat, 0, 1, 1, 4)

        grid_layout.addWidget(self.label_vlbi2sat, 1, 1, 2, 1)
        grid_layout.addWidget(self.cobo_vlbi2sat_estmode, 1, 2, 2, 1)
        grid_layout.addWidget(self.label_vlbi2sat_separate, 1, 3, 2, 2)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        return errors
