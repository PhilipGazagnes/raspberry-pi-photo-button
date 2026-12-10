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

# From button press to photo (the camera adds ~0.5 s to open).
COUNTDOWN_SECONDS = 3.0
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

# WHY a 30 Hz tone before each sound?
# The USB speaker switches its amplifier off when it gets no sound, and takes
#   ~1 s of real signal to switch it on again: the start of a sound was lost.
#   Silence, or zeros streamed all the time, do not wake it up.
# 2 s of a 30 Hz tone, joined to the sound with no gap, wakes it up. A small
#   speaker can hardly reproduce 30 Hz, so the tone is (almost) not heard.
# Cost: each sound starts 2 s late.
WAKE_TONE = "sine=frequency=30:duration=2:sample_rate=44100,volume=0.3"
# Both parts must have the same format to be joined
_FORMAT = "aformat=sample_rates=44100:channel_layouts=stereo"
# Command that plays a sound; "{sound}" is replaced by its path.
# ffplay comes with ffmpeg. -nodisp: no window, -autoexit: quit at the end.
# "-f lavfi" plays a filter graph: tone, then the file (amovie), joined.
# The path goes inside the graph: it must not contain : , ; ' [ ] or \
SOUND_COMMAND = [
    "ffplay",
    "-nodisp",
    "-autoexit",
    "-loglevel",
    "error",
    "-f",
    "lavfi",
    f"{WAKE_TONE},{_FORMAT}[wake];amovie={{sound}},{_FORMAT}[sound];"
    "[wake][sound]concat=v=0:a=1",
]

# Two playlists, each a folder whose files play one at a time, in turn
# (alphabetical order), then back to the first. Only while the service runs.
# Not in git. Empty or missing folder = nothing played.
# Name files with no spaces or accents (the path goes into an ffmpeg filter).
#
# Songs: every half hour, at hh:00 and hh:30. Add songs at any time.
SONGS_DIR = PROJECT_DIR / "sounds" / "songs"
SONGS_INTERVAL_MINUTES = 30
SONGS_OFFSET_MINUTES = 0
# Jingles: between the songs, at hh:15 and hh:45. With 2 files, each one
# always plays at the same minute (1-... at :15, 2-... at :45).
JINGLES_DIR = PROJECT_DIR / "sounds" / "jingles"
JINGLES_INTERVAL_MINUTES = 30
JINGLES_OFFSET_MINUTES = 15

# =============================================================================
# SCHEDULE (read by switch.py, run every minute by a systemd timer)
# =============================================================================

ACTIVE_WEEKDAYS = {0, 1, 2, 3, 4}  # Monday=0 ... Sunday=6
ACTIVE_FROM = time(9, 0)
ACTIVE_UNTIL = time(18, 0)

SERVICE_NAME = "photo-button.service"

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
