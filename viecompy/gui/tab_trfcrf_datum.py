import inspect
import os.path
import datetime
from typing import Callable
from typing import List

from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QComboBox
from PyQt5.QtWidgets import QGridLayout
from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QRadioButton
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget
from PyQt5.QtWidgets import QSpacerItem
from PyQt5.QtWidgets import QSizePolicy
from PyQt5.QtCore import Qt
from fontTools.merge import layout

from .common import add_connect_radiobutton
from .common import disable_on_button_checked
from .common import display_cb_options_button_checked
from .common import display_if_checked
from .common import exact_one_selected_of
from .common import group_together
from .common import FileSelect
from .common import SingleSoftConstraint
from .common import toggle_label_le_visibility
from .common import get_folder


class Main(QWidget):
    def __init__(self, write_gui_settings: Callable):
        super().__init__()

        self.trf = Trf(write_gui_settings)
        self.crf = Crf(write_gui_settings)
        self.constraints = DatumConstraints(write_gui_settings)
        vbox = QVBoxLayout()
        vbox.addWidget(self.trf)
        vbox.addWidget(self.crf)
        vbox.addWidget(self.constraints)
        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        for widget_ind in range(self.layout().count()):
            errors.extend(self.layout().itemAt(widget_ind).widget().check())
        return errors


class Trf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Terrestrial Reference Frame")

        # datum stations
        self.label_path_datum_stations = QLabel("Path to file with datum stations")
        self.path_datum_stations = FileSelect(write_gui_settings)

        # reduced stations
        self.cb_station_reduce_selection = QCheckBox("Session-wise reduce stations")
        self.cb_station_reduce_selection.toggled.connect(lambda: write_gui_settings())

        self.path_reduced_stations = FileSelect(write_gui_settings)

        self.cb_station_reduce_selection.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_station_reduce_selection.isChecked(),
                self.path_reduced_stations.edit,
                self.path_reduced_stations.load,
            )
        )
        self.path_reduced_stations.edit.setEnabled(False)
        self.path_reduced_stations.load.setEnabled(False)

        # formal error for reduced stations
        self.cb_station_reduce_formal_error = QCheckBox("Apply formal error [cm]")
        self.cb_station_reduce_formal_error.toggled.connect(
            lambda: write_gui_settings()
        )
        self.le_station_reduce_formal_error = QLineEdit()
        self.le_station_reduce_formal_error.textChanged.connect(
            lambda: write_gui_settings()
        )

        self.cb_station_reduce_formal_error.setEnabled(False)
        self.le_station_reduce_formal_error.setEnabled(False)

        self.cb_station_reduce_selection.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_station_reduce_selection.isChecked(),
                self.cb_station_reduce_formal_error,
                self.le_station_reduce_formal_error,
            )
        )

        self.cb_station_reduce_formal_error.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_station_reduce_formal_error.isChecked(),
                self.le_station_reduce_formal_error,
            )
        )

        # add additional breaks
        self.cb_additional_breaks = QCheckBox(
            "Add additional breaks in station coordinates"
        )
        self.cb_additional_breaks.toggled.connect(lambda: write_gui_settings())

        self.path_additional_breaks = FileSelect(write_gui_settings)
        self.cb_additional_breaks.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_additional_breaks.isChecked(),
                self.path_additional_breaks.edit,
                self.path_additional_breaks.load,
            )
        )
        self.path_additional_breaks.edit.setEnabled(False)
        self.path_additional_breaks.load.setEnabled(False)

        # velocity ties between stations
        self.cb_velocity_ties = QCheckBox("Introduce velocity ties between stations")
        self.cb_velocity_ties.toggled.connect(lambda: write_gui_settings())

        self.path_velocity_ties = FileSelect(write_gui_settings)
        self.cb_velocity_ties.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_velocity_ties.isChecked(),
                self.path_velocity_ties.edit,
                self.path_velocity_ties.load,
            )
        )
        self.path_velocity_ties.edit.setEnabled(False)
        self.path_velocity_ties.load.setEnabled(False)

        # velocity ties for one station between epochs (constant velocity)
        self.cb_constant_velocity = QCheckBox(
            "Introduce velocity ties between epochs of stations (estimate constant velocity)"
        )
        self.cb_constant_velocity.toggled.connect(lambda: write_gui_settings())

        self.path_constant_velocity = FileSelect(write_gui_settings)
        self.cb_constant_velocity.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_constant_velocity.isChecked(),
                self.path_constant_velocity.edit,
                self.path_constant_velocity.load,
            )
        )
        self.path_constant_velocity.edit.setEnabled(False)
        self.path_constant_velocity.load.setEnabled(False)

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_station_reduce_selection,
            self.cb_additional_breaks,
            self.cb_velocity_ties,
            self.cb_constant_velocity,
        )

        # add widgets
        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_path_datum_stations, 0, 0, 1, 2)
        grid_layout.addWidget(self.path_datum_stations, 0, 2)

        grid_layout.addWidget(self.cb_station_reduce_selection, 1, 0, 1, 2)
        grid_layout.addWidget(self.path_reduced_stations, 1, 2)

        grid_layout.addWidget(self.cb_station_reduce_formal_error, 2, 0)
        grid_layout.addWidget(self.le_station_reduce_formal_error, 2, 1)

        grid_layout.addWidget(self.cb_additional_breaks, 3, 0, 1, 2)
        grid_layout.addWidget(self.path_additional_breaks, 3, 2)

        grid_layout.addWidget(self.cb_velocity_ties, 4, 0, 1, 2)
        grid_layout.addWidget(self.path_velocity_ties, 4, 2)

        grid_layout.addWidget(self.cb_constant_velocity, 5, 0, 1, 2)
        grid_layout.addWidget(self.path_constant_velocity, 5, 2)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 0.5)
        grid_layout.setColumnStretch(2, 3)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        if self.path_datum_stations.isEnabled():
            if not os.path.isfile(self.path_datum_stations.edit.text()):
                errors.append("File with datum stations does not exist")
        if self.cb_station_reduce_selection.isChecked():
            if not os.path.isfile(self.path_reduced_stations.edit.text()):
                errors.append("File with reduced stations does not exist")
        return errors


class Crf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Celestial Reference Frame")

        # datum sources
        self.label_path_datum_sources = QLabel("Path to file with datum sources")
        self.path_datum_sources = FileSelect(write_gui_settings)

        # reduced sources
        self.cb_source_reduce_selection = QCheckBox("Session-wise reduce sources")
        self.cb_source_reduce_selection.toggled.connect(lambda: write_gui_settings())
        self.path_reduced_sources = FileSelect(write_gui_settings)
        self.cb_source_reduce_selection.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_source_reduce_selection.isChecked(),
                self.path_reduced_sources.edit,
                self.path_reduced_sources.load,
            )
        )
        self.path_reduced_sources.edit.setEnabled(False)
        self.path_reduced_sources.load.setEnabled(False)

        # formal error for reduced sources
        self.cb_source_reduce_formal_error = QCheckBox("Apply formal error [mas]")
        self.cb_source_reduce_formal_error.toggled.connect(lambda: write_gui_settings())
        self.le_source_reduce_formal_error = QLineEdit()
        self.le_source_reduce_formal_error.textChanged.connect(
            lambda: write_gui_settings()
        )

        self.cb_source_reduce_selection.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_source_reduce_selection.isChecked(),
                self.cb_source_reduce_formal_error,
                self.le_source_reduce_formal_error,
            )
        )

        self.cb_source_reduce_formal_error.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_source_reduce_formal_error.isChecked(),
                self.le_source_reduce_formal_error,
            )
        )
        self.cb_source_reduce_formal_error.setEnabled(False)
        self.le_source_reduce_formal_error.setEnabled(False)

        # fixed sources
        self.cb_source_fix_selection = QCheckBox("Fix sources")
        self.cb_source_fix_selection.toggled.connect(lambda: write_gui_settings())

        self.path_fixed_sources = FileSelect(write_gui_settings)
        self.cb_source_fix_selection.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_source_fix_selection.isChecked(),
                self.path_fixed_sources.edit,
                self.path_fixed_sources.load,
            )
        )
        self.path_fixed_sources.edit.setEnabled(False)
        self.path_fixed_sources.load.setEnabled(False)

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_source_reduce_selection,
            self.cb_source_fix_selection,
        )

        # add widgets
        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_path_datum_sources, 0, 0, 1, 2)
        grid_layout.addWidget(self.path_datum_sources, 0, 2)

        grid_layout.addWidget(self.cb_source_reduce_selection, 1, 0, 1, 2)
        grid_layout.addWidget(self.path_reduced_sources, 1, 2)

        grid_layout.addWidget(self.cb_source_reduce_formal_error, 2, 0)
        grid_layout.addWidget(self.le_source_reduce_formal_error, 2, 1)

        grid_layout.addWidget(self.cb_source_fix_selection, 3, 0, 1, 2)
        grid_layout.addWidget(self.path_fixed_sources, 3, 2)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 0.5)
        grid_layout.setColumnStretch(2, 3)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        if self.path_datum_sources.isEnabled():
            if not os.path.isfile(self.path_datum_sources.edit.text()):
                errors.append("File with datum sources does not exist")
        if self.cb_source_reduce_selection.isChecked():
            if not os.path.isfile(self.path_reduced_sources.edit.text()):
                errors.append("File with reduced sources does not exist")
        return errors


class DatumConstraints(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Datum conditions/constraints and scaling methods")

        # select datum method
        ## Dropdown menu
        self.cobo_datum_method = QComboBox()
        self.cobo_datum_method.addItems(
            (
                "Helmert Rendering",
                "Constraints with Covariances (H)",
                "Constraints with Covariances (B)",
            )
        )
        self.cobo_datum_method.activated.connect(write_gui_settings)

        ## Label and Lineedit
        self.label_selectFE = QLabel("Select formal error [mm]:")
        self.le_selectFE = QLineEdit()
        self.label_selectFE.setVisible(False)
        self.le_selectFE.setVisible(False)

        self.cobo_datum_method.currentIndexChanged.connect(
            lambda: toggle_label_le_visibility(
                self.cobo_datum_method,
                [
                    "Constraints with Covariances (H)",
                    "Constraints with Covariances (B)",
                ],
                self.label_selectFE,
                self.le_selectFE,
            )
        )

        # TRF constraints
        self.cb_apply_TRF_NNT = QCheckBox("NNT")
        self.cb_apply_TRF_NNR = QCheckBox("NNR")
        self.cb_apply_TRF_NNS = QCheckBox("NNS")

        self.cb_apply_TRF_advancedV2S_NNT = QCheckBox("NNT")
        self.cb_apply_TRF_advancedV2S_NNR = QCheckBox("NNR")
        self.cb_apply_TRF_advancedV2S_NNS = QCheckBox("NNS")
        self.label_TRF_advancedV2S = QLabel("TRF_VLBI2Satellite")
        self.label_TRF_advancedV2S.setVisible(False)
        self.cb_apply_TRF_advancedV2S_NNT.setVisible(False)
        self.cb_apply_TRF_advancedV2S_NNR.setVisible(False)
        self.cb_apply_TRF_advancedV2S_NNS.setVisible(False)

        # CRF constraints
        self.cb_apply_CRF_NNR = QCheckBox("NNR")
        self.cb_apply_CRF_dz = QCheckBox("dz")

        # TRF scaling
        self.cobo_trf_scale_translation = QComboBox()
        self.cobo_trf_scale_translation.addItems(
            ("None", "sqrtN")  # square root of number of datum stations
        )
        self.cobo_trf_scale_translation.activated.connect(write_gui_settings)

        self.cobo_trf_scale_rotation = QComboBox()
        self.cobo_trf_scale_rotation.addItems(("RE_const", "RE_calc", "None"))
        self.cobo_trf_scale_rotation.activated.connect(write_gui_settings)

        # CRF scaling
        self.cobo_crf_scale_rotation = QComboBox()
        self.cobo_crf_scale_rotation.addItems(("None",))
        self.cobo_crf_scale_rotation.activated.connect(write_gui_settings)

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_apply_TRF_NNT,
            self.cb_apply_TRF_NNR,
            self.cb_apply_TRF_NNS,
            self.cb_apply_TRF_advancedV2S_NNT,
            self.cb_apply_TRF_advancedV2S_NNR,
            self.cb_apply_TRF_advancedV2S_NNS,
            self.cb_apply_CRF_NNR,
            self.cb_apply_CRF_dz,
        )

        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(QLabel("Method"), 0, 0)
        grid_layout.addWidget(self.cobo_datum_method, 0, 1, 1, 2)
        grid_layout.addWidget(self.label_selectFE, 0, 3)
        grid_layout.addWidget(self.le_selectFE, 0, 4)

        grid_layout.addWidget(QLabel("Conditions/Constraints"), 1, 0)
        grid_layout.addWidget(QLabel("TRF"), 1, 1)
        grid_layout.addWidget(self.cb_apply_TRF_NNT, 1, 2)
        grid_layout.addWidget(self.cb_apply_TRF_NNR, 1, 3)
        grid_layout.addWidget(self.cb_apply_TRF_NNS, 1, 4)
        grid_layout.addWidget(self.label_TRF_advancedV2S, 2, 1)
        grid_layout.addWidget(self.cb_apply_TRF_advancedV2S_NNT, 2, 2)
        grid_layout.addWidget(self.cb_apply_TRF_advancedV2S_NNR, 2, 3)
        grid_layout.addWidget(self.cb_apply_TRF_advancedV2S_NNS, 2, 4)

        grid_layout.addWidget(QLabel("CRF"), 3, 1)
        grid_layout.addWidget(self.cb_apply_CRF_NNR, 3, 2)
        grid_layout.addWidget(self.cb_apply_CRF_dz, 3, 3)

        grid_layout.addWidget(QLabel("Scaling"), 4, 0)
        grid_layout.addWidget(QLabel("TRF (translation/ rotation)"), 4, 1)
        grid_layout.addWidget(self.cobo_trf_scale_translation, 4, 2)
        grid_layout.addWidget(self.cobo_trf_scale_rotation, 4, 3)

        grid_layout.addWidget(QLabel("CRF (rotation)"), 5, 1)
        grid_layout.addWidget(self.cobo_crf_scale_rotation, 5, 2)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 1)
        grid_layout.setColumnStretch(3, 1)
        grid_layout.setColumnStretch(4, 1)
        grid_layout.setColumnStretch(5, 1)
        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        if self.cobo_datum_method.currentText() != "Helmert Rendering":
            err_msg = "Please select formal error for datum constraints!"
            try:
                datum_fe = float(self.le_selectFE.text())
            except ValueError:
                errors.append(err_msg)
        return errors
