# viecompyne - Vienna Global Solution
Written in python. 2023.
## Install
    git clone ...
    cd viecompyne  # enter project directory (where this README.md is)
    python -m venv venv  # create virtual environment

    # Activate virtual environment
    source venv/bin/activate  # Linux
    -- or --
    .\venv\Scripts\activate.bat  # Windows cmd
    -- or --
    .\venv\Scripts\activate.ps1  # Windows Power Shell (might require 'set-executionpolicy RemoteSigned' command)

    # Install dependencies
    pip install -r requirements.txt  # Ensure active virtual environment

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
viecompyne/main.py is an argparse script: If in the (most upper) project path, do
following to get the script's documentation.

    python viecompyne/main.py --help

### Run GUI

    python viecompyne/start_gui.py
 