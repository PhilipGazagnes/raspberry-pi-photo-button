"""Camera contract."""

from pathlib import Path
from typing import Protocol


class CameraError(Exception):
    """The camera could not take the photo."""


class CameraInterface(Protocol):
    """Something that takes one still photo."""

    def take_photo(self, output_file: Path, delay_seconds: float) -> None:
        """Take a photo `delay_seconds` after the call and save it as JPEG.

        The call blocks until the file is written.

        Raises:
            CameraError: If the camera is missing, busy, or fails.
        """
        ...
