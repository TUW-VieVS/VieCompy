from typing import Callable

from PyQt5.QtWidgets import QButtonGroup
from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QGridLayout
from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QRadioButton
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget

from .common import FileSelect
from .common import disable_on_button_checked


class Main(QWidget):
    def __init__(self, write_gui_settings: Callable):
        super().__init__()

        self.general = General(write_gui_settings)
        self.trf = Trf(write_gui_settings)
        self.crf = Crf(write_gui_settings)
        vbox = QVBoxLayout()
        vbox.addWidget(self.general)
        vbox.addWidget(self.trf)
        vbox.addWidget(self.crf)
        self.setLayout(vbox)


def add_connect_radiobutton(fun: Callable, *args):
    """Adds a function to the connect (callback) of a radiobutton or checkbox."""
    for a in args:
        a.toggled.connect(fun)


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


class Trf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("TRF")
        vbox = QVBoxLayout()
        self.apply_min_constraint = QCheckBox("Apply minimum constraints")
        self.apply_min_constraint.toggled.connect(lambda: write_gui_settings())
        self.estimate_scale = QCheckBox("Estimate scale")
        self.estimate_scale.toggled.connect(lambda: write_gui_settings())

        widget_datum_stations = QWidget()
        hbox_datum_stations = QHBoxLayout()
        hbox_datum_stations.setContentsMargins(0, 0, 0, 0)
        label_path_datum_stations = QLabel("Path to file with datum stations")
        self.path_datum_stations = FileSelect(write_gui_settings)
        hbox_datum_stations.addWidget(label_path_datum_stations)
        hbox_datum_stations.addWidget(self.path_datum_stations)
        widget_datum_stations.setLayout(hbox_datum_stations)

        self.reduce_stations = QCheckBox("Session-wise reduce stations")
        self.reduce_stations.toggled.connect(lambda: write_gui_settings())

        widget_reduced_stations = QWidget()
        hbox_reduced_stations = QHBoxLayout()
        hbox_reduced_stations.setContentsMargins(0, 0, 0, 0)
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

        vbox.addWidget(self.apply_min_constraint)
        vbox.addWidget(self.estimate_scale)
        vbox.addWidget(widget_datum_stations)
        vbox.addWidget(self.reduce_stations)
        vbox.addWidget(widget_reduced_stations)
        self.setLayout(vbox)


class Crf(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("CRF")
        vbox = QVBoxLayout()
        self.apply_min_constraint = QCheckBox()
        vbox.addWidget(self.apply_min_constraint)
        self.setLayout(vbox)


def group_together(parent, *args):
    """Groups together all objects in args into a QButtonGroup."""
    bt_group = QButtonGroup(parent)
    for a in args:
        bt_group.addButton(a)
