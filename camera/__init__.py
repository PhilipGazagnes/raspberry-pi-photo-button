"""
Camera Module

Takes still photos.

Public API:
    - CameraInterface: contract
    - CameraError: raised when a photo fails
    - FFmpegCamera: USB webcam through ffmpeg

Usage:
    from camera import FFmpegCamera

    camera = FFmpegCamera("/dev/video0", "1280x720", fps=30, timeout_seconds=15)
    camera.take_photo(Path("photo.jpg"), delay_seconds=2.0)
"""

from camera.ffmpeg_camera import FFmpegCamera
from camera.interface import CameraError, CameraInterface

__all__ = ["CameraError", "CameraInterface", "FFmpegCamera"]
