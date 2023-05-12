import copy
import logging
import logging.config

import toml
from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
import sys

import gui.configs.gui
import gui.configs.logs
from gui import file_inputs
from gui import parameters

logging.config.dictConfig(gui.configs.logs.LOGGING_CONFIG)
LOGGER = logging.getLogger(__name__)

SETTINGS_TO_CALL = {
    "QCheckBox": "{key:s}.setChecked({value:1.0f})",
    "QLineEdit": "{key:s}.setText('{value:s}')",
    "QRadioButton": "{key:s}.setChecked({value:1.0f})",
}

SETTINGS_TO_CALL_GET = {
    "QCheckBox": "{key:s}.isChecked()",
    "QLineEdit": "{key:s}.text()",
    "QRadioButton": "{key:s}.isChecked()",
}


if __name__ == "__main__":

    class Window(QMainWindow):
        def __init__(self):
            super().__init__()

            self.setGeometry(300, 200, 1000, 800)
            self.setWindowTitle("Vienna VLBI Software - VieCompyne")
            self.current_gui_settings = copy.deepcopy(gui.configs.gui.GUI_DEFAULTS)
            # central_widget = QWidget()
            # central_layout = QVBoxLayout()
            # central_layout.addWidget(file_inputs.groupbox())
            # central_layout.addWidget(plots.button_random())
            self.tab_param = parameters.Main(self.write_gui_settings)
            self.tab_input = file_inputs.InputFiles(self.write_gui_settings)
            self.tabs = QTabWidget()
            self.tabs.addTab(self.tab_input, "File inputs")
            self.tabs.addTab(self.tab_param, "Parameterization")

            self.setCentralWidget(self.tabs)

            try:
                gui_settings = toml.load(gui.configs.gui.GUI_SETTINGS_FILE)
            except FileNotFoundError:
                gui_settings = {}
            self.load_gui_settings(gui_settings, defaults=gui.configs.gui.GUI_DEFAULTS)

        def load_gui_settings(self, settings: dict, defaults: dict = None):
            LOGGER.debug("Loading gui settings")
            # make empty settings (if gui settings file not exist) work -> add defaults
            dict_with_defaults = {**defaults, **settings}
            for widget_type, settings_to_call in SETTINGS_TO_CALL.items():
                for k, v in dict_with_defaults[widget_type].items():
                    call = settings_to_call.format(key=k, value=v)
                    try:
                        eval(call)
                    except Exception as e:
                        LOGGER.debug(
                            f"Failing to assign gui setting {k} on {v} with {call}. "
                            f"Try defaults? {'Yes' if defaults else 'No'}"
                        )
                        if defaults:
                            try:
                                call = settings_to_call.format(
                                    k, defaults[widget_type][k]
                                )
                                eval(call)
                            except Exception as e:
                                LOGGER.warning(f"Failing to assign defaults!")

        def write_gui_settings(self):
            for widget_type, vals in self.current_gui_settings.items():
                for widget_name, current_val in vals.items():
                    call = SETTINGS_TO_CALL_GET[widget_type].format(key=widget_name)
                    self.current_gui_settings[widget_type][widget_name] = eval(call)
            with open(gui.configs.gui.GUI_SETTINGS_FILE, "w") as f:
                toml.dump(self.current_gui_settings, f)

    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
