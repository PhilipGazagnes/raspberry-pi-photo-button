"""
FFmpeg Camera

Takes a still photo from a USB webcam (V4L2 device) with ffmpeg.
"""

import logging
import subprocess
from pathlib import Path

from camera.interface import CameraError, CameraInterface


class FFmpegCamera(CameraInterface):
    """USB webcam photo through an ffmpeg subprocess."""

    def __init__(
        self,
        device: str,
        resolution: str,
        fps: int,
        timeout_seconds: float,
    ) -> None:
        self.device = device
        self.resolution = resolution
        self.fps = fps
        self.timeout_seconds = timeout_seconds
        self.logger = logging.getLogger(__name__)

    def build_command(self, output_file: Path, delay_seconds: float) -> list[str]:
        """Return the ffmpeg command line (separate so tests can check it)."""
        # WHY open the camera at once and skip frames, instead of waiting
        # and then grabbing the first frame?
        # Context: a USB webcam needs ~1 s after opening to adjust exposure
        #   and white balance. Its first frames are dark or off-colour.
        # The camera streams during the whole countdown and we keep the frame
        #   that arrives when the delay is over: the countdown doubles as
        #   warm-up time, and the photo is taken on time.
        skip_frames = max(round(delay_seconds * self.fps), 0)
        return [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",  # overwrite: the file name is unique anyway
            "-f",
            "v4l2",
            "-input_format",
            "mjpeg",  # the webcam compresses to JPEG itself: light for the Pi
            "-video_size",
            self.resolution,
            "-framerate",
            str(self.fps),
            "-i",
            self.device,
            # Keep frames from number `skip_frames` on (frames count from 0)
            "-vf",
            f"select=gte(n\\,{skip_frames})",
            "-frames:v",
            "1",
            "-q:v",
            "2",  # JPEG quality, 2 (best) to 31
            str(output_file),
        ]

    def take_photo(self, output_file: Path, delay_seconds: float) -> None:
        """Take a photo `delay_seconds` after the call. See CameraInterface."""
        command = self.build_command(output_file, delay_seconds)
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds + delay_seconds,
                check=False,
            )
        except FileNotFoundError as e:
            raise CameraError("ffmpeg is not installed") from e
        except subprocess.TimeoutExpired as e:
            raise CameraError(f"ffmpeg did not finish in time: {e}") from e

        if result.returncode != 0 or not output_file.exists():
            raise CameraError(
                f"ffmpeg failed (code {result.returncode}): {result.stderr.strip()}",
            )
        self.logger.info(f"Photo saved: {output_file}")
