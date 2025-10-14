import logging
import os
from typing import Callable
from typing import List
import glob

from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QGridLayout
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt

from .common import add_connect_radiobutton
from .common import display_cb_options_button_checked
from .common import FileSelect
from .common import disable_on_button_checked
from .common import display_warning_button_checked
from .common import get_folder


LOGGER = logging.getLogger(__name__)


class Main(QWidget):
    def __init__(self, write_gui_settings: Callable):
        super().__init__()
        self.input = InputOutputFiles(write_gui_settings)
        self.others = Others(write_gui_settings)
        vbox = QVBoxLayout()
        vbox.addWidget(self.input)
        vbox.addWidget(self.others)
        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        for widget_ind in range(self.layout().count()):
            errors.extend(self.layout().itemAt(widget_ind).widget().check())
        return errors


class InputOutputFiles(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Input/Output folder")

        # input
        self.label_path_in = QLabel(
            "Input techniques and respective folders (path to folder with SINEX files):"
        )

        ## VLBI
        self.cb_VLBI = QCheckBox("VLBI")
        self.cb_VLBI.toggled.connect(lambda: write_gui_settings())

        self.path_VLBI = FileSelect(write_gui_settings, get_function=get_folder)
        self.cb_VLBI.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_VLBI.isChecked(),
                self.path_VLBI.edit,
                self.path_VLBI.load,
            )
        )

        ## SLR
        self.cb_SLR = QCheckBox("SLR")
        self.cb_SLR.toggled.connect(lambda: write_gui_settings())

        self.path_SLR = FileSelect(write_gui_settings, get_function=get_folder)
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
        grid_layout.addWidget(self.label_path_in, 0, 0)

        grid_layout.addWidget(self.cb_VLBI, 0, 1)
        grid_layout.addWidget(self.path_VLBI, 0, 2)
        grid_layout.addWidget(self.cb_SLR, 1, 1)
        grid_layout.addWidget(self.path_SLR, 1, 2)

        grid_layout.addWidget(self.label_path_out, 2, 0)
        grid_layout.addWidget(self.path_out, 2, 2, 1, 1)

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

        # inter-technique ties
        self.label_ties = QLabel(
            "Introduce ties to perform inter-technique combination:"
        )

        ## local ties
        self.cb_local_ties = QCheckBox("local ties")
        self.cb_local_ties.toggled.connect(lambda: write_gui_settings())

        self.path_local_ties = FileSelect(write_gui_settings, get_function=get_folder)
        self.cb_local_ties.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_local_ties.isChecked(),
                self.path_local_ties.edit,
                self.path_local_ties.load,
            )
        )

        ## global ties
        self.cb_global_ties = QCheckBox(
            "global ties ... Not available yet - coming soon!"
        )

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
            lambda: display_warning_button_checked(
                self.cb_max_variance.isChecked(), self.max_variance_warning
            )
        )
        add_connect_radiobutton(write_gui_settings, self.cb_max_variance)

        # estimate backward solution
        self.cb_bws = QCheckBox(
            "Perform a backward solution (calculate session-wise reduced parameters)"
        )

        self.label_bws_out = QLabel("... generate output files for:  ")

        ## generate TRF output
        self.cb_out_bws_trf = QCheckBox("station coordinates")
        ## generate EOP output
        self.cb_out_bws_eop = QCheckBox("EOP")
        ## generate TRO output
        self.cb_out_bws_tropo = QCheckBox("troposphere")

        # generate TRF/CRF catalogs
        self.cb_eoxy = QCheckBox(".eoxy file")

        # generate TRF/CRF catalogs
        self.cb_catalog = QCheckBox("Generate TRF/CRF catalogs")

        # create plots
        self.cb_plot = QCheckBox("Generate plots (station/source activity and network)")

        add_connect_radiobutton(
            write_gui_settings,
            self.cb_bws,
            self.cb_out_bws_trf,
            self.cb_out_bws_eop,
            self.cb_out_bws_tropo,
            self.cb_eoxy,
            self.cb_catalog,
            self.cb_plot,
        )

        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_ties, 0, 0)
        grid_layout.addWidget(self.cb_local_ties, 0, 1)
        grid_layout.addWidget(self.path_local_ties, 0, 2, 1, 4)
        grid_layout.addWidget(self.cb_global_ties, 1, 1)

        grid_layout.addWidget(self.cb_max_variance, 2, 0)
        grid_layout.addWidget(self.max_variance, 2, 1)
        grid_layout.addWidget(self.max_variance_warning, 2, 2, 1, 3)

        grid_layout.addWidget(self.cb_bws, 3, 0)
        grid_layout.addWidget(self.label_bws_out, 3, 1)
        grid_layout.addWidget(self.cb_out_bws_trf, 3, 2)
        grid_layout.addWidget(self.cb_out_bws_tropo, 3, 3)
        grid_layout.addWidget(self.cb_out_bws_eop, 3, 4)
        grid_layout.addWidget(self.cb_eoxy, 3, 5)

        grid_layout.addWidget(self.cb_catalog, 4, 0)

        grid_layout.addWidget(self.cb_plot, 5, 0)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 1)
        grid_layout.setColumnStretch(3, 1)
        grid_layout.setColumnStretch(4, 1)
        grid_layout.setColumnStretch(5, 1)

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
