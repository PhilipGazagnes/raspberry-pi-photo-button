"""
Playlist Player

Plays the files of a folder, one at a time and in turn, at fixed times of
the clock: with a 30 min interval, at hh:00 and hh:30; with an offset of
15 min too, at hh:15 and hh:45.
"""

import logging
import threading
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

from sound import SoundError, SoundInterface


def next_slot(
    now: datetime,
    interval_minutes: int,
    offset_minutes: int = 0,
) -> datetime:
    """The next time after `now` that is `offset_minutes` plus a multiple of
    the interval since midnight (interval 30: 09:00, 09:30, 10:00...;
    interval 30, offset 15: 09:15, 09:45, 10:15...)."""
    start = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(
        minutes=offset_minutes,
    )
    done = (now - start) // timedelta(minutes=interval_minutes)
    return start + timedelta(minutes=interval_minutes) * (done + 1)


def slot_number(when: datetime, interval_minutes: int, offset_minutes: int = 0) -> int:
    """How many intervals since midnight: picks the file to play.

    WHY count from midnight instead of keeping a counter?
    The service restarts every morning (and after a crash). Counting from
    the clock keeps the files alternating with no state to save.
    """
    return (when.hour * 60 + when.minute - offset_minutes) // interval_minutes


class PlaylistPlayer:
    """Background thread playing the folder's files in turn. Never raises."""

    def __init__(
        self,
        sound: SoundInterface,
        folder: Path,
        interval_minutes: int,
        offset_minutes: int = 0,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        self.sound = sound
        self.folder = folder
        self.interval_minutes = interval_minutes
        self.offset_minutes = offset_minutes
        self.clock = clock
        self.logger = logging.getLogger(__name__)
        self._stop = threading.Event()

    def start(self) -> None:
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        while True:
            when = next_slot(
                self.clock(),
                self.interval_minutes,
                self.offset_minutes,
            )
            wait = (when - self.clock()).total_seconds()
            # Event.wait returns True as soon as stop() is called: no need
            # to wait for the end of the 30 minutes to quit.
            if self._stop.wait(max(wait, 0)):
                return
            self.play_slot(when)

    def play_slot(self, when: datetime) -> bool:
        """Play the file for the slot starting at `when`.

        Returns:
            True if a file started playing, False otherwise (logged).
        """
        # Listed at each play: files added or removed count without a restart
        files = sorted(p for p in self.folder.glob("*") if p.is_file())
        if not files:
            self.logger.warning(f"Playlist folder empty or missing: {self.folder}")
            return False
        song = files[
            slot_number(when, self.interval_minutes, self.offset_minutes) % len(files)
        ]
        try:
            self.sound.play(song)
        except SoundError as e:
            self.logger.error(f"Playlist: {e}")
            return False
        self.logger.info(f"Playlist: playing {song.name}")
        return True
