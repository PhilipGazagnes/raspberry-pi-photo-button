"""
Display Module

Shows a picture on the screen for a few seconds.

Public API:
    - DisplayInterface: contract
    - DisplayError: raised when the picture cannot be shown
    - CommandViewer: runs an image viewer program, then closes it

Usage:
    from display import CommandViewer

    viewer = CommandViewer(["eom", "--new-instance", "--fullscreen", "{photo}"])
    viewer.show(Path("photo.jpg"), seconds=2.0)
"""

from display.command_viewer import CommandViewer
from display.interface import DisplayError, DisplayInterface

__all__ = ["CommandViewer", "DisplayError", "DisplayInterface"]
