"""Playlist tests: no real time, no real audio."""

from datetime import datetime
from pathlib import Path

from core import PlaylistPlayer, next_slot
from sound import SoundError


class FakeSound:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.played: list[str] = []

    def play(self, sound: Path) -> None:
        if self.error:
            raise self.error
        self.played.append(sound.name)


def test_next_slot_is_on_the_half_hour() -> None:
    assert next_slot(datetime(2026, 12, 9, 9, 0, 1), 30) == datetime(
        2026,
        12,
        9,
        9,
        30,
    )
    assert next_slot(datetime(2026, 12, 9, 9, 30), 30) == datetime(2026, 12, 9, 10, 0)
    assert next_slot(datetime(2026, 12, 9, 23, 45), 30) == datetime(2026, 12, 10, 0, 0)


def test_next_slot_with_offset_is_on_the_quarters() -> None:
    day = datetime(2026, 12, 9)
    assert next_slot(day.replace(hour=9), 30, 15) == day.replace(hour=9, minute=15)
    assert next_slot(day.replace(hour=9, minute=15), 30, 15) == day.replace(
        hour=9,
        minute=45,
    )
    assert next_slot(day.replace(hour=23, minute=50), 30, 15) == datetime(
        2026,
        12,
        10,
        0,
        15,
    )


def test_offset_files_take_turns_from_the_first(tmp_path: Path) -> None:
    (tmp_path / "a.mp3").write_bytes(b"")
    (tmp_path / "b.mp3").write_bytes(b"")
    sound = FakeSound()
    player = PlaylistPlayer(sound, tmp_path, interval_minutes=30, offset_minutes=15)

    for hour, minute in [(9, 15), (9, 45), (10, 15)]:
        player.play_slot(datetime(2026, 12, 9, hour, minute))

    assert sound.played == ["a.mp3", "b.mp3", "a.mp3"]


def test_files_take_turns(tmp_path: Path) -> None:
    (tmp_path / "a.mp3").write_bytes(b"")
    (tmp_path / "b.mp3").write_bytes(b"")
    sound = FakeSound()
    player = PlaylistPlayer(sound, tmp_path, interval_minutes=30)

    for hour, minute in [(9, 0), (9, 30), (10, 0)]:
        player.play_slot(datetime(2026, 12, 9, hour, minute))

    assert sound.played == ["a.mp3", "b.mp3", "a.mp3"]


def test_empty_folder_or_sound_error_never_raises(tmp_path: Path) -> None:
    player = PlaylistPlayer(FakeSound(), tmp_path / "missing", interval_minutes=30)
    assert player.play_slot(datetime(2026, 12, 9, 9, 0)) is False

    (tmp_path / "a.mp3").write_bytes(b"")
    failing = PlaylistPlayer(FakeSound(SoundError("x")), tmp_path, 30)
    assert failing.play_slot(datetime(2026, 12, 9, 9, 0)) is False
