import logging
from typing import Callable

from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget

from .common import FileSelect
from .common import disable_on_button_checked
from .common import get_folder


LOGGER = logging.getLogger(__name__)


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
