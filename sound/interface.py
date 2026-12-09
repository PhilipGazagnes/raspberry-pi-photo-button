"""Sound contract."""

from pathlib import Path
from typing import Protocol


class SoundError(Exception):
    """The sound could not be played."""


class SoundInterface(Protocol):
    """Something that plays a sound file in the background."""

    def play(self, sound: Path) -> None:
        """Start playing `sound` and return at once (does not wait for the end).

        Raises:
            SoundError: If the file is missing or the player cannot start.
        """
        ...
