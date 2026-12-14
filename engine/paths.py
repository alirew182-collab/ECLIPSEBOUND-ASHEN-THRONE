"""Resource and user-data path resolution.

The game is launched in three different ways:

* from source (``python main.py``) — resources live next to this package;
* as a PyInstaller one-file EXE — resources are unpacked into ``sys._MEIPASS``;
* as an Android APK (python-for-android) — resources live next to ``main.py``
  and writable storage is provided by the app's private directory.

Every module must use :func:`resource_path` for read-only game data and
:func:`user_data_dir` for anything that is written (saves, settings, logs).
Relying on the current working directory breaks the EXE when it is started
from a shortcut or from another folder.
"""

import os
import sys

APP_DIR_NAME = "Eclipsebound"

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def is_frozen():
    return bool(getattr(sys, "frozen", False))


def is_android():
    return "ANDROID_ARGUMENT" in os.environ or "ANDROID_PRIVATE" in os.environ or hasattr(sys, "getandroidapilevel")


def resource_root():
    """Directory that contains ``assets/``, ``data/`` and ``localization/``."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return meipass
    return _PROJECT_ROOT


def resource_path(*parts):
    return os.path.join(resource_root(), *parts)


def user_data_dir():
    """Writable per-user directory for saves, settings and logs."""
    override = os.environ.get("ECLIPSEBOUND_DATA_DIR")
    if override:
        path = override
    elif is_android():
        path = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), "userdata")
    elif sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        path = os.path.join(base, APP_DIR_NAME)
    elif sys.platform == "darwin":
        path = os.path.join(os.path.expanduser("~/Library/Application Support"), APP_DIR_NAME)
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
        path = os.path.join(base, APP_DIR_NAME.lower())
    os.makedirs(path, exist_ok=True)
    return path


def save_dir():
    path = os.path.join(user_data_dir(), "savegames")
    os.makedirs(path, exist_ok=True)
    return path


def legacy_save_paths():
    """Locations used by builds <= 1.0.0 (relative ``savegames`` folder)."""
    candidates = [os.path.join(_PROJECT_ROOT, "savegames", "saves.db")]
    if is_frozen():
        candidates.append(os.path.join(os.path.dirname(sys.executable), "savegames", "saves.db"))
    candidates.append(os.path.join(os.getcwd(), "savegames", "saves.db"))
    seen = []
    for c in candidates:
        c = os.path.abspath(c)
        if c not in seen:
            seen.append(c)
    return seen
