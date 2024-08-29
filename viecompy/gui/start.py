import logging
from typing import List

from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget
from PyQt5 import QtGui, QtCore
import main
from FUNCTIONS import common

LOGGER = logging.getLogger(__name__)


class HyperLinkLabel(QLabel):
    def __init__(self, parent):
        super().__init__()
        self.setOpenExternalLinks(True)
        self.setParent(parent)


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
        self.resize(pixmap.width(), pixmap.height())
        vbox.addWidget(labelImage)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        return []


class Info(QGroupBox):
    def __init__(self):
        super().__init__("")

        # Thank you
        vbox = QVBoxLayout()
        label1 = QLabel("Thank you for using VieCompy!")
        font = label1.font()
        font.setPointSize(20)
        label1.setFont(font)
        label1.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # version
        text = (
            "VieCompy is still under development!\n"
            + "Software version v"
            + str(common.VieCompy["version"])
            + "\nworks for SINEX files v"
            + str(common.VieCompy["SINEX version"])
        )
        label2 = QLabel(text)
        font = label2.font()
        font.setPointSize(10)
        label2.setFont(font)
        label2.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # reference
        text = (
            "If you publish results obtained with VieCompy, please do not forget to cite us!"
            + "\n You can download the newest software version here: "
        )
        label3 = QLabel(text)
        font = label3.font()
        font.setPointSize(10)
        label3.setFont(font)
        label3.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # link
        linktemplate = "<a href={0}>{1}</a>"
        label4 = HyperLinkLabel(self)
        label4.setText(
            linktemplate.format(
                "http://hdl.handle.net/20.500.12708/191094", "Reference"
            )
            + "\t"
            + linktemplate.format("https://Google.com", "Gitlab")
        )
        font = label4.font()
        font.setPointSize(10)
        label4.setFont(font)
        label4.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        vbox.addWidget(label1)
        vbox.addWidget(label2)
        vbox.addWidget(label3)
        vbox.addWidget(label4)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        return []
