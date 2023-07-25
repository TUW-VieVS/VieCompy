import logging
import os
from typing import Callable
from typing import List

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
from .common import get_folder


LOGGER = logging.getLogger(__name__)


class Main(QWidget):
    def __init__(self, write_gui_settings: Callable):
        super().__init__()
        self.input = InputFiles(write_gui_settings)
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


class InputFiles(QGroupBox):
    def __init__(self, write_gui_settings: Callable):
        super().__init__("Input files")
        vbox = QVBoxLayout()

        widget_sinex = QWidget()
        hbox_sinex = QHBoxLayout()
        hbox_sinex.setContentsMargins(0, 0, 0, 0)
        label_path_sinex = QLabel("Path to folder with SINEX files")
        self.path_sinex = FileSelect(write_gui_settings, get_function=get_folder)
        hbox_sinex.addWidget(label_path_sinex)
        hbox_sinex.addWidget(self.path_sinex)
        widget_sinex.setLayout(hbox_sinex)

        widget_max_variance = QWidget()
        hbox_max_variance = QHBoxLayout()
        hbox_max_variance.setContentsMargins(0, 0, 0, 0)
        self.cb_max_variance = QCheckBox("Maximal a posteriori variance")
        self.cb_max_variance.toggled.connect(lambda: write_gui_settings())
        self.max_variance = QLineEdit()
        self.max_variance.textChanged.connect(lambda: write_gui_settings())
        self.cb_max_variance.stateChanged.connect(
            lambda: disable_on_button_checked(
                self.cb_max_variance.isChecked(),
                self.max_variance,
            )
        )
        hbox_max_variance.addWidget(self.cb_max_variance)
        hbox_max_variance.addWidget(self.max_variance)
        widget_max_variance.setLayout(hbox_max_variance)

        self.cb_backward = QCheckBox(
            "Perform backward solution for session-wise reduced parameters"
        )
        self.cb_backward.toggled.connect(lambda: write_gui_settings())

        vbox.addWidget(widget_sinex)
        vbox.addWidget(widget_max_variance)
        vbox.addWidget(self.cb_backward)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        if not os.path.isdir(self.path_sinex.edit.text()):
            errors.append("sinex path is not a directory")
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
        self.bws = QCheckBox("Estimate BWS")
        self.scale = QCheckBox("Estimate scale")
        self.dz = QCheckBox("Estimate dz")
        self.plot = QCheckBox("Create plots")

        add_connect_radiobutton(
            write_gui_settings, self.bws, self.scale, self.dz, self.plot
        )

        vbox = QVBoxLayout()
        vbox.addWidget(self.bws)
        vbox.addWidget(self.scale)
        vbox.addWidget(self.dz)
        vbox.addWidget(self.plot)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        return []
