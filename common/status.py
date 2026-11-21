"""The footer along the bottom of both displays, and the sleeping screen.
    footer()                    ("IP 192.168.1.20", "Updated Mon 18:22", green),
                                or "Time not known" until the Pi has the time from the internet
    footer_changed()            every IP_CHECK_MINUTES: True if the IP address or clock isn't as on screen
    footer(sleeping=time)       ("", "Sleeping since Mon 18:30", red), or "Sleeping" without the time
    on_shutdown(draw)           when the Pi shuts down or reboots, run draw(time) first
    sleep(draw)                 run draw(time) now (only once), e.g. for the shutdown buttons
    wake()                      the shutdown didn't happen: allow the sleeping screen again
"""

import signal
import subprocess
import sys
import time
from datetime import datetime

from common import log_error, web

# settings
UPDATED_TEXT = "Updated %a %H:%M"           # %a = day (Mon), %H:%M = time
SLEEP_TEXT = "Sleeping since %a %H:%M"
NO_TIME_TEXT = "Time not known"             # instead of UPDATED_TEXT when the clock isn't set
SLEEP_NO_TIME_TEXT = "Sleeping"             # instead of SLEEP_TEXT when the clock isn't set
IP_CHECK_MINUTES = 10                       # how often to check the IP address and clock

GREEN, RED, BLACK = (0, 255, 0), (255, 0, 0), (0, 0, 0)

_asleep = False                             # True once the sleeping screen is shown
_shown_ip = None                            # the IP text on screen ("IP ..." or "No network")
_shown_clock = True                         # False if "Time not known" is on screen
_last_check = 0.0                           # when footer_changed() last looked


def footer(sleeping=None):
    """(left text, right text, right colour) for the bottom of the screen."""
    global _shown_ip, _shown_clock, _last_check
    if sleeping:
        return "", sleeping.strftime(SLEEP_TEXT) if clock_known() else SLEEP_NO_TIME_TEXT, RED
    _shown_ip, _shown_clock, _last_check = ip_text(), clock_known(), time.time()
    if not _shown_clock:
        return _shown_ip, NO_TIME_TEXT, BLACK
    return _shown_ip, datetime.now().strftime(UPDATED_TEXT), GREEN


def clock_known():
    """True once the Pi has set its clock from the internet. (A Pi 4 has no clock of its own,
    so until then it carries on from about when it was switched off.)"""
    try:
        result = subprocess.run(["timedatectl", "show", "-p", "NTPSynchronized", "--value"],
                                capture_output=True, text=True, timeout=5)
        return result.stdout.strip() != "no"
    except Exception:
        return True


def ip_text():
    """The IP address as shown, e.g. "IP 192.168.1.20", or "No network"."""
    ip = web.ip_address()
    return f"IP {ip}" if ip else "No network"


def footer_changed():
    """Every IP_CHECK_MINUTES: True if the IP address has changed since the screen was drawn
    (e.g. the network dropped), or the clock has been set since "Time not known" was drawn.
    Otherwise False, without checking."""
    global _last_check
    if _shown_ip is None or time.time() - _last_check < IP_CHECK_MINUTES * 60:
        return False
    _last_check = time.time()
    now = ip_text()
    if now != _shown_ip:
        print(f"Network changed ({_shown_ip} -> {now}) - updating the screen")
        return True
    if not _shown_clock and clock_known():
        print("Clock set from the internet - updating the screen")
        return True
    return False


def sleep(draw):
    """Show the sleeping screen with draw(time), unless it's already showing."""
    global _asleep
    if _asleep:
        return
    _asleep = True
    try:
        draw(datetime.now())
    except Exception:
        log_error()


def wake():
    """The Pi didn't shut down after all, so the sleeping screen can show again later."""
    global _asleep
    _asleep = False


def shutting_down():
    """True if the whole Pi is shutting down or rebooting."""
    result = subprocess.run(["systemctl", "is-system-running"], capture_output=True, text=True)
    return result.stdout.strip() == "stopping"


def on_shutdown(draw):
    """When systemd stops the display, show the sleeping screen first if the Pi is
    shutting down or rebooting. A restart (e.g. the nightly update) just stops."""
    def stop(signum, frame):
        if shutting_down():
            print("The Pi is shutting down - showing the sleeping screen")
            sleep(draw)
        sys.exit(0)
    signal.signal(signal.SIGTERM, stop)
