"""Display contract."""

from pathlib import Path
from typing import Protocol


class DisplayError(Exception):
    """The picture could not be shown."""


class DisplayInterface(Protocol):
    """Something that shows a picture for a while."""

    def show(self, photo: Path, seconds: float) -> None:
        """Show `photo` for `seconds`, then hide it. Blocks until hidden.

        Raises:
            DisplayError: If the viewer cannot be started.
        """
        ...
