import pathlib
from typing import Callable
from typing import List
from typing import Optional

import toml
from PyQt5.QtWidgets import QButtonGroup
from PyQt5.QtWidgets import QCheckBox
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QPushButton
from PyQt5.QtWidgets import QRadioButton
from PyQt5.QtWidgets import QWidget


class SingleSoftConstraint(QWidget):
    def __init__(
        self,
        parameter_name: str,
        grid_layout,
        desired_row: int,
        write_gui_settings: Callable,
    ):
        super().__init__()
        self.parameter_name = parameter_name
        self.cb_apply = QCheckBox(parameter_name)
        self.rb_rel = QRadioButton("relative")
        self.le_rel = QLineEdit("")
        self.rb_abs = QRadioButton("absolute")
        self.le_abs = QLineEdit("")

        connect_checkbox_to_widgets(
            self.cb_apply, self.rb_rel, self.le_rel, self.rb_abs, self.le_abs
        )
        add_connect_radiobutton(
            write_gui_settings, self.cb_apply, self.rb_rel, self.rb_abs
        )
        add_connect_lineedit(write_gui_settings, self.le_rel, self.le_abs)

        grid_layout.addWidget(self.cb_apply, desired_row, 0)
        grid_layout.addWidget(self.rb_rel, desired_row, 1)
        grid_layout.addWidget(self.le_rel, desired_row, 2)
        grid_layout.addWidget(self.rb_abs, desired_row, 3)
        grid_layout.addWidget(self.le_abs, desired_row, 4)
        group_together(self, self.rb_rel, self.rb_abs)

    def check(self) -> List[str]:
        errors = []
        if self.cb_apply.isChecked():
            if not exact_one_selected_of(self.rb_abs, self.rb_rel):
                errors.append("One of abs or rel constraint must be selected")
            if self.rb_rel.isChecked():
                err_msg = (
                    f"Invalid value for relative soft constraint "
                    f"({self.parameter_name})"
                )
                try:
                    cur_val = int(self.le_rel.text())
                except ValueError:
                    errors.append(err_msg)
                else:
                    # arbitrary max number (should be enough)
                    if not (0 <= cur_val <= 1e2000):
                        errors.append(err_msg)
            if self.rb_abs.isChecked():
                err_msg = (
                    f"Invalid value for absolute soft constraint "
                    f"({self.parameter_name})"
                )
                try:
                    cur_val = int(self.le_rel.text())
                except ValueError:
                    errors.append(err_msg)
                else:
                    # arbitrary max number (should be enough)
                    if not (0 <= cur_val <= 1e2000):
                        errors.append(err_msg)
        return errors


def add_connect_radiobutton(fun: Callable, *args):
    """Adds a function to the connect (callback) of a radiobutton or checkbox."""
    for a in args:
        a.toggled.connect(fun)


def add_connect_lineedit(fun: Callable, *args):
    for a in args:
        a.textChanged.connect(lambda: fun())


def exact_one_selected_of(*args):
    """Check if exactly on of args is selected (value is True) for checkboxes, radios"""
    return sum(a.isChecked() for a in args) == 1


def get_file(lineedit: QLineEdit):
    initial_directory = str(pathlib.Path(lineedit.text()).parent)
    filename = QFileDialog.getOpenFileName(None, "Select a file", initial_directory, "")

    if filename[0]:
        lineedit.setText(filename[0])


def get_folder(lineedit: QLineEdit):
    initial_directory = str(pathlib.Path(lineedit.text()))
    foldername = QFileDialog.getExistingDirectory(
        None, "Select a folder", initial_directory, QFileDialog.ShowDirsOnly
    )
    if foldername:
        lineedit.setText(foldername)


def group_together(parent, *args):
    """Groups together all objects in args into a QButtonGroup."""
    bt_group = QButtonGroup(parent)
    for a in args:
        bt_group.addButton(a)


class FileSelect(QWidget):
    """Edit text field with load button right of text field."""

    def __init__(
        self, text_change_function: Callable, get_function: Callable = get_file
    ):
        super().__init__()
        hbox = QHBoxLayout()
        self.edit = QLineEdit()
        self.edit.textChanged.connect(lambda: text_change_function())
        self.load = QPushButton("Load")
        self.load.pressed.connect(lambda le=self.edit: get_function(le))

        hbox.addWidget(self.edit)
        hbox.addWidget(self.load)
        self.setLayout(hbox)


def disable_on_button_checked(val, *args):
    """Sets all a in args to setEnabled(false) or (true)"""
    for a in args:
        a.setEnabled(val)


def connect_checkbox_to_widgets(cb: QCheckBox, *args: QWidget):
    """Connect a checkbox to disable/enable other widgets."""
    cb.stateChanged.connect(lambda: disable_on_button_checked(cb.isChecked(), *args))


def radiobuttons_to_fix_est_red(
    rb1: Optional[QRadioButton],
    rb2: Optional[QRadioButton],
    rb3: Optional[QRadioButton],
) -> int:
    """Returns
    0 if rb1 is checked
    1 if rb2 is checked
    2 if rb3 is checked
    """
    if rb1 and rb1.isChecked():
        return 0
    if rb2 and rb2.isChecked():
        return 1
    return 2


def write_to_toml(fn: str, data: dict):
    with open(fn, "w") as f:
        toml.dump(data, f)
