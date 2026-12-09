"""
Central Configuration File

ALL configuration values live here. This is the single source of truth.
There are no secrets in this project, so there is no .env file.
"""

from datetime import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

# =============================================================================
# HARDWARE (BCM numbering: GPIO18 = physical pin 12)
# =============================================================================

GPIO_BUTTON_PIN = 18  # physical pin 12, button wired to ground
GPIO_LED_PIN = 12  # physical pin 32 (orange LED), blinks during the countdown

# WHY 50 ms? A mechanical switch "bounces" for a few ms when pressed:
# it sends several quick on/off signals. Anything inside 50 ms is ignored.
BUTTON_BOUNCE_SECONDS = 0.05

# =============================================================================
# PHOTO
# =============================================================================

# From button press to photo. Long enough for the whole countdown sound:
# 1 s of silence + 4.2 s of sound (see README), minus ~0.5 s the
# camera takes to open after the countdown (see FFmpegCamera).
COUNTDOWN_SECONDS = 5.0
BLINK_ON_SECONDS = 0.25  # LED on/off rhythm during the countdown
BLINK_OFF_SECONDS = 0.25

CAMERA_DEVICE = "/dev/video0"
CAMERA_RESOLUTION = "1280x720"  # largest size the USB webcam offers
CAMERA_FPS = 30
CAMERA_TIMEOUT_SECONDS = 15.0  # give up if ffmpeg hangs

PHOTO_DIR = Path.home() / "photos"
# File name of each photo, from the time it was taken (strftime format)
PHOTO_NAME_FORMAT = "%Y-%m-%d_%H-%M-%S.jpg"

# =============================================================================
# SCREEN
# =============================================================================

SHOW_SECONDS = 8.0  # how long the photo stays on the screen
# Command that shows one picture full screen; "{photo}" is replaced by its path.
# eom (Eye of MATE) ships with Raspberry Pi OS desktop.
# --new-instance: without it, eom hands the picture to an eom window that may
# already be open and exits at once, so we could not close it ourselves.
VIEWER_COMMAND = ["eom", "--new-instance", "--fullscreen", "{photo}"]

# =============================================================================
# SOUND
# =============================================================================

# Played when the countdown starts. Not in git (sounds/ is ignored): copy
# your own file there. Missing file = no sound (a warning is logged).
# Set to None for no sound at all.
COUNTDOWN_SOUND: Path | None = PROJECT_DIR / "sounds" / "countdown.mp3"
# Command that plays a sound; "{sound}" is replaced by its path.
# ffplay comes with ffmpeg. -nodisp: no window, -autoexit: quit at the end.
SOUND_COMMAND = ["ffplay", "-nodisp", "-autoexit", "-loglevel", "error", "{sound}"]

# Every PLAYLIST_INTERVAL_MINUTES, on the clock (30: hh:00 and hh:30), plays
# the next file of this folder (alphabetical order, in turn). Only while the
# service runs. Not in git. Empty or missing folder = nothing played.
PLAYLIST_DIR = PROJECT_DIR / "sounds" / "playlist"
PLAYLIST_INTERVAL_MINUTES = 30

# =============================================================================
# SCHEDULE (read by switch.py, run every minute by a systemd timer)
# =============================================================================

ACTIVE_WEEKDAYS = {0, 1, 2, 3, 4}  # Monday=0 ... Sunday=6
ACTIVE_FROM = time(9, 0)
ACTIVE_UNTIL = time(18, 0)

SERVICE_NAME = "photo-button.service"

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
