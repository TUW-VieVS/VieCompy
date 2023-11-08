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

from .common import add_connect_radiobutton
from .common import disable_on_button_checked
from .common import display_warning_button_checked
from .common import exact_one_selected_of
from .common import group_together
from .common import FileSelect
from .common import SingleSoftConstraint
from .common import toggle_label_le_visibility


class Main(QWidget):
    def __init__(self, write_gui_settings: Callable):
        super().__init__()

        self.general = General(write_gui_settings)
        self.additional = AdditionalParameter(write_gui_settings)
        self.soft = SoftConstraints(write_gui_settings)
        vbox = QVBoxLayout()
        vbox.addWidget(self.general)
        vbox.addWidget(self.additional)
        vbox.addWidget(self.soft)
        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        for widget_ind in range(self.layout().count()):
            errors.extend(self.layout().itemAt(widget_ind).widget().check())
        return errors


class Datum(QWidget):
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


class General(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("General")

        layout = QGridLayout(self)

        # create buttons and button groups
        # ================================

        # TRF
        self.rb_ant_coords_est = QRadioButton("")
        self.rb_ant_coords_fix = QRadioButton("")
        group_together(self, self.rb_ant_coords_est, self.rb_ant_coords_fix)

        # CRF
        self.rb_source_coords_est = QRadioButton("")
        self.rb_source_coords_fix = QRadioButton("")
        group_together(self, self.rb_source_coords_est, self.rb_source_coords_fix)

        # EOP
        self.rb_xpo_est = QRadioButton("")
        self.rb_xpo_fix = QRadioButton("")
        self.rb_xpo_red = QRadioButton("")
        group_together(self, self.rb_xpo_est, self.rb_xpo_fix, self.rb_xpo_red)

        self.rb_ypo_est = QRadioButton("")
        self.rb_ypo_fix = QRadioButton("")
        self.rb_ypo_red = QRadioButton("")
        group_together(self, self.rb_ypo_est, self.rb_ypo_fix, self.rb_ypo_red)

        self.rb_ut1_est = QRadioButton("")
        self.rb_ut1_fix = QRadioButton("")
        self.rb_ut1_red = QRadioButton("")
        group_together(self, self.rb_ut1_est, self.rb_ut1_fix, self.rb_ut1_red)

        self.rb_nutdx_est = QRadioButton("")
        self.rb_nutdx_fix = QRadioButton("")
        self.rb_nutdx_red = QRadioButton("")
        group_together(self, self.rb_nutdx_est, self.rb_nutdx_fix, self.rb_nutdx_red)

        self.rb_nutdy_est = QRadioButton("")
        self.rb_nutdy_fix = QRadioButton("")
        self.rb_nutdy_red = QRadioButton("")
        group_together(self, self.rb_nutdy_est, self.rb_nutdy_fix, self.rb_nutdy_red)

        # EOP
        self.rb_zwd_red = QRadioButton("")
        group_together(self, self.rb_zwd_red)

        self.rb_grad_red = QRadioButton("")
        group_together(self, self.rb_grad_red)

        add_connect_radiobutton(
            write_gui_settings,
            self.rb_ant_coords_est,
            self.rb_ant_coords_fix,
            self.rb_source_coords_est,
            self.rb_source_coords_fix,
            self.rb_xpo_est,
            self.rb_xpo_fix,
            self.rb_xpo_red,
            self.rb_ypo_est,
            self.rb_ypo_fix,
            self.rb_ypo_red,
            self.rb_ut1_est,
            self.rb_ut1_fix,
            self.rb_ut1_red,
            self.rb_nutdx_est,
            self.rb_nutdx_fix,
            self.rb_nutdx_red,
            self.rb_nutdy_est,
            self.rb_nutdy_fix,
            self.rb_nutdy_red,
            self.rb_zwd_red,
            self.rb_grad_red,
        )
        # Set layout (ie put the objects to proper position)
        # ==================================================
        layout.addWidget(QLabel("estimate"), 0, 2)
        layout.addWidget(QLabel("fix"), 0, 3)
        layout.addWidget(QLabel("reduce"), 0, 4)

        layout.addWidget(QLabel("TRF"), 1, 0)
        layout.addWidget(QLabel("Station coordinates"), 1, 1)
        layout.addWidget(self.rb_ant_coords_est, 1, 2)
        layout.addWidget(self.rb_ant_coords_fix, 1, 3)

        layout.addWidget(QLabel("CRF"), 3, 0)
        layout.addWidget(QLabel("Source coordinates"), 3, 1)
        layout.addWidget(self.rb_source_coords_est, 3, 2)
        layout.addWidget(self.rb_source_coords_fix, 3, 3)

        layout.addWidget(QLabel("EOP"), 4, 0)
        layout.addWidget(QLabel("XPO"), 4, 1)
        layout.addWidget(self.rb_xpo_est, 4, 2)
        layout.addWidget(self.rb_xpo_fix, 4, 3)
        layout.addWidget(self.rb_xpo_red, 4, 4)

        layout.addWidget(QLabel("YPO"), 5, 1)
        layout.addWidget(self.rb_ypo_est, 5, 2)
        layout.addWidget(self.rb_ypo_fix, 5, 3)
        layout.addWidget(self.rb_ypo_red, 5, 4)

        layout.addWidget(QLabel("UT1"), 6, 1)
        layout.addWidget(self.rb_ut1_est, 6, 2)
        layout.addWidget(self.rb_ut1_fix, 6, 3)
        layout.addWidget(self.rb_ut1_red, 6, 4)

        layout.addWidget(QLabel("NUT_DX"), 7, 1)
        layout.addWidget(self.rb_nutdx_est, 7, 2)
        layout.addWidget(self.rb_nutdx_fix, 7, 3)
        layout.addWidget(self.rb_nutdx_red, 7, 4)

        layout.addWidget(QLabel("NUT_DY"), 8, 1)
        layout.addWidget(self.rb_nutdy_est, 8, 2)
        layout.addWidget(self.rb_nutdy_fix, 8, 3)
        layout.addWidget(self.rb_nutdy_red, 8, 4)

        layout.addWidget(QLabel("Atmosphere"), 9, 0)
        layout.addWidget(QLabel("Zenith wet delays"), 9, 1)
        layout.addWidget(self.rb_zwd_red, 9, 4)

        layout.addWidget(QLabel("Tropospheric gradients"), 10, 1)
        layout.addWidget(self.rb_grad_red, 10, 4)

        self.setLayout(layout)

    def check(self) -> List[str]:
        errors = []
        if not exact_one_selected_of(self.rb_ant_coords_est, self.rb_ant_coords_fix):
            errors.append("Antenna coords either est or fix")
        if not exact_one_selected_of(
            self.rb_source_coords_est, self.rb_source_coords_fix
        ):
            errors.append("Source coords either est or fix")
        if not exact_one_selected_of(self.rb_xpo_est, self.rb_xpo_fix, self.rb_xpo_red):
            errors.append("xpo estimate or fix or reduce")
        if not exact_one_selected_of(self.rb_ypo_est, self.rb_ypo_fix, self.rb_ypo_red):
            errors.append("ypo estimate or fix or reduce")
        if not exact_one_selected_of(self.rb_ut1_est, self.rb_ut1_fix, self.rb_ut1_red):
            errors.append("ut1 estimate or fix or reduce")
        if not exact_one_selected_of(
            self.rb_nutdx_est, self.rb_nutdx_fix, self.rb_nutdx_red
        ):
            errors.append("nutdx estimate or fix or reduce")
        if not exact_one_selected_of(
            self.rb_nutdy_est, self.rb_nutdy_fix, self.rb_nutdy_red
        ):
            errors.append("nutdy estimate or fix or reduce")
        if not exact_one_selected_of(self.rb_zwd_red):
            errors.append("zwd reduce must be selected")
        if not exact_one_selected_of(self.rb_grad_red):
            errors.append("gradients reduce must be selected")

        return errors


class AdditionalParameter(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Additional parameters")
        vbox = QVBoxLayout()

        # TRF - VEL
        widget_estimate_STAVEL = QWidget()
        hbox_estimate_STAVEL = QHBoxLayout()
        hbox_estimate_STAVEL.setContentsMargins(0, 0, 0, 0)
        self.cb_estimate_STAVEL = QCheckBox(
            "Estimate station velocitiy (select reference spoch [years])"
        )
        self.cb_estimate_STAVEL.toggled.connect(lambda: write_gui_settings())
        self.le_estimate_STAVEL = QLineEdit()
        self.le_estimate_STAVEL.textChanged.connect(lambda: write_gui_settings())
        self.cb_estimate_STAVEL.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_estimate_STAVEL.isChecked(),
                self.le_estimate_STAVEL,
            )
        )
        self.le_estimate_STAVEL.setEnabled(False)

        hbox_estimate_STAVEL.addWidget(self.cb_estimate_STAVEL)
        hbox_estimate_STAVEL.addWidget(self.le_estimate_STAVEL)
        widget_estimate_STAVEL.setLayout(hbox_estimate_STAVEL)

        # CRF - VEL
        self.cb_estimate_SOUVEL = QCheckBox("Estimate source velocitiy")

        # add widgets
        vbox.addWidget(widget_estimate_STAVEL)
        vbox.addWidget(self.cb_estimate_SOUVEL)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if self.cb_estimate_STAVEL.isChecked():
            try:
                if (
                    1975 > float(self.le_estimate_STAVEL.text())
                    or float(self.le_estimate_STAVEL.text())
                    > datetime.datetime.now().year + 1
                ):
                    errors.append("Invalid value for station velocity epoch")
            except:
                errors.append("Invalid value for station velocity epoch")
        return errors


class SoftConstraints(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Soft constraints")
        grid_layout = QGridLayout()
        self.trop = SingleSoftConstraint(
            "Troposphere total [cm]", grid_layout, 0, write_gui_settings
        )
        self.grad_e = SingleSoftConstraint(
            "Tropospheric gradient east [cm]", grid_layout, 1, write_gui_settings
        )
        self.grad_n = SingleSoftConstraint(
            "Tropospheric gradient north [cm]", grid_layout, 2, write_gui_settings
        )
        self.xpo = SingleSoftConstraint(
            "X-Pole [mas]", grid_layout, 3, write_gui_settings
        )
        self.ypo = SingleSoftConstraint(
            "Y-Pole [mas]", grid_layout, 4, write_gui_settings
        )
        self.ut = SingleSoftConstraint("UT [mas]", grid_layout, 5, write_gui_settings)
        self.nutx = SingleSoftConstraint(
            "Nutation X [mas]", grid_layout, 6, write_gui_settings
        )
        self.nuty = SingleSoftConstraint(
            "Nutation Y [mas]", grid_layout, 7, write_gui_settings
        )

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        for ssc in inspect.getmembers(
            self, lambda a: isinstance(a, SingleSoftConstraint)
        ):
            errors.extend(ssc[1].check())
        return errors


class Trf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Terrestrial Reference Frame")
        vbox = QVBoxLayout()

        # add additional breaks
        widget_additional_breaks = QWidget()
        hbox_additional_breaks = QHBoxLayout()
        hbox_additional_breaks.setContentsMargins(0, 0, 0, 0)

        self.cb_additional_breaks = QCheckBox(
            "Add additional breaks in station coordinates"
        )
        self.cb_additional_breaks.toggled.connect(lambda: write_gui_settings())
        hbox_additional_breaks.addWidget(self.cb_additional_breaks)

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
        hbox_additional_breaks.addWidget(self.path_additional_breaks)
        widget_additional_breaks.setLayout(hbox_additional_breaks)

        # estimate scale
        self.cb_estimate_scale = QCheckBox("Estimate scale (NNT/NNR + NNS)")
        self.cb_estimate_scale.toggled.connect(lambda: write_gui_settings())

        # datum stations
        widget_datum_stations = QWidget()
        hbox_datum_stations = QHBoxLayout()
        hbox_datum_stations.setContentsMargins(0, 0, 0, 0)
        self.label_path_datum_stations = QLabel("Path to file with datum stations")
        self.path_datum_stations = FileSelect(write_gui_settings)
        hbox_datum_stations.addWidget(self.label_path_datum_stations)
        hbox_datum_stations.addWidget(self.path_datum_stations)
        widget_datum_stations.setLayout(hbox_datum_stations)

        # reduced stations
        widget_reduced_stations = QWidget()
        hbox_reduced_stations = QHBoxLayout()
        hbox_reduced_stations.setContentsMargins(0, 0, 0, 0)

        self.cb_reduce_stations = QCheckBox("Session-wise reduce stations")
        self.cb_reduce_stations.toggled.connect(lambda: write_gui_settings())
        hbox_reduced_stations.addWidget(self.cb_reduce_stations)

        self.path_reduced_stations = FileSelect(write_gui_settings)
        self.cb_reduce_stations.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_reduce_stations.isChecked(),
                self.path_reduced_stations.edit,
                self.path_reduced_stations.load,
            )
        )
        self.path_reduced_stations.edit.setEnabled(False)
        self.path_reduced_stations.load.setEnabled(False)
        hbox_reduced_stations.addWidget(self.path_reduced_stations)
        widget_reduced_stations.setLayout(hbox_reduced_stations)

        # velocity ties between stations
        widget_velocity_ties = QWidget()
        hbox_velocity_ties = QHBoxLayout()
        hbox_velocity_ties.setContentsMargins(0, 0, 0, 0)

        self.cb_velocity_ties = QCheckBox("Introduce velocity ties between stations")
        self.cb_velocity_ties.toggled.connect(lambda: write_gui_settings())
        hbox_velocity_ties.addWidget(self.cb_velocity_ties)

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
        hbox_velocity_ties.addWidget(self.path_velocity_ties)
        widget_velocity_ties.setLayout(hbox_velocity_ties)

        # velocity ties for one station between epochs (constant velocity)
        widget_constant_velocity = QWidget()
        hbox_constant_velocity = QHBoxLayout()
        hbox_constant_velocity.setContentsMargins(0, 0, 0, 0)

        self.cb_constant_velocity = QCheckBox(
            "Introduce velocity ties between epochs of stations (estimate constant velocity)"
        )
        self.cb_constant_velocity.toggled.connect(lambda: write_gui_settings())
        hbox_constant_velocity.addWidget(self.cb_constant_velocity)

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
        hbox_constant_velocity.addWidget(self.path_constant_velocity)
        widget_constant_velocity.setLayout(hbox_constant_velocity)

        # add widgets
        vbox.addWidget(widget_additional_breaks)
        vbox.addWidget(self.cb_estimate_scale)
        vbox.addWidget(widget_datum_stations)
        vbox.addWidget(widget_reduced_stations)
        vbox.addWidget(widget_velocity_ties)
        vbox.addWidget(widget_constant_velocity)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if self.path_datum_stations.isEnabled():
            if not os.path.isfile(self.path_datum_stations.edit.text()):
                errors.append("File with datum stations does not exist")
        if self.cb_reduce_stations.isChecked():
            if not os.path.isfile(self.path_reduced_stations.edit.text()):
                errors.append("File with reduced stations does not exist")
        return errors


class Crf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Celestial Reference Frame")
        vbox = QVBoxLayout()

        # estimate dz
        self.cb_estimate_dz = QCheckBox("Estimate dz (NNR + dz)")
        self.cb_estimate_dz.toggled.connect(lambda: write_gui_settings())

        # datum sources
        widget_datum_sources = QWidget()
        hbox_datum_sources = QHBoxLayout()
        hbox_datum_sources.setContentsMargins(0, 0, 0, 0)
        self.label_path_datum_sources = QLabel("Path to file with datum sources")
        self.path_datum_sources = FileSelect(write_gui_settings)
        hbox_datum_sources.addWidget(self.label_path_datum_sources)
        hbox_datum_sources.addWidget(self.path_datum_sources)
        widget_datum_sources.setLayout(hbox_datum_sources)

        # reduced sources
        widget_reduced_sources = QWidget()
        hbox_reduced_sources = QHBoxLayout()
        hbox_reduced_sources.setContentsMargins(0, 0, 0, 0)

        self.cb_reduce_sources = QCheckBox("Session-wise reduce sources")
        self.cb_reduce_sources.toggled.connect(lambda: write_gui_settings())
        hbox_reduced_sources.addWidget(self.cb_reduce_sources)

        self.path_reduced_sources = FileSelect(write_gui_settings)
        self.cb_reduce_sources.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_reduce_sources.isChecked(),
                self.path_reduced_sources.edit,
                self.path_reduced_sources.load,
            )
        )
        self.path_reduced_sources.edit.setEnabled(False)
        self.path_reduced_sources.load.setEnabled(False)
        hbox_reduced_sources.addWidget(self.path_reduced_sources)
        widget_reduced_sources.setLayout(hbox_reduced_sources)

        # fixed sources
        widget_fixed_sources = QWidget()
        hbox_fixed_sources = QHBoxLayout()
        hbox_fixed_sources.setContentsMargins(0, 0, 0, 0)

        self.cb_fix_sources = QCheckBox("Fix sources")
        self.cb_fix_sources.toggled.connect(lambda: write_gui_settings())
        hbox_fixed_sources.addWidget(self.cb_fix_sources)

        self.path_fixed_sources = FileSelect(write_gui_settings)
        self.cb_fix_sources.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_fix_sources.isChecked(),
                self.path_fixed_sources.edit,
                self.path_fixed_sources.load,
            )
        )
        self.path_fixed_sources.edit.setEnabled(False)
        self.path_fixed_sources.load.setEnabled(False)
        hbox_fixed_sources.addWidget(self.path_fixed_sources)
        widget_fixed_sources.setLayout(hbox_fixed_sources)

        # add widgets
        vbox.addWidget(self.cb_estimate_dz)
        vbox.addWidget(widget_datum_sources)
        vbox.addWidget(widget_reduced_sources)
        vbox.addWidget(widget_fixed_sources)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if self.path_datum_sources.isEnabled():
            if not os.path.isfile(self.path_datum_sources.edit.text()):
                errors.append("File with datum sources does not exist")
        if self.cb_reduce_sources.isChecked():
            if not os.path.isfile(self.path_reduced_sources.edit.text()):
                errors.append("File with reduced sources does not exist")
        return errors


class DatumConstraints(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Datum constraints & scaling methods")
        # apply minimum constraints
        self.cb_apply_mc = QCheckBox("Apply minimum constraints")

        ## warning label
        apply_mc_warning = (
            "If only station coordinates are estimated, solely NNT is applied!"
        )
        self.apply_mc_warning = QLabel(apply_mc_warning, self)
        self.apply_mc_warning.setStyleSheet("color: red")
        self.apply_mc_warning.setVisible(False)

        self.cb_apply_mc.stateChanged.connect(
            lambda: display_warning_button_checked(
                self.cb_apply_mc.isChecked(), self.apply_mc_warning
            )
        )

        # select datum method
        ## Dropdown menu
        self.dd_method = QComboBox()
        self.dd_method.addItems(
            (
                "Helmert Rendering",
                "Constraints with Covariances (H)",
                "Constraints with Covariances (B)",
            )
        )
        self.dd_method.activated.connect(write_gui_settings)

        ## Label and Lineedit
        self.label_selectFE = QLabel("Select formal error [mm]:")
        self.le_selectFE = QLineEdit()
        self.label_selectFE.setVisible(False)
        self.le_selectFE.setVisible(False)

        self.dd_method.currentIndexChanged.connect(
            lambda: toggle_label_le_visibility(
                self.dd_method,
                "Helmert Rendering",
                self.label_selectFE,
                self.le_selectFE,
            )
        )

        # TRF scaling
        self.trf_scale_transl = QComboBox()
        self.trf_scale_transl.addItems(
            ("None", "sqrtN")  # square root of number of datum stations
        )
        self.trf_scale_transl.activated.connect(write_gui_settings)

        self.trf_scale_rot = QComboBox()
        self.trf_scale_rot.addItems(("RE_const", "RE_calc", "None"))
        self.trf_scale_rot.activated.connect(write_gui_settings)

        # CRF scaling
        self.crf_scale_rot = QComboBox()
        self.crf_scale_rot.addItems(("None",))
        self.crf_scale_rot.activated.connect(write_gui_settings)

        add_connect_radiobutton(write_gui_settings, self.cb_apply_mc)

        # layout
        grid_layout = QGridLayout()
        grid_layout.addWidget(self.cb_apply_mc, 0, 0)
        grid_layout.addWidget(self.apply_mc_warning, 0, 1)

        grid_layout.addWidget(QLabel("Method"), 1, 0)
        grid_layout.addWidget(self.dd_method, 1, 1)
        grid_layout.addWidget(self.label_selectFE, 1, 2)
        grid_layout.addWidget(self.le_selectFE, 1, 3)

        grid_layout.addWidget(QLabel("TRF scaling translation/ rotation"), 2, 0)
        grid_layout.addWidget(self.trf_scale_transl, 2, 1)
        grid_layout.addWidget(self.trf_scale_rot, 2, 2)

        grid_layout.addWidget(QLabel("CRF scaling rotation"), 3, 0)
        grid_layout.addWidget(self.crf_scale_rot, 3, 1)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 1)
        grid_layout.setColumnStretch(3, 1)
        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        if self.dd_method.currentText() != "Helmert Rendering":
            err_msg = "Please select formal error for datum constraints!"
            try:
                datum_fe = float(self.le_selectFE.text())
            except ValueError:
                errors.append(err_msg)
        return errors
