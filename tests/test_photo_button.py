"""Photo cycle tests, with fake hardware."""

import threading
from datetime import datetime
from pathlib import Path

from camera import CameraError
from core import PhotoButton, PhotoOptions
from display import DisplayError
from sound import SoundError


class FakeLight:
    def __init__(self) -> None:
        self.events: list[str] = []

    def blink(self, on_time: float, off_time: float) -> None:
        self.events.append("blink")

    def off(self) -> None:
        self.events.append("off")


class FakeCamera:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.calls: list[tuple[Path, float]] = []
        self.release = threading.Event()  # lets a test hold the cycle open
        self.release.set()

    def take_photo(self, output_file: Path, delay_seconds: float) -> None:
        self.calls.append((output_file, delay_seconds))
        self.release.wait(timeout=5)
        if self.error:
            raise self.error
        output_file.write_bytes(b"jpeg")


class FakeDisplay:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.shown: list[tuple[Path, float]] = []

    def show(self, photo: Path, seconds: float) -> None:
        if self.error:
            raise self.error
        self.shown.append((photo, seconds))


class FakeSound:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.played: list[Path] = []

    def play(self, sound: Path) -> None:
        if self.error:
            raise self.error
        self.played.append(sound)


def make_app(
    tmp_path: Path,
    camera: FakeCamera,
    display: FakeDisplay,
    light: FakeLight,
    sound: FakeSound | None = None,
) -> PhotoButton:
    options = PhotoOptions(
        photo_dir=tmp_path / "photos",
        name_format="%Y-%m-%d_%H-%M-%S.jpg",
        countdown_seconds=2.0,
        show_seconds=3.0,
        blink_on_seconds=0.25,
        blink_off_seconds=0.25,
        countdown_sound=Path("countdown.mp3"),
    )
    return PhotoButton(
        light,
        camera,
        display,
        options,
        sound=sound,
        clock=lambda: datetime(2026, 12, 9, 10, 30, 5),
    )


def test_cycle_blinks_takes_photo_then_shows_it(tmp_path: Path) -> None:
    light, camera, display = FakeLight(), FakeCamera(), FakeDisplay()
    app = make_app(tmp_path, camera, display, light)

    assert app.take_and_show() is True

    photo = tmp_path / "photos" / "2026-12-09_10-30-05.jpg"
    assert camera.calls == [(photo, 2.0)]
    assert light.events == ["blink", "off"]
    assert display.shown == [(photo, 3.0)]


def test_camera_error_switches_led_off_and_shows_nothing(tmp_path: Path) -> None:
    light, display = FakeLight(), FakeDisplay()
    camera = FakeCamera(error=CameraError("no camera"))
    app = make_app(tmp_path, camera, display, light)

    assert app.take_and_show() is False
    assert light.events == ["blink", "off"]
    assert display.shown == []


def test_display_error_keeps_the_photo(tmp_path: Path) -> None:
    camera = FakeCamera()
    display = FakeDisplay(error=DisplayError("no screen"))
    app = make_app(tmp_path, camera, display, FakeLight())

    assert app.take_and_show() is False
    assert (tmp_path / "photos" / "2026-12-09_10-30-05.jpg").exists()


def test_press_during_a_cycle_is_ignored(tmp_path: Path) -> None:
    camera = FakeCamera()
    camera.release.clear()  # first cycle stays in take_photo
    app = make_app(tmp_path, camera, FakeDisplay(), FakeLight())

    app.on_press()
    app.on_press()  # while the first cycle runs
    camera.release.set()
    with app._busy:  # wait for the first cycle to end
        pass

    assert len(camera.calls) == 1


def test_countdown_sound_plays(tmp_path: Path) -> None:
    sound = FakeSound()
    app = make_app(tmp_path, FakeCamera(), FakeDisplay(), FakeLight(), sound)

    assert app.take_and_show() is True
    assert sound.played == [Path("countdown.mp3")]


def test_sound_error_does_not_stop_the_photo(tmp_path: Path) -> None:
    sound = FakeSound(error=SoundError("no file"))
    display = FakeDisplay()
    app = make_app(tmp_path, FakeCamera(), display, FakeLight(), sound)

    assert app.take_and_show() is True
    assert len(display.shown) == 1
