# viecompy - Vienna Global Solution
Written in python. 2023.
## Install
    git clone ...
    cd viecompy  # enter project directory (where this README.md is)
    python -m venv venv  # create virtual environment

    # Activate virtual environment
    source venv/bin/activate  # Linux
    -- or --
    .\venv\Scripts\activate.bat  # Windows cmd
    -- or --
    .\venv\Scripts\activate.ps1  # Windows Power Shell (might require 'set-executionpolicy RemoteSigned' command)

    # Install dependencies
    pip install -r requirements.txt  # Ensure active virtual environment
    pip install -e .

    # Install GMT
    # See below 'Install GMT' for details

    # Run tests
    python -m pytest

### Install GMT
Using package pygmt requires GMT to be installed. Follow the install instructions from the official GMT webpage. If multiple
versions of GMT (eg. GMT5 and GMT6) are installed, one might run into an error like (module not found gmt.dll). in that
case, try following:

* Uninstalling one of the two (the older one)
* Add GMT_LIBRARY_PATH as Windows Path variable (value: bin folder of GMT installation)
* (In any case, 'gmt --version' must be callable from command prompt, ie on Windows the bin folder must be on PATH)

## Run
viecompy/main.py is an argparse script: If in the (most upper) project path, do
following to get the script's documentation.

    python viecompy/main.py --help

### Run GUI

    python viecompy/start_gui.py

# Developer docs

## GUI

The current settings (values of gui widgets) are saved in a file, defined in 
`gui.configs.gui.GUI_SETTINGS_FILE` (default: `viecompy/.gui_settings`).

### Add GUI object (pyqt5 widget)
For saving the gui state and allowing defaults, the object name (full variable) must be
written to the dictionary `gui.configs.gui.GUI_DEFAULTS`.
