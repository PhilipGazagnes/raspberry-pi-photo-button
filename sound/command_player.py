"""
Command Player

Plays a sound file by starting an audio player program in the background.
"""

import subprocess
from pathlib import Path

from sound.interface import SoundError, SoundInterface


class CommandPlayer(SoundInterface):
    """Starts a player command and lets it run to the end of the sound."""

    def __init__(self, command: list[str]) -> None:
        """
        Args:
            command: player command line; "{sound}" is replaced by the path.
        """
        self.command = command
        self._process: subprocess.Popen[bytes] | None = None

    def play(self, sound: Path) -> None:
        """Start playing `sound`. See SoundInterface."""
        # Checked here because the player would fail silently in the
        # background: this way a missing file shows up in the logs.
        if not sound.is_file():
            raise SoundError(f"Sound file not found: {sound}")
        args = [part.replace("{sound}", str(sound)) for part in self.command]
        try:
            # Popen without wait(): the sound plays while the countdown runs.
            # The handle is kept so Python can collect the process when it ends.
            self._process = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError as e:
            raise SoundError(f"Cannot start player {args[0]}: {e}") from e
