import logging
from typing import List
from pathlib import Path

from PyQt5.QtWidgets import QGroupBox
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QVBoxLayout
from PyQt5.QtWidgets import QWidget
from PyQt5 import QtGui, QtCore, QtWidgets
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


class Logo(QtWidgets.QGroupBox):
    def __init__(self):
        super().__init__("")

        self.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding,
            QtWidgets.QSizePolicy.Expanding,
        )
        self.setMinimumSize(1, 1)

        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)

        self._logo = LogoImage("viecompy/gui/VieCompy_logo.png")
        lay.addWidget(self._logo)

    def minimumSizeHint(self):
        return QtCore.QSize(1, 1)

    def sizeHint(self):
        return QtCore.QSize(250, 150)

    def check(self) -> List[str]:
        return []


class LogoImage(QtWidgets.QWidget):
    def __init__(self, path):
        super().__init__()
        self._pixmap = QtGui.QPixmap(path)

        self.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored,
            QtWidgets.QSizePolicy.Ignored,
        )
        self.setMinimumSize(1, 1)

    def paintEvent(self, event):
        if self._pixmap.isNull():
            return

        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)

        available = self.rect().adjusted(2, 2, -2, -2)

        scaled = self._pixmap.scaled(
            available.size(),
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation,
        )

        x = available.x() + (available.width() - scaled.width()) // 2
        y = available.y() + (available.height() - scaled.height()) // 2

        painter.drawPixmap(x, y, scaled)


class Info(QGroupBox):
    def __init__(self):
        super().__init__("")

        # note
        vbox = QVBoxLayout()
        label_note1 = QLabel("Thank you for using VieCompy!")
        font = label_note1.font()
        font.setPointSize(15)
        label_note1.setFont(font)
        label_note1.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # version
        text = (
            "VieCompy is still under development!\n"
            + "Software version v"
            + str(common.VieCompy["version"])
            + "\nworks for SINEX files v"
            + str(common.VieCompy["SINEX version"])
        )
        label_note2 = QLabel(text)
        font = label_note2.font()
        font.setPointSize(10)
        label_note2.setFont(font)
        label_note2.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # reference
        text = "If you publish results obtained with VieCompy, please cite the following reference(s):"
        label_note_reference = QLabel(text)
        font = label_note_reference.font()
        font.setPointSize(10)
        label_note_reference.setFont(font)
        label_note_reference.setAlignment(
            QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter
        )

        # link
        linktemplate = "<a href={0}>{1}</a>"
        label_link_reference = HyperLinkLabel(self)
        label_link_reference.setText(
            linktemplate.format(
                "http://hdl.handle.net/20.500.12708/191094", "Kern et al (2023)"
            )
            + " \t "
            + linktemplate.format(
                "https://doi.org/10.34726/hss.2025.106247", "Kern (2025)"
            )
        )
        font = label_link_reference.font()
        font.setPointSize(10)
        label_link_reference.setFont(font)
        label_link_reference.setAlignment(
            QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter
        )

        # Gitlab
        text = "You can download the newest software version here: "
        label_note_git = QLabel(text)
        font = label_note_git.font()
        font.setPointSize(10)
        label_note_git.setFont(font)
        label_note_git.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # link
        label_link_git = HyperLinkLabel(self)
        label_link_git.setText(
            linktemplate.format(
                "https://git.geo.tuwien.ac.at/hg/vievs/viecompy", "Gitlab"
            )
        )
        font = label_link_git.font()
        font.setPointSize(10)
        label_link_git.setFont(font)
        label_link_git.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)

        # link README and LICENSE
        readme_path = Path(__file__).resolve().parents[2] / "README.md"
        readme_url = QtCore.QUrl.fromLocalFile(str(readme_path)).toString()
        config_path = Path(__file__).resolve().parents[2] / "CONFIGURATION.md"
        config_url = QtCore.QUrl.fromLocalFile(str(config_path)).toString()
        license_path = Path(__file__).resolve().parents[2] / "LICENSE"
        license_url = QtCore.QUrl.fromLocalFile(str(license_path)).toString()

        label_readme_config_license = QtWidgets.QLabel(
            f'<a href="{readme_url}">README</a> \t <a href="{config_url}">CONFIGURATION</a> \t <a href="{license_url}">LICENSE</a>'
        )
        label_readme_config_license.setOpenExternalLinks(True)
        label_readme_config_license.setAlignment(
            QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter
        )

        font = label_readme_config_license.font()
        font.setPointSize(10)
        label_readme_config_license.setFont(font)
        label_readme_config_license.setAlignment(
            QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter
        )

        vbox.addWidget(label_note1)
        vbox.addWidget(label_note2)
        vbox.addWidget(label_note_reference)
        vbox.addWidget(label_link_reference)
        vbox.addWidget(label_note_git)
        vbox.addWidget(label_link_git)
        vbox.addWidget(label_readme_config_license)

        self.setLayout(vbox)

    def check(self) -> List[str]:
        return []
