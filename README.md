# VieCompy 
Vienna Global Solution and Combination Software - written in Python 

Author: Lisa Maria Kern

Contact: lisa.kern@tuwien.ac.at

# References
Kern, L. M., Krasna, H., Böhm, J., Nothnagel, A. G., & Madzak, M. (2023). Vienna Combination Software - VieCompy. In R. Haas, Schroth Eva, & A. Neidhardt (Eds.), Proceedings of the 26th European VLBI Group for Geodesy and Astrometry Working Meeting (pp. 92–95). http://hdl.handle.net/20.500.12708/191094

Kern, L. (2025). VLBI global solutions for reference frame studies and observations to satellites [Dissertation, Technische Universität Wien]. reposiTUm. https://doi.org/10.34726/hss.2025.106247

# License
> VieCompy 
>
> Copyright (C) 2025 Lisa Maria Kern
>
> This program is free software: you can redistribute it and/or modify
> it under the terms of the GNU General Public License as published by
> the Free Software Foundation, either version 3 of the License, or
> (at your option) any later version.
>
> This program is distributed in the hope that it will be useful,
> but WITHOUT ANY WARRANTY; without even the implied warranty of
> MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
> GNU General Public License for more details.
>
> You should have received a copy of the GNU General Public License
> along with this program.  If not, see <http://www.gnu.org/licenses/>.

# Installation and Development
## Install VieCompy
	git clone ...
	cd viecompy  # enter project directory (where this README.md is)

	# Generate and activate virtual environment
	python -m venv venv  # create virtual environment
	source venv/bin/activate  # Linux
    -- or --
    .\venv\Scripts\activate.bat  # Windows cmd
    -- or --
    .\venv\Scripts\activate.ps1  # Windows Power Shell (might require 'set-executionpolicy RemoteSigned' command)

    # Install dependencies
    pip install -r requirements.txt  # ensure active virtual environment
    pip install -e .

    # Install GMT
    # See below 'Install GMT' for details

## Install GMT
Using package pygmt requires GMT to be installed. Follow the install instructions from the official GMT webpage. If multiple
versions of GMT (eg. GMT5 and GMT6) are installed, one might run into an error like (module not found gmt.dll). in that
case, try following:

* Uninstalling one of the two (the older one)
* Add GMT_LIBRARY_PATH as Windows Path variable (value: bin folder of GMT installation)
* (In any case, 'gmt --version' must be callable from command prompt, ie on Windows the bin folder must be on PATH)

## Development

Before committing or pushing changes, format the source code and run the test scripts from the VieCompy project directory:

    black .
    python -m pytest

Both checks are also performed by the GitLab CI pipeline. Running them locally helps prevent formatting or test failures after pushing changes.

## Compatibility

This script supports SINEX files in version 2.02 and has been tested with Python 3.12.10.

## Run VieCompy

VieCompy can be run using either configuration files (parameter.txt and path.txt) and executing the main.py script or by
launching the graphical user interface (GUI, run start_gui.py). Note that the GUI also writes the current settings back to 
text files. For more details, please see CONFIGURATION.md.

# Performance Notes
To achieve maximum performance, please ensure that your IDE/VM and numerical backend settings are configured appropriately. 


