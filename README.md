# Raspberry Pi Photo Button

Press the button: the orange LED blinks for 5 s while a sound plays, the USB
webcam takes a photo,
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

## Countdown sound

The sound file is not in git. Copy yours to `sounds/countdown.mp3` in the
project folder (or change `COUNTDOWN_SOUND` in `config/settings.py`):

```bash
mkdir -p /opt/raspberry-pi-photo-button/sounds
cp my-sound.mp3 /opt/raspberry-pi-photo-button/sounds/countdown.mp3
```

No file, no sound: the photo is still taken, and a warning is logged.

The first fraction of a second of a sound is lost while the player and the
speaker get going. Start the file with 1 s of silence, so the silence is lost
instead (and make `COUNTDOWN_SECONDS` long enough for the whole file):

```bash
ffmpeg -f lavfi -t 1 -i anullsrc=r=44100:cl=mono -i my-sound.mp3 \
    -filter_complex "[0:a][1:a]concat=n=2:v=0:a=1" sounds/countdown.mp3
```

`install.sh` also stops the audio output from going to sleep after 5 s of
silence (`system-config/51-no-audio-suspend.conf`). Without that, the start of
the sound is cut while a USB speaker wakes up. It applies after a reboot.

## Playlist

Every 30 minutes, on the clock (9:00, 9:30, 10:00...), the next file of
`sounds/playlist/` plays: files take turns, in alphabetical order. Only while
the service runs. Not in git either: copy your files there.

```bash
mkdir -p /opt/raspberry-pi-photo-button/sounds/playlist
cp song-1.mp3 song-2.mp3 /opt/raspberry-pi-photo-button/sounds/playlist/
```

A song can still be playing when the button is pressed: the countdown sound
then plays over it.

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
