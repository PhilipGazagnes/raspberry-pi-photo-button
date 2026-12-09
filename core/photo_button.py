"""
Photo Button Controller

Button pressed -> LED blinks (and a sound plays) during the countdown
-> photo -> shown on screen.
"""

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol

from camera import CameraError, CameraInterface
from display import DisplayError, DisplayInterface
from sound import SoundError, SoundInterface


class LightInterface(Protocol):
    """An LED. gpiozero's LED class matches this contract as is."""

    def blink(self, on_time: float, off_time: float) -> None:
        """Start blinking in the background and return at once."""
        ...

    def off(self) -> None:
        """Stop blinking and switch off."""
        ...


@dataclass(frozen=True)
class PhotoOptions:
    """How photos are taken, named and shown."""

    photo_dir: Path
    name_format: str  # strftime format, e.g. "%Y-%m-%d_%H-%M-%S.jpg"
    countdown_seconds: float
    show_seconds: float
    blink_on_seconds: float
    blink_off_seconds: float
    countdown_sound: Path | None = None  # played when the countdown starts


class PhotoButton:
    """Runs one photo cycle per button press. Never raises: errors are logged."""

    def __init__(
        self,
        light: LightInterface,
        camera: CameraInterface,
        display: DisplayInterface,
        options: PhotoOptions,
        sound: SoundInterface | None = None,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        self.light = light
        self.camera = camera
        self.display = display
        self.sound = sound
        self.options = options
        self.clock = clock  # injected so tests can fix the time
        self.logger = logging.getLogger(__name__)
        self._busy = threading.Lock()

    def on_press(self) -> None:
        """Button callback: start a photo cycle unless one is running."""
        # WHY a lock taken without waiting, and a separate thread?
        # Context: gpiozero calls this from its own event thread. If the
        #   cycle (~4 s) ran here, presses made meanwhile would queue up and
        #   each start a new photo afterwards.
        # Here a press during a cycle finds the lock taken and is dropped,
        #   and the callback returns at once.
        if not self._busy.acquire(blocking=False):
            self.logger.info("Button pressed during a photo cycle: ignored")
            return
        threading.Thread(target=self._run_cycle, daemon=True).start()

    def _run_cycle(self) -> None:
        try:
            self.take_and_show()
        finally:
            self._busy.release()

    def take_and_show(self) -> bool:
        """Countdown, photo, show it.

        Returns:
            True if the photo was taken and shown, False otherwise.
            All errors are caught and logged.
        """
        opts = self.options
        photo = opts.photo_dir / self.clock().strftime(opts.name_format)
        try:
            opts.photo_dir.mkdir(parents=True, exist_ok=True)
            self.light.blink(
                on_time=opts.blink_on_seconds,
                off_time=opts.blink_off_seconds,
            )
            self._play_countdown_sound()
            try:
                # The camera waits for the countdown itself (see FFmpegCamera)
                self.camera.take_photo(photo, opts.countdown_seconds)
            finally:
                self.light.off()  # also when the photo failed
            self.display.show(photo, opts.show_seconds)
            return True
        except CameraError as e:
            self.logger.error(f"Photo failed: {e}")
        except DisplayError as e:
            self.logger.error(f"Photo saved but not shown: {e}")
        except Exception:
            self.logger.exception("Unexpected error in photo cycle")
        return False

    def _play_countdown_sound(self) -> None:
        """Start the countdown sound, if any. A sound problem never stops
        the photo: it is only logged."""
        if self.sound is None or self.options.countdown_sound is None:
            return
        try:
            self.sound.play(self.options.countdown_sound)
        except SoundError as e:
            self.logger.warning(f"No countdown sound: {e}")
