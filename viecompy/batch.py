""" This script is used to run the main.py script inside a loop to process multiple input folders using the currently
saved parameter.txt. """

import os
import subprocess
import main
import toml
import sys

# input
## path to parent folder
path2SINEXparentfolder = (
    "//hg-ig-project/VLBI2Genesis/SNX4Lisa/Network_v2/GEN_i60_N20_EOP_S"
)
exclude_folders = []
path2out = "GENESIS/2025_IAG_100/GEN_i60_N20_EOP_S/bws2cm"

# get SINEX folders within directory
folders = [
    f
    for f in os.listdir(path2SINEXparentfolder)
    if os.path.isdir(os.path.join(path2SINEXparentfolder, f))
]
folders = [f for f in folders if f not in exclude_folders]

num_folders = len(folders)
counter_failed = 0

for i_folder, folder in enumerate(folders):
    print(f"{i_folder+1} of {num_folders} - {folder} ...", end=" ")

    # read pathGS.txt
    with open("viecompy/path.txt") as f:
        paths = f.readlines()

    # update values
    for i_line, line in enumerate(paths):
        entry = line.split("=")
        if entry[0] == "VLBI_path_in":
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
        print("done!")


print(f"{counter_failed} of {num_folders} folders failed!")
