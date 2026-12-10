"""
Photo Button Service

Entry point run by systemd (photo-button.service). Wires the real hardware
to the photo cycle, then waits for button presses until it is stopped.
"""

import logging
import signal
import sys
from types import FrameType
from typing import Optional

from gpiozero import LED, Button

from camera import FFmpegCamera
from config.settings import (
    BLINK_OFF_SECONDS,
    BLINK_ON_SECONDS,
    BUTTON_BOUNCE_SECONDS,
    CAMERA_DEVICE,
    CAMERA_FPS,
    CAMERA_RESOLUTION,
    CAMERA_TIMEOUT_SECONDS,
    COUNTDOWN_SECONDS,
    GPIO_BUTTON_PIN,
    GPIO_LED_PIN,
    JINGLES_DIR,
    JINGLES_INTERVAL_MINUTES,
    JINGLES_OFFSET_MINUTES,
    LOG_FORMAT,
    PHOTO_DIR,
    PHOTO_NAME_FORMAT,
    SHOW_SECONDS,
    SONGS_DIR,
    SONGS_INTERVAL_MINUTES,
    SONGS_OFFSET_MINUTES,
    SOUND_COMMAND,
    VIEWER_COMMAND,
)
from core import PhotoButton, PhotoOptions, PlaylistPlayer
from display import CommandViewer
from sound import CommandPlayer


def _stop(signum: int, frame: Optional[FrameType]) -> None:
    # WHY turn SIGTERM into SystemExit?
    # "systemctl stop" sends SIGTERM. Python's default reaction is to die at
    # once, skipping "finally" blocks. SystemExit runs them, so the GPIO pins
    # are released and the LED is switched off.
    sys.exit(0)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    logger = logging.getLogger("photo-button")

    # pull_up=True: the button connects the pin to ground when pressed.
    # gpiozero picks the right GPIO backend for the Pi model (lgpio on a Pi 5).
    button = Button(
        GPIO_BUTTON_PIN,
        pull_up=True,
        bounce_time=BUTTON_BOUNCE_SECONDS,
    )
    led = LED(GPIO_LED_PIN)
    app = PhotoButton(
        light=led,
        camera=FFmpegCamera(
            CAMERA_DEVICE,
            CAMERA_RESOLUTION,
            CAMERA_FPS,
            CAMERA_TIMEOUT_SECONDS,
        ),
        display=CommandViewer(VIEWER_COMMAND),
        options=PhotoOptions(
            photo_dir=PHOTO_DIR,
            name_format=PHOTO_NAME_FORMAT,
            countdown_seconds=COUNTDOWN_SECONDS,
            show_seconds=SHOW_SECONDS,
            blink_on_seconds=BLINK_ON_SECONDS,
            blink_off_seconds=BLINK_OFF_SECONDS,
        ),
    )
    button.when_pressed = app.on_press
    # Songs at :00 and :30, jingles at :15 and :45: never two at once.
    playlists = [
        PlaylistPlayer(
            CommandPlayer(SOUND_COMMAND),
            SONGS_DIR,
            SONGS_INTERVAL_MINUTES,
            SONGS_OFFSET_MINUTES,
        ),
        PlaylistPlayer(
            CommandPlayer(SOUND_COMMAND),
            JINGLES_DIR,
            JINGLES_INTERVAL_MINUTES,
            JINGLES_OFFSET_MINUTES,
        ),
    ]
    for playlist in playlists:
        playlist.start()

    signal.signal(signal.SIGTERM, _stop)
    logger.info(f"Ready: press the button to take a photo (saved in {PHOTO_DIR})")
    try:
        signal.pause()  # sleep until a signal; button events run in threads
    finally:
        for playlist in playlists:
            playlist.stop()
        led.close()
        button.close()
        logger.info("Stopped")


if __name__ == "__main__":
    main()
