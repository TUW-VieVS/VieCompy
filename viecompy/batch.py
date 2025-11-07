""" This script is used to run the main.py script inside a loop to process multiple input folders using the currently
saved parameter.txt. """

import os
import subprocess
import main
import time
import toml
import sys

from FUNCTIONS import common

# input
## path to parent folder
path2SINEXparentfolder = ""
path2out = ""
exclude_folders = []

out = os.getcwd() / common.OUT_PATH / path2out

# get SINEX folders within directory
folders = [
    f
    for f in os.listdir(path2SINEXparentfolder)
    if os.path.isdir(os.path.join(path2SINEXparentfolder, f))
]
folders = [f for f in folders if f not in exclude_folders]

num_folders = len(folders)
counter_failed = 0

start_time = time.time()
for i_folder, folder in enumerate(folders):
    print(f"{i_folder+1} of {num_folders} - {folder} ...", end=" ")

    # read pathGS.txt
    with open("viecompy/path.txt") as f:
        paths = f.readlines()

    # update values
    for i_line, line in enumerate(paths):
        entry = line.split("=")
        if entry[0] == "vlbi_path_in":
            paths[i_line] = (
                entry[0] + '="' + path2SINEXparentfolder + "/" + folder + '"\n'
            )
        if entry[0] == "path_out":
            paths[i_line] = entry[0] + '="' + path2out + "/" + folder + '"\n'

    # save modified path.txt
    with open("viecompy/path.txt", "w") as file:
        for line in paths:
            file.write(line)

    result = subprocess.run(
        [
            sys.executable,
            os.path.join("viecompy", "main.py"),
            "--parameter_file",
            os.path.join("viecompy", "parameter.txt"),
            "--paths_file",
            os.path.join("viecompy", "path.txt"),
        ],
        cwd="C:/Users/Lkern/PycharmProjects/viecompy",  # outer folder
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    if result.returncode != 0:
        print("failed!")
        counter_failed = counter_failed + 1
    else:
        if os.path.exists(out / folder):
            if "global_estimates.txt" in os.listdir(
                out / folder
            ) or "bws_TRF_estimates.txt" in os.listdir(out / folder):
                print("done!")
            else:
                print("failed!")
                counter_failed = counter_failed + 1
        else:
            print("failed!")
            counter_failed = counter_failed + 1

print(f"{counter_failed} of {num_folders} folders failed!")
print(
    f"--- Processing %s data folders took %s seconds! ---"
    % (
        str(len(folders)),
        round((time.time() - start_time), 2),
    )
)
