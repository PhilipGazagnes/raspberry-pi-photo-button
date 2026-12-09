"""
Service Switch

Run every minute (and at boot) by photo-button-switch.timer, as root.
During active hours: stops the service sharing the hardware, starts ours.
Outside them: stops ours, starts the other one again.

"systemctl start" on a running service and "stop" on a stopped one do
nothing, so running this every minute is safe.
"""

import logging
import subprocess
from datetime import datetime

from config.settings import (
    ACTIVE_FROM,
    ACTIVE_UNTIL,
    ACTIVE_WEEKDAYS,
    LOG_FORMAT,
    SERVICE_NAME,
    SHARED_HARDWARE_SERVICE,
)
from core import is_active


def _systemctl(action: str, service: str) -> None:
    if service:
        # check=False: a failure is logged by systemd; next minute retries
        subprocess.run(["systemctl", action, service], check=False)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    active = is_active(datetime.now(), ACTIVE_WEEKDAYS, ACTIVE_FROM, ACTIVE_UNTIL)
    # Order matters: the camera and GPIO pins must be free before the other
    # service starts.
    if active:
        _systemctl("stop", SHARED_HARDWARE_SERVICE)
        _systemctl("start", SERVICE_NAME)
    else:
        _systemctl("stop", SERVICE_NAME)
        _systemctl("start", SHARED_HARDWARE_SERVICE)


if __name__ == "__main__":
    main()
