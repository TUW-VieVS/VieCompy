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
        self.rb_ant_coords_red = QRadioButton("")
        self.rb_ant_coords_red.setEnabled(False)
        group_together(self, self.rb_ant_coords_est, self.rb_ant_coords_fix)

        # CRF
        self.rb_source_coords_est = QRadioButton("")
        self.rb_source_coords_fix = QRadioButton("")
        self.rb_source_coords_red = QRadioButton("")
        self.rb_source_coords_red.setEnabled(False)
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

        # TROPO
        self.rb_zwd_est = QRadioButton("")
        self.rb_zwd_est.setEnabled(False)
        self.rb_zwd_fix = QRadioButton("")
        self.rb_zwd_fix.setEnabled(False)
        self.rb_zwd_red = QRadioButton("")
        group_together(self, self.rb_zwd_red)

        self.rb_grad_est = QRadioButton("")
        self.rb_grad_est.setEnabled(False)
        self.rb_grad_fix = QRadioButton("")
        self.rb_grad_fix.setEnabled(False)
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

        # ORB
        self.rb_orbsma_est = QRadioButton("")
        self.rb_orbsma_fix = QRadioButton("")
        self.rb_orbsma_red = QRadioButton("")
        group_together(self, self.rb_orbsma_est, self.rb_orbsma_fix, self.rb_orbsma_red)

        self.rb_orbecc_est = QRadioButton("")
        self.rb_orbecc_fix = QRadioButton("")
        self.rb_orbecc_red = QRadioButton("")
        group_together(self, self.rb_orbecc_est, self.rb_orbecc_fix, self.rb_orbecc_red)

        self.rb_orbinc_est = QRadioButton("")
        self.rb_orbinc_fix = QRadioButton("")
        self.rb_orbinc_red = QRadioButton("")
        group_together(self, self.rb_orbinc_est, self.rb_orbinc_fix, self.rb_orbinc_red)

        self.rb_orbran_est = QRadioButton("")
        self.rb_orbran_fix = QRadioButton("")
        self.rb_orbran_red = QRadioButton("")
        group_together(self, self.rb_orbran_est, self.rb_orbran_fix, self.rb_orbran_red)

        self.rb_orbaop_est = QRadioButton("")
        self.rb_orbaop_fix = QRadioButton("")
        self.rb_orbaop_red = QRadioButton("")
        group_together(self, self.rb_orbaop_est, self.rb_orbaop_fix, self.rb_orbaop_red)

        self.rb_orbaol_est = QRadioButton("")
        self.rb_orbaol_fix = QRadioButton("")
        self.rb_orbaol_red = QRadioButton("")
        group_together(self, self.rb_orbaol_est, self.rb_orbaol_fix, self.rb_orbaol_red)

        # Set layout (ie put the objects to proper position)
        # ==================================================
        # spacer = QSpacerItem(250, 5, QSizePolicy.Minimum, QSizePolicy.Minimum)

        # layout.addItem(spacer, 0, 1)
        layout.addWidget(QLabel("estimate"), 0, 3)
        layout.addWidget(QLabel("fix"), 0, 4)
        layout.addWidget(QLabel("reduce"), 0, 5)

        layout.addWidget(QLabel("estimate"), 0, 9)
        layout.addWidget(QLabel("fix"), 0, 10)
        layout.addWidget(QLabel("reduce"), 0, 11)
        # layout.addItem(spacer, 0, 7)

        layout.addWidget(QLabel("\tTRF"), 1, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("station coordinates"), 1, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_ant_coords_est, 1, 3)
        layout.addWidget(self.rb_ant_coords_fix, 1, 4)
        layout.addWidget(self.rb_ant_coords_red, 1, 5)

        layout.addWidget(QLabel("\tORB"), 1, 7, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("semi-major axis"), 1, 8, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_orbsma_est, 1, 9)
        layout.addWidget(self.rb_orbsma_fix, 1, 10)
        layout.addWidget(self.rb_orbsma_red, 1, 11)

        layout.addWidget(QLabel("\tCRF"), 2, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("source coordinates"), 2, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_source_coords_est, 2, 3)
        layout.addWidget(self.rb_source_coords_fix, 2, 4)
        layout.addWidget(self.rb_source_coords_red, 2, 5)

        layout.addWidget(QLabel("eccentricity"), 2, 8, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_orbecc_est, 2, 9)
        layout.addWidget(self.rb_orbecc_fix, 2, 10)
        layout.addWidget(self.rb_orbecc_red, 2, 11)

        layout.addWidget(QLabel("XPO"), 3, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_xpo_est, 3, 3)
        layout.addWidget(self.rb_xpo_fix, 3, 4)
        layout.addWidget(self.rb_xpo_red, 3, 5)

        layout.addWidget(QLabel("inclination"), 3, 8, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_orbinc_est, 3, 9)
        layout.addWidget(self.rb_orbinc_fix, 3, 10)
        layout.addWidget(self.rb_orbinc_red, 3, 11)

        layout.addWidget(QLabel("YPO"), 4, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_ypo_est, 4, 3)
        layout.addWidget(self.rb_ypo_fix, 4, 4)
        layout.addWidget(self.rb_ypo_red, 4, 5)

        layout.addWidget(
            QLabel("right ascension of ascending node"), 4, 8, alignment=Qt.AlignRight
        )
        layout.addWidget(self.rb_orbran_est, 4, 9)
        layout.addWidget(self.rb_orbran_fix, 4, 10)
        layout.addWidget(self.rb_orbran_red, 4, 11)

        layout.addWidget(QLabel("\tEOP"), 5, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("UT1"), 5, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_ut1_est, 5, 3)
        layout.addWidget(self.rb_ut1_fix, 5, 4)
        layout.addWidget(self.rb_ut1_red, 5, 5)

        layout.addWidget(QLabel("argument of perigee"), 5, 8, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_orbaop_est, 5, 9)
        layout.addWidget(self.rb_orbaop_fix, 5, 10)
        layout.addWidget(self.rb_orbaop_red, 5, 11)

        layout.addWidget(QLabel("NUT_DX"), 6, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_nutdx_est, 6, 3)
        layout.addWidget(self.rb_nutdx_fix, 6, 4)
        layout.addWidget(self.rb_nutdx_red, 6, 5)

        layout.addWidget(QLabel("argument of latitude"), 6, 8, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_orbaol_est, 6, 9)
        layout.addWidget(self.rb_orbaol_fix, 6, 10)
        layout.addWidget(self.rb_orbaol_red, 6, 11)

        layout.addWidget(QLabel("NUT_DY"), 7, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_nutdy_est, 7, 3)
        layout.addWidget(self.rb_nutdy_fix, 7, 4)
        layout.addWidget(self.rb_nutdy_red, 7, 5)

        layout.addWidget(QLabel("\ttroposphere"), 8, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("zenith wet delays"), 8, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_zwd_est, 8, 3)
        layout.addWidget(self.rb_zwd_fix, 8, 4)
        layout.addWidget(self.rb_zwd_red, 8, 5)

        layout.addWidget(QLabel("gradients"), 9, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_grad_est, 9, 3)
        layout.addWidget(self.rb_grad_fix, 9, 4)
        layout.addWidget(self.rb_grad_red, 9, 5)

        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 1)
        layout.setColumnStretch(2, 1)
        layout.setColumnStretch(3, 1)
        layout.setColumnStretch(4, 1)
        layout.setColumnStretch(5, 1)
        layout.setColumnStretch(6, 0)
        layout.setColumnStretch(7, 1)
        layout.setColumnStretch(8, 1)
        layout.setColumnStretch(9, 1)
        layout.setColumnStretch(10, 1)
        layout.setColumnStretch(11, 1)
        layout.setColumnStretch(12, 1)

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
        # fix EOP for sessions with less than stations
        self.cb_fix_EOP = QCheckBox("Fix EOP for sessions with less than")
        self.cb_fix_EOP.toggled.connect(lambda: write_gui_settings())
        self.le_fix_EOP = QLineEdit()
        self.le_fix_EOP.textChanged.connect(lambda: write_gui_settings())
        self.le_fix_EOP.setEnabled(False)
        self.la_fix_EOP = QLabel("stations")

        self.cb_fix_EOP.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_fix_EOP.isChecked(),
                self.le_fix_EOP,
            )
        )

        # criteria for global estimation of station coordinates
        self.cb_criteria_for_global_est = QCheckBox(
            "Set criteria for global estimation of station coordinates:"
        )
        self.label_num_sess = QLabel("minimum number of sessions:")
        self.le_num_sess = QLineEdit()
        self.label_obs_period = QLabel("minimum time span of observations [years]:")
        self.le_obs_period = QLineEdit()

        self.cb_criteria_for_global_est.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_criteria_for_global_est.isChecked(),
                self.label_num_sess,
                self.le_num_sess,
                self.label_obs_period,
                self.le_obs_period,
            )
        )

        # estimate seasonal variations of station coordinates
        self.cb_estimate_STAVAR = QCheckBox(
            "Estimate station seasonal harmonic signal (annual + semi-annual)"
        )

        self.cb_estimate_AR = QCheckBox("Radial")  # Radial-component
        self.cb_estimate_AE = QCheckBox("East")  # East-component
        self.cb_estimate_AN = QCheckBox("North")  # North-component

        self.path_STAVAR = FileSelect(write_gui_settings)

        self.cb_estimate_STAVAR.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_estimate_STAVAR.isChecked(),
                self.cb_estimate_AR,
                self.cb_estimate_AE,
                self.cb_estimate_AN,
                self.path_STAVAR.edit,
                self.path_STAVAR.load,
            )
        )

        self.cb_estimate_AR.setEnabled(False)
        self.cb_estimate_AE.setEnabled(False)
        self.cb_estimate_AN.setEnabled(False)
        self.path_STAVAR.edit.setEnabled(False)
        self.path_STAVAR.load.setEnabled(False)

        # TRF - VEL
        self.cb_estimate_STAVEL = QCheckBox(
            "Estimate station velocity (select reference epoch [years])"
        )
        self.cb_estimate_STAVEL.toggled.connect(lambda: write_gui_settings())
        self.le_estimate_STAVEL = QLineEdit()
        self.le_estimate_STAVEL.textChanged.connect(lambda: write_gui_settings())

        self.le_estimate_STAVEL.setEnabled(False)

        self.cb_estimate_STAVEL.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_estimate_STAVEL.isChecked(),
                self.le_estimate_STAVEL,
            )
        )

        # CRF - VEL
        self.cb_estimate_SOUVEL = QCheckBox("Estimate source velocity")

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_estimate_STAVEL,
            self.cb_estimate_SOUVEL,
            self.cb_estimate_STAVAR,
            self.cb_estimate_AR,
            self.cb_estimate_AE,
            self.cb_estimate_AN,
        )

        # add widgets
        # layout
        grid_layout = QGridLayout()
        grid_layout.addWidget(self.cb_fix_EOP, 0, 0)
        grid_layout.addWidget(self.le_fix_EOP, 0, 1)
        grid_layout.addWidget(self.la_fix_EOP, 0, 2)

        grid_layout.addWidget(self.cb_criteria_for_global_est, 1, 0)
        grid_layout.addWidget(self.label_num_sess, 1, 1)
        grid_layout.addWidget(self.le_num_sess, 1, 2)
        grid_layout.addWidget(self.label_obs_period, 1, 4)
        grid_layout.addWidget(self.le_obs_period, 1, 5)

        grid_layout.addWidget(self.cb_estimate_STAVAR, 2, 0)
        grid_layout.addWidget(self.cb_estimate_AR, 2, 1)
        grid_layout.addWidget(self.cb_estimate_AE, 2, 2)
        grid_layout.addWidget(self.cb_estimate_AN, 2, 3)
        grid_layout.addWidget(self.path_STAVAR, 2, 4, 1, 2)

        grid_layout.addWidget(self.cb_estimate_STAVEL, 3, 0)
        grid_layout.addWidget(self.le_estimate_STAVEL, 3, 1)

        grid_layout.addWidget(self.cb_estimate_SOUVEL, 4, 0)

        self.setLayout(grid_layout)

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
            "Troposphere zenith wet delays [cm]", grid_layout, 0, write_gui_settings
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

        # datum stations
        self.label_path_datum_stations = QLabel("Path to file with datum stations")
        self.path_datum_stations = FileSelect(write_gui_settings)

        # reduced stations
        self.cb_STA_reduce = QCheckBox("Session-wise reduce stations")
        self.cb_STA_reduce.toggled.connect(lambda: write_gui_settings())

        self.path_reduced_stations = FileSelect(write_gui_settings)

        self.cb_STA_reduce.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_STA_reduce.isChecked(),
                self.path_reduced_stations.edit,
                self.path_reduced_stations.load,
            )
        )
        self.path_reduced_stations.edit.setEnabled(False)
        self.path_reduced_stations.load.setEnabled(False)

        # formal error for reduced stations
        self.cb_STA_reduce_formal_error = QCheckBox("Apply formal error [cm]")
        self.cb_STA_reduce_formal_error.toggled.connect(lambda: write_gui_settings())
        self.le_STA_reduce_formal_error = QLineEdit()
        self.le_STA_reduce_formal_error.textChanged.connect(
            lambda: write_gui_settings()
        )

        self.cb_STA_reduce_formal_error.setEnabled(False)
        self.le_STA_reduce_formal_error.setEnabled(False)

        self.cb_STA_reduce.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_STA_reduce.isChecked(),
                self.cb_STA_reduce_formal_error,
                self.le_STA_reduce_formal_error,
            )
        )

        self.cb_STA_reduce_formal_error.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_STA_reduce_formal_error.isChecked(),
                self.le_STA_reduce_formal_error,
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
            self.cb_STA_reduce,
            self.cb_additional_breaks,
            self.cb_velocity_ties,
            self.cb_constant_velocity,
        )

        # add widgets
        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_path_datum_stations, 0, 0, 1, 2)
        grid_layout.addWidget(self.path_datum_stations, 0, 2)

        grid_layout.addWidget(self.cb_STA_reduce, 1, 0, 1, 2)
        grid_layout.addWidget(self.path_reduced_stations, 1, 2)

        grid_layout.addWidget(self.cb_STA_reduce_formal_error, 2, 0)
        grid_layout.addWidget(self.le_STA_reduce_formal_error, 2, 1)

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
        if self.cb_STA_reduce.isChecked():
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
        self.cb_SOU_reduce = QCheckBox("Session-wise reduce sources")
        self.cb_SOU_reduce.toggled.connect(lambda: write_gui_settings())
        self.path_reduced_sources = FileSelect(write_gui_settings)
        self.cb_SOU_reduce.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_SOU_reduce.isChecked(),
                self.path_reduced_sources.edit,
                self.path_reduced_sources.load,
            )
        )
        self.path_reduced_sources.edit.setEnabled(False)
        self.path_reduced_sources.load.setEnabled(False)

        # formal error for reduced sources
        self.cb_SOU_reduce_formal_error = QCheckBox("Apply formal error [mas]")
        self.cb_SOU_reduce_formal_error.toggled.connect(lambda: write_gui_settings())
        self.le_SOU_reduce_formal_error = QLineEdit()
        self.le_SOU_reduce_formal_error.textChanged.connect(
            lambda: write_gui_settings()
        )

        self.cb_SOU_reduce.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_SOU_reduce.isChecked(),
                self.cb_SOU_reduce_formal_error,
                self.le_SOU_reduce_formal_error,
            )
        )

        self.cb_SOU_reduce_formal_error.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_SOU_reduce_formal_error.isChecked(),
                self.le_SOU_reduce_formal_error,
            )
        )
        self.cb_SOU_reduce_formal_error.setEnabled(False)
        self.le_SOU_reduce_formal_error.setEnabled(False)

        # fixed sources
        self.cb_SOU_fix = QCheckBox("Fix sources")
        self.cb_SOU_fix.toggled.connect(lambda: write_gui_settings())

        self.path_fixed_sources = FileSelect(write_gui_settings)
        self.cb_SOU_fix.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_SOU_fix.isChecked(),
                self.path_fixed_sources.edit,
                self.path_fixed_sources.load,
            )
        )
        self.path_fixed_sources.edit.setEnabled(False)
        self.path_fixed_sources.load.setEnabled(False)

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_SOU_reduce,
            self.cb_SOU_fix,
        )

        # add widgets
        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_path_datum_sources, 0, 0, 1, 2)
        grid_layout.addWidget(self.path_datum_sources, 0, 2)

        grid_layout.addWidget(self.cb_SOU_reduce, 1, 0, 1, 2)
        grid_layout.addWidget(self.path_reduced_sources, 1, 2)

        grid_layout.addWidget(self.cb_SOU_reduce_formal_error, 2, 0)
        grid_layout.addWidget(self.le_SOU_reduce_formal_error, 2, 1)

        grid_layout.addWidget(self.cb_SOU_fix, 3, 0, 1, 2)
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
        if self.cb_SOU_reduce.isChecked():
            if not os.path.isfile(self.path_reduced_sources.edit.text()):
                errors.append("File with reduced sources does not exist")
        return errors


class DatumConstraints(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Datum constraints and scaling methods")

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

        # TRF constraints
        self.cb_apply_TRF_NNT = QCheckBox("NNT")
        self.cb_apply_TRF_NNR = QCheckBox("NNR")
        self.cb_apply_TRF_NNS = QCheckBox("NNS")

        # CRF constraints
        self.cb_apply_CRF_NNR = QCheckBox("NNR")
        self.cb_apply_CRF_dz = QCheckBox("dz")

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

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_apply_TRF_NNT,
            self.cb_apply_TRF_NNR,
            self.cb_apply_TRF_NNS,
            self.cb_apply_CRF_NNR,
            self.cb_apply_CRF_dz,
        )

        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(QLabel("Method"), 0, 0)
        grid_layout.addWidget(self.dd_method, 0, 1, 1, 2)
        grid_layout.addWidget(self.label_selectFE, 0, 3)
        grid_layout.addWidget(self.le_selectFE, 0, 4)

        grid_layout.addWidget(QLabel("Constraints"), 1, 0)
        grid_layout.addWidget(QLabel("TRF"), 1, 1)
        grid_layout.addWidget(self.cb_apply_TRF_NNT, 1, 2)
        grid_layout.addWidget(self.cb_apply_TRF_NNR, 1, 3)
        grid_layout.addWidget(self.cb_apply_TRF_NNS, 1, 4)

        grid_layout.addWidget(QLabel("CRF"), 2, 1)
        grid_layout.addWidget(self.cb_apply_CRF_NNR, 2, 2)
        grid_layout.addWidget(self.cb_apply_CRF_dz, 2, 3)

        grid_layout.addWidget(QLabel("Scaling"), 3, 0)
        grid_layout.addWidget(QLabel("TRF (translation/ rotation)"), 3, 1)
        grid_layout.addWidget(self.trf_scale_transl, 3, 2)
        grid_layout.addWidget(self.trf_scale_rot, 3, 3)

        grid_layout.addWidget(QLabel("CRF (rotation)"), 4, 1)
        grid_layout.addWidget(self.crf_scale_rot, 4, 2)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 1)
        grid_layout.setColumnStretch(3, 1)
        grid_layout.setColumnStretch(4, 1)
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
