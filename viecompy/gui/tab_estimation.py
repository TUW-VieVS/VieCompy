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

        ## warning label if single-session solution is active
        self.sss_globalest_warning = QLabel(
            "Single-session solution mode is active! \nAll parameters within the NEQs are estimated \nsession-wise!",
            self,
        )
        self.sss_globalest_warning.setStyleSheet("color: red")
        self.sss_globalest_warning.setVisible(False)

        # Set layout (ie put the objects to proper position)
        # ==================================================
        layout.addWidget(QLabel("estimate"), 0, 3)
        layout.addWidget(QLabel("fix"), 0, 4)
        layout.addWidget(QLabel("reduce"), 0, 5)

        layout.addWidget(self.sss_globalest_warning, 3, 0, 3, 1)

        layout.addWidget(QLabel("\tTRF"), 1, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("station coordinates"), 1, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_ant_coords_est, 1, 3)
        layout.addWidget(self.rb_ant_coords_fix, 1, 4)
        layout.addWidget(self.rb_ant_coords_red, 1, 5)

        layout.addWidget(QLabel("\tCRF"), 2, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("source coordinates"), 2, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_source_coords_est, 2, 3)
        layout.addWidget(self.rb_source_coords_fix, 2, 4)
        layout.addWidget(self.rb_source_coords_red, 2, 5)

        layout.addWidget(QLabel("XPO"), 3, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_xpo_est, 3, 3)
        layout.addWidget(self.rb_xpo_fix, 3, 4)
        layout.addWidget(self.rb_xpo_red, 3, 5)

        layout.addWidget(QLabel("YPO"), 4, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_ypo_est, 4, 3)
        layout.addWidget(self.rb_ypo_fix, 4, 4)
        layout.addWidget(self.rb_ypo_red, 4, 5)

        layout.addWidget(QLabel("\tEOP"), 5, 1, alignment=Qt.AlignRight)
        layout.addWidget(QLabel("UT1"), 5, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_ut1_est, 5, 3)
        layout.addWidget(self.rb_ut1_fix, 5, 4)
        layout.addWidget(self.rb_ut1_red, 5, 5)

        layout.addWidget(QLabel("NUT_DX"), 6, 2, alignment=Qt.AlignRight)
        layout.addWidget(self.rb_nutdx_est, 6, 3)
        layout.addWidget(self.rb_nutdx_fix, 6, 4)
        layout.addWidget(self.rb_nutdx_red, 6, 5)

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
        self.cb_fix_EOP = QCheckBox("Fix ERP for sessions with less than")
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

        self.cb_estimate_STAVEL.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_estimate_STAVEL.isChecked(),
                self.le_estimate_STAVEL,
            )
        )
        self.le_estimate_STAVEL.setEnabled(False)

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

        # NTSL settings
        self.cb_ntsl_reverse = QCheckBox("Reverse loading effects from NEQ")
        self.cb_ntsl_reverse.toggled.connect(lambda: write_gui_settings())

        self.cb_ntsl_apply = QCheckBox("Apply NTL corrections")
        self.cb_ntsl_reverse.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_ntsl_reverse.isChecked(),
                self.cb_ntsl_apply,
            )
        )
        self.cb_ntsl_apply.setEnabled(False)

        self.cb_ntsl_applyNTAL = QCheckBox("ATM")
        self.cb_ntsl_applyNTOL = QCheckBox("OCN")
        self.cb_ntsl_applyHYDL = QCheckBox("HYD")
        self.cb_ntsl_apply.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_ntsl_apply.isChecked(),
                self.cb_ntsl_applyNTAL,
                self.cb_ntsl_applyNTOL,
                self.cb_ntsl_applyHYDL,
            )
        )

        self.path_ntsl_apply = FileSelect(write_gui_settings, get_function=get_folder)

        self.cb_ntsl_reverse.toggled.connect(self.update_reverse_reapply_NTSL)
        self.cb_ntsl_apply.toggled.connect(self.update_reverse_reapply_NTSL)
        self.cb_ntsl_applyNTAL.toggled.connect(self.update_reverse_reapply_NTSL)
        self.cb_ntsl_applyNTOL.toggled.connect(self.update_reverse_reapply_NTSL)
        self.cb_ntsl_applyHYDL.toggled.connect(self.update_reverse_reapply_NTSL)

        self.cb_ntsl_apply.setEnabled(False)
        self.cb_ntsl_applyNTAL.setEnabled(False)
        self.cb_ntsl_applyNTOL.setEnabled(False)
        self.cb_ntsl_applyHYDL.setEnabled(False)
        self.path_ntsl_apply.setEnabled(False)

        # add widgets
        # layout
        grid_layout = QGridLayout()
        grid_layout.addWidget(self.cb_fix_EOP, 0, 0)
        grid_layout.addWidget(self.le_fix_EOP, 0, 1)
        grid_layout.addWidget(self.la_fix_EOP, 0, 2)

        grid_layout.addWidget(self.cb_criteria_for_global_est, 1, 0)
        grid_layout.addWidget(self.label_num_sess, 1, 1)
        grid_layout.addWidget(self.le_num_sess, 1, 2)
        grid_layout.addWidget(self.label_obs_period, 1, 5)
        grid_layout.addWidget(self.le_obs_period, 1, 6)

        grid_layout.addWidget(self.cb_estimate_STAVAR, 2, 0)
        grid_layout.addWidget(self.cb_estimate_AR, 2, 1)
        grid_layout.addWidget(self.cb_estimate_AE, 2, 2)
        grid_layout.addWidget(self.cb_estimate_AN, 2, 3)
        grid_layout.addWidget(self.path_STAVAR, 2, 4, 1, 3)

        grid_layout.addWidget(self.cb_estimate_STAVEL, 3, 0)
        grid_layout.addWidget(self.le_estimate_STAVEL, 3, 1)

        grid_layout.addWidget(self.cb_estimate_SOUVEL, 4, 0)

        grid_layout.addWidget(self.cb_ntsl_reverse, 6, 0)
        grid_layout.addWidget(self.cb_ntsl_apply, 7, 0)
        grid_layout.addWidget(self.cb_ntsl_applyNTAL, 7, 1)
        grid_layout.addWidget(self.cb_ntsl_applyNTOL, 7, 2)
        grid_layout.addWidget(self.cb_ntsl_applyHYDL, 7, 3)
        grid_layout.addWidget(self.path_ntsl_apply, 7, 4, 1, 3)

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

    def update_reverse_reapply_NTSL(self):
        reverse_enabled = self.cb_ntsl_reverse.isChecked()
        apply_enabled = self.cb_ntsl_apply.isChecked()

        self.cb_ntsl_apply.setEnabled(reverse_enabled)
        apply_options_enabled = reverse_enabled and apply_enabled

        for a in [
            self.cb_ntsl_applyNTAL,
            self.cb_ntsl_applyHYDL,
            self.cb_ntsl_applyNTOL,
        ]:
            a.setEnabled(apply_options_enabled)

        apply_options = (
            self.cb_ntsl_applyNTAL.isChecked()
            or self.cb_ntsl_applyHYDL.isChecked()
            or self.cb_ntsl_applyNTOL.isChecked()
        )
        self.path_ntsl_apply.setEnabled(apply_options)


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
