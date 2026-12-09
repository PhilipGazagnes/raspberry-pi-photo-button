"""
Service Switch

Run every minute (and at boot) by photo-button-switch.timer, as root.
Starts the photo button during active hours and stops it outside them.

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
)
from core import is_active


def main() -> None:
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    active = is_active(datetime.now(), ACTIVE_WEEKDAYS, ACTIVE_FROM, ACTIVE_UNTIL)
    # check=False: a failure is logged by systemd; the next minute retries
    subprocess.run(
        ["systemctl", "start" if active else "stop", SERVICE_NAME],
        check=False,
    )


if __name__ == "__main__":
    main()
