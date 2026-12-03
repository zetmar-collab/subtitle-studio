import os
import sys
from pathlib import Path


def local_data_root():
    """Per-user data folder: LOCALAPPDATA on Windows, the XDG data folder elsewhere."""
    if "LOCALAPPDATA" in os.environ:
        return Path(os.environ["LOCALAPPDATA"])
    if os.name == "nt":
        return Path.home()
    xdg = os.environ.get("XDG_DATA_HOME", "")
    return Path(xdg) if os.path.isabs(xdg) else Path.home() / ".local" / "share"


def data_dir():
    p = Path(os.environ.get("SZEPT_DATA_DIR") or local_data_root() / "Szept")
    p.mkdir(parents=True, exist_ok=True)
    return p


def resource_dir():
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
