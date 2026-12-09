"""
Core Module

The photo cycle and the schedule, independent of any hardware.

Public API:
    - PhotoButton: runs one photo cycle per button press
    - PhotoOptions: how photos are taken, named and shown
    - LightInterface: LED contract (gpiozero's LED matches it)
    - is_active: whether the service should run at a given time

Usage:
    from core import PhotoButton, PhotoOptions

    app = PhotoButton(light, camera, display, options)
    button.when_pressed = app.on_press
"""

from core.photo_button import LightInterface, PhotoButton, PhotoOptions
from core.schedule import is_active

__all__ = ["LightInterface", "PhotoButton", "PhotoOptions", "is_active"]
