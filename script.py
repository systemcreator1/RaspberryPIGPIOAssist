import tkinter as tk
from tkinter import ttk,messagebox,filedialog
import time
import os
import site
import stat
import subprocess

RPI = False
SER = False
SPI = False
GLO = False
SMB = False

try:
    import RPi.GPIO as GPIO
    import spidev
    import serial
    import glob
    import smbus
    RPI = True
    SER = True
    SPI = True
    GLO = True
    SMB = True
except ModuleNotFoundError:
    messagebox.showerror("Error", "RPi is not installed or not located")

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


class RPITRUE:
    def __init__(self):
        if RPI:
            GPIO.setmode(GPIO.BCM)

    # ------------------------
    # FUNCTION: scan UART
    # ------------------------
    def scan_uart(self):
        devices = []
        ports = glob.glob("/dev/ttyAMA0") + glob.glob("/dev/ttyS0") + glob.glob("/dev/ttyUSB*")

        for port in ports:
            try:
                ser = serial.Serial(port, 9600, timeout=1)
                time.sleep(0.3)
                ser.write(b"\n")
                time.sleep(0.3)
                line = ser.readline().decode(errors="ignore").strip()
                ser.close()

                if line:
                    devices.append(f"{port}: {line}")
                else:
                    devices.append(f"{port}: Device present (no ID)")
            except:
                pass

        return devices

    # ------------------------
    # FUNCTION: scan I2C
    # ------------------------
    def scan_i2c(self):
        found = []
        try:
            bus = smbus.SMBus(1)
            for address in range(0x03, 0x77):
                try:
                    bus.read_byte(address)
                    found.append(hex(address))
                except:
                    pass
        except:
            pass
        return found

    # ------------------------
    # FUNCTION: scan SPI
    # ------------------------
    def scan_spi(self):
        found = []
        try:
            spi = spidev.SpiDev()
            spi.open(0, 0)
            spi.max_speed_hz = 50000
            try:
                spi.readbytes(1)
                found.append("SPI0 (CS0) device responding")
            except:
                pass
            spi.close()
        except:
            pass

        try:
            spi = spidev.SpiDev()
            spi.open(0, 1)
            spi.max_speed_hz = 50000
            try:
                spi.readbytes(1)
                found.append("SPI0 (CS1) device responding")
            except:
                pass
            spi.close()
        except:
            pass

        return found

    # ------------------------
    # FUNCTION: scan GPIO pins
    # ------------------------
    def scan_gpio(self):
        states = []
        for pin in range(2, 28):
            try:
                mode = GPIO.gpio_function(pin)
                if mode == GPIO.IN:
                    st = GPIO.input(pin)
                    states.append(f"GPIO {pin}: INPUT = {st}")
                elif mode == GPIO.OUT:
                    st = GPIO.input(pin)
                    states.append(f"GPIO {pin}: OUTPUT = {st}")
                else:
                    states.append(f"GPIO {pin}: ALT MODE ({mode})")
            except:
                pass
        return states

    # ------------------------
    # FUNCTION: scan cameras
    # ------------------------
    def scan_cameras(self):
        cameras = []

        # 1️⃣ Check for USB cameras
        usb_devices = glob.glob("/dev/video*")
        for dev in usb_devices:
            cameras.append(f"USB Camera: {dev}")

        # 2️⃣ Check Raspberry Pi Camera Module (CSI)
        try:
            import subprocess
            result = subprocess.run(["vcgencmd", "get_camera"], capture_output=True, text=True)
            output = result.stdout.strip()
            if "supported=1 detected=1" in output:
                cameras.append("Raspberry Pi Camera Module detected")
        except:
            pass

        return cameras



def populate_tree():
    # Clear data
    for item in tree.get_children():
        tree.delete(item)

    # Insert rows
    for dev in gpio_devices:
        tree.insert("", "end", values=(
            dev["pin"],
            dev["name"],
            dev["direction"],
            dev["state"]
        ))

#------Functions------#

def Settings():
    import os
    os.system("streamlit run MainSettings.py")

#------MainGUI------#

w=tk.Tk()
w.title("Helios Engine")
w.geometry("1000x550")

style = ttk.Style()
D = style.configure("Sidebar.TFrame", background="Grey")
#DBG = style.configure("Background.TFrame", background="Black")
MainSidebar = ttk.Frame(w, style=D)
MainSidebar.pack(side="left", fill='y', padx=10, pady=10)

SettingsStartup = tk.Button(MainSidebar, text="Experimental Settings", command=Settings)
SettingsStartup.pack()

Title = tk.Label(w, text="Helios Engine - R.Pi:Controls", font=("Ubuntu", 20), fg="white",bg="black")
Title.pack()

w.configure(background="Black")

notebook = ttk.Notebook(w)
notebook.pack(fill="both", expand=True)

style = ttk.Style()
style.configure("TNotebook.Tab", foreground="white", background="black")
style.configure("DarkGrey.TFrame", background="#333333")

# Create tab frames (IMPORTANT: do NOT overwrite them)
tab1 = ttk.Frame(notebook, style="DarkGrey.TFrame")
tab2 = ttk.Frame(notebook, style="DarkGrey.TFrame")
tab3 = ttk.Frame(notebook, style="DarkGrey.TFrame")
tab4 = ttk.Frame(notebook, style="DarkGrey.TFrame")

# Add tabs (do NOT reassign tab1/tab2 here)
notebook.add(tab1, text="GPIO connection device control")
notebook.add(tab2, text="VENV access")
#notebook.add(tab3, text="Recovery mode setup")
#notebook.add(tab4, text="Python target selector")

style.map("TNotebook.Tab",
          background=[("selected", "#555555"),
                      ("active",   "#444444")],
          foreground=[("selected", "white"),
                      ("active",   "white")])

# Add labels INTO tab frames
tk.Label(tab1, text="GPIO controls",font=("Ubuntu",20), fg="white", bg="#333333").pack()
tk.Label(tab2, text="VENV system",font=("Ubuntu",20), fg="white", bg="#333333").pack()
#tk.Label(tab3, text="Recovery mode setup",font=("Ubuntu",20), fg="white", bg="#333333").pack()
#tk.Label(tab4, text="Python GPIO pin map",font=("Ubuntu",20), fg="white", bg="#333333").pack()

tab_packages = ttk.Frame(tab2)
tab_files = ttk.Frame(tab2)
tab_modules = ttk.Frame(tab2)

tab_packages.pack(fill="both", expand=True)
tab_files.pack(fill="both", expand=True)
tab_modules.pack(fill="both", expand=True)


columns = ("Pin", "Device", "Direction", "State")
tree = ttk.Treeview(tab1, style="TNotebook.Tab",columns=columns,show="headings")

if RPI == True:
    # List pins you want to scan
    pins_to_check = list(range(2, 28))  # all usable GPIO pins

    # Setup pins as input with pull-down (safe default)
    for p in pins_to_check:
        try:
            GPIO.setup(p, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        except:
            pass

    # Setup Treeview columns
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.pack(fill="both", expand=True, padx=10, pady=10)

    # Create RPITRUE instance
    TREEDATA = RPITRUE()


    def refresh_tree():
        for item in tree.get_children():
            tree.delete(item)

        # GPIO pins
        gpio_states = TREEDATA.scan_gpio()
        for idx, state in enumerate(gpio_states):
            tree.insert("", "end", values=(idx + 2, "GPIO Pin", "Auto", state))

        # UART devices
        uart_devices = TREEDATA.scan_uart()
        for dev in uart_devices:
            tree.insert("", "end", values=("-", "UART Device", "-", dev))

        # I2C devices
        i2c_devices = TREEDATA.scan_i2c()
        for dev in i2c_devices:
            tree.insert("", "end", values=("-", "I2C Device", "-", dev))

        # SPI devices
        spi_devices = TREEDATA.scan_spi()
        for dev in spi_devices:
            tree.insert("", "end", values=("-", "SPI Device", "-", dev))

        # Cameras
        cameras = TREEDATA.scan_cameras()
        for cam in cameras:
            tree.insert("", "end", values=("-", "Camera", "-", cam))

        # Refresh every 2 seconds
        w.after(2000, refresh_tree)

    # Start auto-refresh
    refresh_tree()


else:
    gpio_devices = [
        {"pin": 17, "name": "LED", "direction": "OUT", "state": "LOW"},
        {"pin": 18, "name": "Button", "direction": "IN", "state": "HIGH"},
        {"pin": 27, "name": "Motor Driver", "direction": "OUT", "state": "LOW"},
    ]

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    tree.pack(fill="both", expand=True, padx=10, pady=10)

    # Populate once
    populate_tree()

VENV = tk.StringVar()
home = os.path.expanduser("~")
venv_list = find_virtualenvs(home)

# Create indexed list for dropdown
indexed_venvs = [f"[{i}] {path}" for i, path in enumerate(venv_list)]
options = indexed_venvs if indexed_venvs else ["No VENV found"]

# Dropdown
dropdown = tk.OptionMenu(tab2, VENV, *options)
dropdown.pack(pady=20)


import json


def ActionVENV():
    """Generate all 3 treeviews:
       1. Pip packages
       2. Filesystem + permissions
       3. Site-packages module list
    """

    # Clear old widgets
    for widget in tab_packages.winfo_children():
        widget.destroy()
    for widget in tab_files.winfo_children():
        widget.destroy()
    for widget in tab_modules.winfo_children():
        widget.destroy()

    # ----------------------------------------
    # 1️⃣ PACKAGES INSTALLED IN VENV
    # ----------------------------------------
    pkg_cols = ("Package", "Version")
    pkg_tree = ttk.Treeview(tab_packages, columns=pkg_cols, show="headings")
    pkg_tree.pack(fill="both", expand=True)

    for col in pkg_cols:
        pkg_tree.heading(col, text=col)
        pkg_tree.column(col, width=200)

    try:
        pip_output = subprocess.check_output(
            ["pip", "list", "--format=json"], text=True
        )
        packages = json.loads(pip_output)

        for pkg in packages:
            pkg_tree.insert("", "end", values=(pkg["name"], pkg["version"]))

    except Exception as e:
        pkg_tree.insert("", "end", values=("Error", str(e)))

    # ----------------------------------------
    # 2️⃣ FILESYSTEM & PERMISSIONS
    # ----------------------------------------

    file_cols = ("Name", "Type", "Permissions", "Path")
    file_tree = ttk.Treeview(tab_files, columns=file_cols, show="headings")
    file_tree.pack(fill="both", expand=True)

    for col in file_cols:
        file_tree.heading(col, text=col)
        file_tree.column(col, width=200)

    venv_path = VENV.get().split(" ", 1)[-1] if VENV.get() else os.getcwd()

    def perm_to_str(mode):
        return (
            ("r" if mode & stat.S_IRUSR else "-") +
            ("w" if mode & stat.S_IWUSR else "-") +
            ("x" if mode & stat.S_IXUSR else "-") + " | " +
            ("r" if mode & stat.S_IRGRP else "-") +
            ("w" if mode & stat.S_IWGRP else "-") +
            ("x" if mode & stat.S_IXGRP else "-") + " | " +
            ("r" if mode & stat.S_IROTH else "-") +
            ("w" if mode & stat.S_IWOTH else "-") +
            ("x" if mode & stat.S_IXOTH else "-")
        )

    def insert_files(parent, path):
        try:
            entries = os.listdir(path)
        except PermissionError:
            return
        except FileNotFoundError:
            return

        for name in entries:
            full = os.path.join(path, name)

            try:
                st = os.stat(full)
                perms = perm_to_str(st.st_mode)
            except:
                perms = "---"

            if os.path.isdir(full):
                node = file_tree.insert(
                    parent,
                    "end",
                    values=(name, "Directory", perms, full)
                )
                # Recursive: insert subdirectories
                insert_files(node, full)

            else:
                file_tree.insert(
                    parent,
                    "end",
                    values=(name, "File", perms, full)
                )
    root_node = file_tree.insert(
        "",
        "end",
        values=(os.path.basename(venv_path), "VENV ROOT", "---", venv_path),
    )

    insert_files(root_node, venv_path)

    # ----------------------------------------
    # 3️⃣ SITE-PACKAGES MODULE LIST
    # ----------------------------------------

    module_cols = ("Module Name",)
    module_tree = ttk.Treeview(tab_modules, columns=module_cols, show="headings")
    module_tree.pack(fill="both", expand=True)

    module_tree.heading("Module Name", text="Module Name")
    module_tree.column("Module Name", width=300)

    try:
        site_paths = site.getsitepackages()
    except:
        site_paths = []

    modules = []
    for path in site_paths:
        try:
            modules.extend(os.listdir(path))
        except:
            pass

    for m in sorted(modules):
        module_tree.insert("", "end", values=(m,))


# The fixed button:
tk.Button(tab2, text="Use ENV", command=ActionVENV).pack(pady=10)

w.mainloop()