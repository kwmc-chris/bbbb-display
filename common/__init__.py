"""Code shared by both displays."""

import json
import os
import re
import subprocess
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the bbbb-display folder
CACHE = os.path.join(ROOT, "cache")     # prepared recordings, downloaded poems
PHOTOS_INFO = os.path.join(ROOT, "photos_info")   # each bird's photo, and birdinfo.json (facts and photo credits)
BIRD_INFO = os.path.join(PHOTOS_INFO, "birdinfo.json")
SETTINGS = os.path.join(ROOT, "settings.toml")

_errors = {}


def log_error():
    """Print the current error in full; the same error at most once an hour."""
    text = traceback.format_exc()
    if time.time() - _errors.get(text, 0) >= 3600:
        _errors[text] = time.time()
        print("Error:\n" + text.rstrip())


def bird_info(com_name, sci_name=None):
    """The bird's entry in birdinfo.json, by BirdNET name or scientific name, or {}."""
    try:
        with open(BIRD_INFO, encoding="utf-8") as f:
            birds = json.load(f)
    except (OSError, ValueError) as e:
        print(f"Couldn't read birdinfo.json: {e}")
        return {}
    entry = birds.get(com_name)
    if not entry and sci_name:
        entry = next((e for e in birds.values() if isinstance(e, dict) and sci_name in _as_list(e.get("sci"))), None)
    return entry or {}


def _as_list(value):
    """A name or list of names, as a list."""
    return [value] if isinstance(value, str) else value or []


def switch_display():
    """Change display = "full" / "simple" in settings.toml to the other one, then restart
    the display service so it starts in that mode. The rest of settings.toml is left as it is."""
    with open(SETTINGS, encoding="utf-8") as f:
        old = f.read()
    found = re.search(r'^display\s*=\s*"(\w+)"', old, re.M)
    new = "full" if found and found.group(1) == "simple" else "simple"
    if found:
        text = old[:found.start()] + f'display = "{new}"' + old[found.end():]
    else:
        text = f'display = "{new}"\n' + old
    with open(SETTINGS, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Mode button held - restarting as the {new} display")
    result = subprocess.run(["sudo", "-n", "systemctl", "restart", "--no-block", "bbbb-display"],
                            capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Restart failed, so staying as it is: {result.stderr.strip() or result.returncode}")
        with open(SETTINGS, "w", encoding="utf-8") as f:        # put settings.toml back
            f.write(old)
