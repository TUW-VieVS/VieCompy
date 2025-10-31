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

        self.ties = Ties(write_gui_settings)
        vbox = QVBoxLayout()
        vbox.addWidget(self.ties)
        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        for widget_ind in range(self.layout().count()):
            errors.extend(self.layout().itemAt(widget_ind).widget().check())
        return errors


class Ties(QGroupBox):
    def __init__(self, write_gui_settings):
        super().__init__("Ties for inter-technique combination")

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

        # add widgets
        # layout
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.label_ties, 0, 0)
        grid_layout.addWidget(self.cb_local_ties, 0, 1)
        grid_layout.addWidget(self.path_local_ties, 0, 2, 1, 4)
        grid_layout.addWidget(self.cb_global_ties, 1, 1)

        self.setLayout(grid_layout)

    def check(self) -> List[str]:
        errors = []
        return errors
