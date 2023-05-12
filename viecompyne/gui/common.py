import pathlib
from typing import Callable

from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtWidgets import QPushButton
from PyQt5.QtWidgets import QWidget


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
