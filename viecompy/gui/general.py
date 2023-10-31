import logging
import os
from typing import Callable
from typing import List
import glob

from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget

from .common import add_connect_radiobutton
from .common import add_connect_lineedit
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
        super().__init__("Input/ Output folder")
        vbox = QVBoxLayout()

        # input
        widget_path_in = QWidget()
        hbox_in = QHBoxLayout()
        hbox_in.setContentsMargins(0, 0, 0, 0)
        label_path_in = QLabel("Input folder (path to folder with SINEX files):")
        self.path_in = FileSelect(write_gui_settings, get_function=get_folder)
        hbox_in.addWidget(label_path_in)
        hbox_in.addWidget(self.path_in)
        widget_path_in.setLayout(hbox_in)

        # output
        widget_path_out = QWidget()
        hbox_out = QHBoxLayout()
        hbox_out.setContentsMargins(0, 0, 0, 0)
        label_path_out = QLabel("Output folder:")
        self.path_out = QLineEdit()
        self.path_out.textChanged.connect(lambda: write_gui_settings())
        hbox_out.addWidget(label_path_out)
        hbox_out.addWidget(self.path_out)
        widget_path_out.setLayout(hbox_out)

        # max a posteriori variance
        widget_max_variance = QWidget()
        hbox_max_variance = QHBoxLayout()
        hbox_max_variance.setContentsMargins(0, 0, 0, 0)

        self.cb_max_variance = QCheckBox(
            "Exclude sessions with high a posteriori variances (select maximum value)"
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
            "Warning! It is not recommened to exclude sessions due to high RMS!"
        )
        self.max_variance_warning = QLabel(max_variance_warning, self)
        self.max_variance_warning.setStyleSheet("color: red")
        self.max_variance_warning.setVisible(False)

        self.cb_max_variance.stateChanged.connect(
            lambda: display_warning_button_checked(
                self.cb_max_variance.isChecked(), self.max_variance_warning
            )
        )

        hbox_max_variance.addWidget(self.cb_max_variance)
        hbox_max_variance.addWidget(self.max_variance)
        hbox_max_variance.addWidget(self.max_variance_warning)
        widget_max_variance.setLayout(hbox_max_variance)

        # add widgets
        vbox.addWidget(widget_path_in)
        vbox.addWidget(widget_path_out)
        vbox.addWidget(widget_max_variance)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if os.path.isdir(self.path_in.edit.text()):
            if len(glob.glob(self.path_in.edit.text() + "/*.snx")) == 0:
                errors.append("Input path includes no SINEX files!")
        else:
            errors.append("Input path is not a directory")
        if self.path_out.text() == "":
            errors.append("Output folder is not defined")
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


class Others(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Others")

        # add additional breaks
        widget_additional_breaks = QWidget()
        hbox_additional_breaks = QHBoxLayout()
        hbox_additional_breaks.setContentsMargins(0, 0, 0, 0)

        self.cb_additional_breaks = QCheckBox("Add additional breaks (select file)")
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

        # estimate backward solution
        self.cb_bws = QCheckBox(
            "Perform a backward solution (calculate session-wise reduced parameters)"
        )

        # create plots
        self.cb_plot = QCheckBox("Create plots (activity and network)")

        add_connect_radiobutton(write_gui_settings, self.cb_bws, self.cb_plot)

        vbox = QVBoxLayout()
        vbox.addWidget(widget_additional_breaks)
        vbox.addWidget(self.cb_bws)
        vbox.addWidget(self.cb_plot)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        return []
