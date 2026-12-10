# Raspberry Pi Photo Button

Press the button: the orange LED blinks for 3 s, the USB webcam takes a photo,
and the photo is shown full screen for 8 s. Photos are kept in `~/photos`,
named after the time they were taken (`2026-12-09_14-19-05.jpg`).

It runs Monday to Friday, 9:00 to 18:00.

It uses the same Pi and hardware as
[raspberry-pi-video-recorder](https://github.com/PhilipGazagnes/raspberry-pi-video-recorder).
Only one program can use the camera, button and LED at a time, so the recorder
must stay disabled (`sudo systemctl disable --now recorder recorder-watchdog`).

## Hardware

| Part | GPIO (BCM) | Physical pin |
|---|---|---|
| Button (to ground) | 18 | 12 |
| Orange LED | 12 | 32 |
| USB webcam | `/dev/video0` | |
| Screen | HDMI | |
| Speaker | USB or HDMI (default audio output) | |

All of these are set in `config/settings.py`.

## Install on the Pi

Needs Raspberry Pi OS **with desktop**, automatic login to the desktop, and
screen blanking off (`sudo raspi-config` → Display Options → Screen Blanking → No).
`ffmpeg`, `eom`, `gpiozero` and `lgpio` already ship with it.

```bash
sudo mkdir -p /opt/raspberry-pi-photo-button
sudo chown "$USER": /opt/raspberry-pi-photo-button
git clone https://github.com/PhilipGazagnes/raspberry-pi-photo-button.git /opt/raspberry-pi-photo-button
cd /opt/raspberry-pi-photo-button
./install.sh            # service runs as you
./install.sh sapin      # or as another user (the one logged in on the desktop)
```

The service user needs the `gpio` and `video` groups:
`sudo usermod -aG gpio,video sapin`.

`install.sh` creates the venv, installs 3 systemd files and enables
`photo-button-switch.timer`. Every minute, and at boot, that timer runs
`switch.py`, which starts or stops the photo button for the current time.

## Playlists

Two folders of sounds, not in git (copy your files there). In each one the
files play one at a time, in turn (alphabetical order), then back to the
first. Only while the service runs. Settings: `SONGS_*` and `JINGLES_*` in
`config/settings.py`.

- `sounds/songs/`: every half hour, at :00 and :30. Add songs at any time,
  no restart needed.
- `sounds/jingles/`: in between, at :15 and :45. With 2 files, the first
  always plays at :15 and the second at :45.

Use names with no spaces or accents: the path goes into an ffmpeg filter.

```bash
cd /opt/raspberry-pi-photo-button/sounds
mkdir -p songs jingles
cp ~/a.mp3 songs/1-a.mp3     # songs: 1, 2, 3... then 1 again
cp ~/b.mp3 songs/2-b.mp3
cp ~/c.mp3 jingles/1-c.mp3   # plays at :15
cp ~/d.mp3 jingles/2-d.mp3   # plays at :45
```

Each sound is preceded by 2 s of a quiet 30 Hz tone (so it starts at
hh:15:02, not hh:15:00). The USB speaker switches its amplifier off when idle
and needs about 1 s of real signal to switch it on: without the tone, the
start of every sound was lost. See `SOUND_COMMAND` in `config/settings.py`.
File names must not contain `: , ; ' [ ]` or `\`.

`install.sh` also stops PipeWire from putting the audio output to sleep
(`system-config/51-no-audio-suspend.conf`). It applies after a reboot.

## Everyday commands

```bash
journalctl -u photo-button -f                  # live logs
systemctl status photo-button                  # is it running?
sudo systemctl stop photo-button-switch.timer  # pause the schedule (maintenance)
sudo systemctl start photo-button-switch.timer # resume it
```

While the timer runs, starting or stopping a service by hand is undone
within a minute. Stop the timer first.

## Change the schedule or timings

Edit `config/settings.py` (`ACTIVE_WEEKDAYS`, `ACTIVE_FROM`, `ACTIVE_UNTIL`,
`COUNTDOWN_SECONDS`, `SHOW_SECONDS`, ...), then
`sudo systemctl restart photo-button` if it is running. The schedule change is
picked up at the next minute.

## Development

Tests and lint need no hardware:

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
./lint.sh
```
