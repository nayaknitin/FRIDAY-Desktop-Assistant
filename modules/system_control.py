
import datetime
import subprocess
import sys
import os
import shutil
import webbrowser
from pathlib import Path

import psutil


# Supported macOS applications
MAC_APPS = {
    "safari": "Safari",
    "chrome": "Google Chrome",
    "google chrome": "Google Chrome",
    "visual studio code": "Visual Studio Code",
    "vs code": "Visual Studio Code",
    "finder": "Finder",
    "calculator": "Calculator",
    "notes": "Notes",
    "calendar": "Calendar",
    "mail": "Mail"
}


# Supported Windows applications
WINDOWS_APPS = {
    "notepad": "notepad.exe",
    "notes": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "finder": "explorer.exe",
    "task manager": "Taskmgr.exe",
    "command prompt": "cmd.exe",
    "powershell": "powershell.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "visual studio code": "Code.exe",
    "vs code": "Code.exe"
}


# Select applications based on OS
APPS = (
    WINDOWS_APPS
    if sys.platform == "win32"
    else MAC_APPS
)


def battery():
    info = psutil.sensors_battery()

    if info is None:
        return "Battery information is unavailable."

    return f"Battery is at {info.percent:.0f} percent."


def cpu():
    usage = psutil.cpu_percent(interval=0.2)

    return f"CPU usage is {usage:.0f} percent."


def ram():
    usage = psutil.virtual_memory().percent

    return f"Memory usage is {usage:.0f} percent."


def clock():
    return datetime.datetime.now().strftime(
        "It is %I:%M %p."
    )


def date():
    return datetime.datetime.now().strftime(
        "Today is %A, %d %B %Y."
    )


def find_windows_app(executable):

    found = shutil.which(executable)

    if found:
        return found

    folders = [
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
        os.environ.get("LOCALAPPDATA")
    ]

    locations = [
        "Google/Chrome/Application",
        "Microsoft/Edge/Application",
        "Microsoft VS Code",
        "Programs/Microsoft VS Code",
        "Programs/Google/Chrome/Application"
    ]

    for folder in folders:

        if not folder:
            continue

        for location in locations:

            candidate = (
                Path(folder) / location / executable
            )

            if candidate.is_file():
                return str(candidate)

    return None


def open_app(name):

    name = name.strip().lower()

    if name in ("browser", "default browser"):

        opened = webbrowser.open(
            "https://www.google.com"
        )

        return (
            "Opened your default browser."
            if opened
            else "Could not open the browser."
        )

    app = APPS.get(name)

    if not app:

        return (
            "Supported apps: "
            + ", ".join(APPS)
            + "."
        )

    try:

        # macOS
        if sys.platform == "darwin":

            subprocess.run(
                ["/usr/bin/open", "-a", app],
                check=True,
                timeout=5,
                capture_output=True
            )

        # Windows
        elif sys.platform == "win32":

            executable = find_windows_app(app)

            if not executable:
                return f"{name.title()} was not found."

            subprocess.Popen(
                [executable],
                shell=False
            )

        else:

            return (
                "Application launching is not "
                "supported on this operating system."
            )

        return f"Opened {name.title()}."

    except (OSError, subprocess.SubprocessError):

        return f"Could not open {name.title()}."
