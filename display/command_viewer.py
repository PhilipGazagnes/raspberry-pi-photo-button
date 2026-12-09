"""
Command Viewer

Shows a picture by starting an image viewer program, then closing it.
"""

import logging
import subprocess
import time
from pathlib import Path

from display.interface import DisplayError, DisplayInterface


class CommandViewer(DisplayInterface):
    """Runs a viewer command for a set time, then closes it."""

    def __init__(self, command: list[str]) -> None:
        """
        Args:
            command: viewer command line; "{photo}" is replaced by the path.
        """
        self.command = command
        self.logger = logging.getLogger(__name__)

    def show(self, photo: Path, seconds: float) -> None:
        """Show the photo for `seconds`. See DisplayInterface."""
        args = [part.replace("{photo}", str(photo)) for part in self.command]
        try:
            # Popen (not run): it starts the viewer and returns at once,
            # so we decide when to close it.
            process = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError as e:
            raise DisplayError(f"Cannot start viewer {args[0]}: {e}") from e

        time.sleep(seconds)
        # terminate() asks politely (SIGTERM); kill() if it does not listen.
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
