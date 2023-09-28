import inspect
import os.path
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
from .common import exact_one_selected_of
from .common import group_together
from .common import FileSelect
from .common import SingleSoftConstraint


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

        self.rb_ant_vel_est = QRadioButton("")
        self.rb_ant_vel_fix = QRadioButton("")
        group_together(self, self.rb_ant_vel_est, self.rb_ant_vel_fix)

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
            self.rb_ant_vel_est,
            self.rb_ant_vel_fix,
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
        # Set layout (ie put the objects to proper position
        # =================================================
        layout.addWidget(QLabel("estimate"), 0, 2)
        layout.addWidget(QLabel("fix"), 0, 3)
        layout.addWidget(QLabel("reduce"), 0, 4)

        layout.addWidget(QLabel("TRF"), 1, 0)
        layout.addWidget(QLabel("Antenna coordinates"), 1, 1)
        layout.addWidget(self.rb_ant_coords_est, 1, 2)
        layout.addWidget(self.rb_ant_coords_fix, 1, 3)
        layout.addWidget(QLabel("Antenna velocities"), 2, 1)
        layout.addWidget(self.rb_ant_vel_est, 2, 2)
        layout.addWidget(self.rb_ant_vel_fix, 2, 3)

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
        if not exact_one_selected_of(self.rb_ant_vel_est, self.rb_ant_vel_fix):
            errors.append("Antenna velocities either est or fix")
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
        widget_ant_vel_est = QWidget()
        hbox_ant_vel_est = QHBoxLayout()
        hbox_ant_vel_est.setContentsMargins(0, 0, 0, 0)
        self.cb_ant_vel_est = QCheckBox(
            "Estimate station velocitiy (select reference spoch in years)"
        )
        self.cb_ant_vel_est.toggled.connect(lambda: write_gui_settings())
        self.le_ant_vel_est = QLineEdit()
        self.le_ant_vel_est.textChanged.connect(lambda: write_gui_settings())
        self.cb_ant_vel_est.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_ant_vel_est.isChecked(),
                self.le_ant_vel_est,
            )
        )
        hbox_ant_vel_est.addWidget(self.cb_ant_vel_est)
        hbox_ant_vel_est.addWidget(self.le_ant_vel_est)
        widget_ant_vel_est.setLayout(hbox_ant_vel_est)

        # add widgets
        vbox.addWidget(widget_ant_vel_est)

        self.setLayout(vbox)

    # def check(self) -> List[str]:
    #    errors = []
    #    if not
    #    return errors


class SoftConstraints(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Soft constraints")
        grid_layout = QGridLayout()
        self.trop = SingleSoftConstraint(
            "Troposphere total (cm)", grid_layout, 0, write_gui_settings
        )
        self.grad_e = SingleSoftConstraint(
            "Tropospheric gradient east (cm)", grid_layout, 1, write_gui_settings
        )
        self.grad_n = SingleSoftConstraint(
            "Tropospheric gradient north (cm)", grid_layout, 2, write_gui_settings
        )
        self.xpo = SingleSoftConstraint(
            "X-Pole (mas)", grid_layout, 3, write_gui_settings
        )
        self.ypo = SingleSoftConstraint(
            "Y-Pole (mas)", grid_layout, 4, write_gui_settings
        )
        self.ut = SingleSoftConstraint("UT (mas)", grid_layout, 5, write_gui_settings)
        self.nutx = SingleSoftConstraint(
            "Nutation X (mas)", grid_layout, 6, write_gui_settings
        )
        self.nuty = SingleSoftConstraint(
            "Nutation Y (mas)", grid_layout, 7, write_gui_settings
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

        # estimate scale
        self.estimate_scale = QCheckBox("Estimate scale")
        self.estimate_scale.toggled.connect(lambda: write_gui_settings())

        # datum stations
        widget_datum_stations = QWidget()
        hbox_datum_stations = QHBoxLayout()
        hbox_datum_stations.setContentsMargins(0, 0, 0, 0)
        label_path_datum_stations = QLabel("Path to file with datum stations")
        self.path_datum_stations = FileSelect(write_gui_settings)
        hbox_datum_stations.addWidget(label_path_datum_stations)
        hbox_datum_stations.addWidget(self.path_datum_stations)
        widget_datum_stations.setLayout(hbox_datum_stations)

        # reduced stations
        widget_reduced_stations = QWidget()
        hbox_reduced_stations = QHBoxLayout()
        hbox_reduced_stations.setContentsMargins(0, 0, 0, 0)
        self.reduce_stations = QCheckBox("Session-wise reduce stations")
        self.reduce_stations.toggled.connect(lambda: write_gui_settings())
        label_reduced_stations = QLabel("Path to file with reduced stations")
        self.path_reduced_stations = FileSelect(write_gui_settings)
        hbox_reduced_stations.addWidget(label_reduced_stations)
        hbox_reduced_stations.addWidget(self.path_reduced_stations)
        widget_reduced_stations.setLayout(hbox_reduced_stations)
        self.reduce_stations.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.reduce_stations.isChecked(),
                self.path_reduced_stations.edit,
                self.path_reduced_stations.load,
                label_reduced_stations,
            )
        )

        # add widgets
        vbox.addWidget(self.estimate_scale)
        vbox.addWidget(widget_datum_stations)
        vbox.addWidget(self.reduce_stations)
        vbox.addWidget(widget_reduced_stations)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if not os.path.isfile(self.path_datum_stations.edit.text()):
            errors.append("File with datum stations does not exist")
        if self.reduce_stations.isChecked():
            if not os.path.isfile(self.path_reduced_stations.edit.text()):
                errors.append("File with reduced stations does not exist")
        return errors


class Crf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Celestial Reference Frame")
        vbox = QVBoxLayout()

        # estimate dz
        self.estimate_dz = QCheckBox("Estimate dz")
        self.estimate_dz.toggled.connect(lambda: write_gui_settings())

        # datum sources
        widget_datum_sources = QWidget()
        hbox_datum_sources = QHBoxLayout()
        hbox_datum_sources.setContentsMargins(0, 0, 0, 0)
        label_path_datum_sources = QLabel("Path to file with datum sources")
        self.path_datum_sources = FileSelect(write_gui_settings)
        hbox_datum_sources.addWidget(label_path_datum_sources)
        hbox_datum_sources.addWidget(self.path_datum_sources)
        widget_datum_sources.setLayout(hbox_datum_sources)

        # reduced sources
        widget_reduced_sources = QWidget()
        hbox_reduced_sources = QHBoxLayout()
        hbox_reduced_sources.setContentsMargins(0, 0, 0, 0)
        self.reduce_sources = QCheckBox("Session-wise reduce sources")
        self.reduce_sources.toggled.connect(lambda: write_gui_settings())
        label_reduced_sources = QLabel("Path to file with reduced sources")
        self.path_reduced_sources = FileSelect(write_gui_settings)
        hbox_reduced_sources.addWidget(label_reduced_sources)
        hbox_reduced_sources.addWidget(self.path_reduced_sources)
        widget_reduced_sources.setLayout(hbox_reduced_sources)
        self.reduce_sources.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.reduce_sources.isChecked(),
                self.path_reduced_sources.edit,
                self.path_reduced_sources.load,
                label_reduced_sources,
            )
        )

        # fixed sources
        widget_fixed_sources = QWidget()
        hbox_fixed_sources = QHBoxLayout()
        hbox_fixed_sources.setContentsMargins(0, 0, 0, 0)
        self.fix_sources = QCheckBox("Fixed sources")
        self.fix_sources.toggled.connect(lambda: write_gui_settings())
        label_fixed_sources = QLabel("Path to file with fixed sources")
        self.path_fixed_sources = FileSelect(write_gui_settings)
        hbox_fixed_sources.addWidget(label_fixed_sources)
        hbox_fixed_sources.addWidget(self.path_fixed_sources)
        widget_fixed_sources.setLayout(hbox_fixed_sources)
        self.fix_sources.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.fix_sources.isChecked(),
                self.path_fixed_sources.edit,
                self.path_fixed_sources.load,
                label_fixed_sources,
            )
        )

        # add widgets
        vbox.addWidget(self.estimate_dz)
        vbox.addWidget(widget_datum_sources)
        vbox.addWidget(self.reduce_sources)
        vbox.addWidget(widget_reduced_sources)
        vbox.addWidget(self.fix_sources)
        vbox.addWidget(widget_fixed_sources)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if not os.path.isfile(self.path_datum.edit.text()):
            errors.append("File with datum sources does not exist")
        if self.reduce_sources.isChecked():
            if not os.path.isfile(self.path_reduced.edit.text()):
                errors.append("File with reduced sources does not exist")
        return errors


class DatumConstraints(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Others")
        self.apply_mc = QCheckBox("Apply minimum constraints")

        self.method = QComboBox()
        self.method.addItems(
            (
                "Helmert Rendering",
                "Constraints with Covariances (H)",
                "Constraints with Covariances (B)",
            )
        )
        self.method.activated.connect(write_gui_settings)

        self.trf_scale_transl = QComboBox()
        self.trf_scale_transl.addItems(
            ("None", "square root of number of datum stations")
        )
        self.trf_scale_transl.activated.connect(write_gui_settings)

        self.trf_scale_rot = QComboBox()
        self.trf_scale_rot.addItems(("RE_const", "RE_calc", "None"))
        self.trf_scale_rot.activated.connect(write_gui_settings)

        self.crf_scale_rot = QComboBox()
        self.crf_scale_rot.addItems(("None",))
        self.crf_scale_rot.activated.connect(write_gui_settings)

        add_connect_radiobutton(write_gui_settings, self.apply_mc)

        grid_layout = QGridLayout()
        grid_layout.addWidget(self.apply_mc, 0, 0)

        grid_layout.addWidget(QLabel("Method"), 1, 0)
        grid_layout.addWidget(self.method, 1, 1)

        grid_layout.addWidget(QLabel("TRF scaling translation"), 2, 0)
        grid_layout.addWidget(self.trf_scale_transl, 2, 1)

        grid_layout.addWidget(QLabel("TRF scaling rotation"), 3, 0)
        grid_layout.addWidget(self.trf_scale_rot, 3, 1)

        grid_layout.addWidget(QLabel("CRF scaling rotation"), 4, 0)
        grid_layout.addWidget(self.crf_scale_rot, 4, 1)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        return []
