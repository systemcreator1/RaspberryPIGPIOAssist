#------Main modules------#
import streamlit as st
import platform as p
import shutil as s
import os
from PIL import Image
import numpy as np

#------Setting Var------#
disk=s.disk_usage("/")
system=p.uname()
Dark = False
PREPDATA = {
    "RECUSR":False,
    "VENVSACCESS":False,
    "LOGS":False,
    "GPIONINFO":False,
    "RECPATH":False
}

SELETEDVENV = {'MAINENV':''}

#------Main GUI-------#
st.title("Settings")
st.header("Enter full driver/control settings")

#------Settings------#
def MAINPREPDATA():
    with open("PREPDATA.dict","w") as f:
        f.write(f"{PREPDATA}")

def FACEID(Username,Image1):
    with open(f"{Username}.png","wb") as f:
        f.write(np.array(Image1).tobytes())

def find_virtualenvs(start_path="/"):
    venvs = []
    for root, dirs, files in os.walk(start_path):
        # Linux / Mac venv
        if "bin" in dirs and os.path.isfile(os.path.join(root, "bin", "python")):
            venvs.append(root)

        # Windows venv
        if "Scripts" in dirs and os.path.isfile(os.path.join(root, "Scripts", "python.exe")):
            venvs.append(root)

        # Limit depth for performance
        if root.count(os.sep) > 6:
            dirs[:] = []  # stop deeper walk

    return venvs

PREPDATA["ExperimentationMode"] = True
st.warning("Warning, experimentation mode has been set to enabled!\n"
                   "There may be some unstable features")
#st.title("Experimentation Mode")
st.header("Experimentation Mode -- Selecting features")
REC = st.checkbox("Recovery user")
VENVACCESS = st.checkbox("Virtual environment access")
LOGFile = st.checkbox("Log all user actions")
GPIOINFO = st.checkbox("GPIO connection info")
RECPATH = st.checkbox("Recovery path")
if REC:
            PREPDATA["Recusr"] = True
            if not os.path.exists(f"{RECPATH}"):
                os.mkdir("RECUSR-Control")
                with open("RECUSR-Control/RECUSR-Control.txt", "w") as f:
                    f.write("{RECPATH-ROOT:ROOT}")
            else:
                st.warning("Recovery path already exists")
elif VENVACCESS:
            PREPDATA["VenvAccess"] = True
            home = os.path.expanduser("~")
            venv_list = find_virtualenvs(home)

            # Create indexed list
            indexed_venvs = [f"[{i}] {path}" for i, path in enumerate(venv_list)]

            VENVSELECT = st.selectbox("Select Virtual Environment", indexed_venvs)
            linux_path = os.path.join(VENVSELECT, "bin", "python")
            SELETEDVENV["MAINENV"] = VENVSELECT
elif LOGFile:
            PREPDATA["LogFile"] = True
elif GPIOINFO:
            PREPDATA["GPIOInfo"] = True
            st.success("GPIO connection info has been set to enabled")
elif RECPATH:
            PREPDATA["RecPath"] = True
            os.mkdir("RECPATH")

val = st.button("Save?")
if val:
    MAINPREPDATA()

#Preferences()
#ModelInfoCompatibility()
