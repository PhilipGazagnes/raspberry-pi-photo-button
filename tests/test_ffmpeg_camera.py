"""FFmpeg camera tests (no real camera: subprocess is replaced)."""

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from camera import CameraError, FFmpegCamera


def make_camera() -> FFmpegCamera:
    return FFmpegCamera("/dev/video0", "1280x720", fps=30, timeout_seconds=15)


def test_skips_the_frames_of_the_countdown(tmp_path: Path) -> None:
    command = make_camera().build_command(tmp_path / "p.jpg", delay_seconds=2.0)

    assert "select=gte(n\\,60)" in command  # 2 s x 30 fps
    assert command[-1] == str(tmp_path / "p.jpg")


def test_failure_raises_camera_error(tmp_path: Path) -> None:
    failed = subprocess.CompletedProcess([], returncode=1, stderr="No such device")
    with (
        patch("subprocess.run", return_value=failed),
        pytest.raises(CameraError, match="No such device"),
    ):
        make_camera().take_photo(tmp_path / "p.jpg", delay_seconds=2.0)


def test_hang_raises_camera_error(tmp_path: Path) -> None:
    hang = subprocess.TimeoutExpired("ffmpeg", 17)
    with (
        patch("subprocess.run", side_effect=hang),
        pytest.raises(CameraError, match="in time"),
    ):
        make_camera().take_photo(tmp_path / "p.jpg", delay_seconds=2.0)
