"""
Core Module

The photo cycle and the schedule, independent of any hardware.

Public API:
    - PhotoButton: runs one photo cycle per button press
    - PhotoOptions: how photos are taken, named and shown
    - LightInterface: LED contract (gpiozero's LED matches it)
    - is_active: whether the service should run at a given time
    - PlaylistPlayer: plays a folder's files in turn at fixed clock times
    - next_slot: next play time of a PlaylistPlayer

Usage:
    from core import PhotoButton, PhotoOptions

    app = PhotoButton(light, camera, display, options)
    button.when_pressed = app.on_press
"""

from core.photo_button import LightInterface, PhotoButton, PhotoOptions
from core.playlist import PlaylistPlayer, next_slot
from core.schedule import is_active

__all__ = [
    "LightInterface",
    "PhotoButton",
    "PhotoOptions",
    "PlaylistPlayer",
    "is_active",
    "next_slot",
]
