"""Viewer tests, with "sleep" standing in for the image viewer."""

import time
from pathlib import Path

import pytest

from display import CommandViewer, DisplayError


def test_viewer_is_closed_after_the_given_time(tmp_path: Path) -> None:
    viewer = CommandViewer(["sleep", "30"])  # would run 30 s if not closed

    start = time.monotonic()
    viewer.show(tmp_path / "p.jpg", seconds=0.2)

    assert time.monotonic() - start < 3


def test_missing_viewer_raises_display_error(tmp_path: Path) -> None:
    viewer = CommandViewer(["no-such-viewer-program", "{photo}"])

    with pytest.raises(DisplayError):
        viewer.show(tmp_path / "p.jpg", seconds=0.1)
