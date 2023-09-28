import logging
from typing import List

from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget
from PyQt5 import QtGui, QtCore
import main

LOGGER = logging.getLogger(__name__)


class Main(QWidget):
    def __init__(self):
        super().__init__()
        self.logo = Logo()
        self.info = Info()
        vbox = QVBoxLayout()
        vbox.addWidget(self.logo)
        vbox.addWidget(self.info)
        self.setLayout(vbox)

    def check(self) -> List[str]:
        errors = []
        for widget_ind in range(self.layout().count()):
            errors.extend(self.layout().itemAt(widget_ind).widget().check())
        return errors


class Logo(QGroupBox):
    def __init__(self):
        super().__init__("")

        vbox = QVBoxLayout()
        labelImage = QLabel(self)
        original_pixmap = QtGui.QPixmap("viecompy/gui/VieCompy_logo.png")
        pixmap = original_pixmap.scaled(
            1000, 600, QtCore.Qt.KeepAspectRatio, QtCore.Qt.FastTransformation
        )
        labelImage.setPixmap(pixmap)
        labelImage.setScaledContents(True)
        # self.setCentralWidget(label)
        self.resize(pixmap.width(), pixmap.height())
        vbox.addWidget(labelImage)

        self.setLayout(vbox)


class Info(QGroupBox):
    def __init__(self):
        super().__init__("")

        vbox = QVBoxLayout()
        text = (
            "Software version v"
            + str(main.VieCompy["version"])
            + "\nworks for SINEX files v"
            + str(main.VieCompy["SINEX version"])
        )
        label = QLabel(text)
        font = label.font()
        # font.setPointSize(30)
        label.setFont(font)
        label.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)
        vbox.addWidget(label)

        self.setLayout(vbox)
