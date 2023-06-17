from typing import Callable

from PyQt5.QtWidgets import QPushButton


class Run(QPushButton):
    def __init__(self, run_callback: Callable):
        super().__init__("Run")
        self.pressed.connect(run_callback)
