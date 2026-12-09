#!/usr/bin/env bash
# Install the photo button on the Raspberry Pi.
# Run it from the project folder, as a user with sudo (it calls sudo itself):
#   ./install.sh          # the service runs as you
#   ./install.sh sapin    # the service runs as user "sapin"
# The service user must be the one logged in on the desktop (to show photos)
# and be in the "gpio" and "video" groups (button, LED, webcam).
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
USER_NAME="${1:-$(id -un)}"
USER_ID="$(id -u "$USER_NAME")"

# --system-site-packages: use gpiozero and lgpio as shipped with
# Raspberry Pi OS (lgpio is the GPIO backend that works on a Pi 5).
if [ ! -d "$DIR/.venv" ]; then
    python3 -m venv --system-site-packages "$DIR/.venv"
fi

# The unit files are written for /opt/raspberry-pi-photo-button and user
# "philip" (uid 1000): adapt them to where and who we are.
for unit in photo-button.service photo-button-switch.service \
    photo-button-switch.timer; do
    sed -e "s|/opt/raspberry-pi-photo-button|$DIR|g" \
        -e "s|User=philip|User=$USER_NAME|" \
        -e "s|/run/user/1000|/run/user/$USER_ID|" \
        "$DIR/systemd/$unit" | sudo tee "/etc/systemd/system/$unit" >/dev/null
done

# Keep the speaker awake, or the start of the countdown sound is cut.
# Applies at the next login (or reboot) of the desktop user.
sudo mkdir -p /etc/wireplumber/wireplumber.conf.d
sudo cp "$DIR/system-config/51-no-audio-suspend.conf" /etc/wireplumber/wireplumber.conf.d/

sudo systemctl daemon-reload
# Only the timer is enabled: it starts and stops the service on schedule.
sudo systemctl enable --now photo-button-switch.timer
echo "Installed for $USER_NAME. Photos go to $(getent passwd "$USER_NAME" | cut -d: -f6)/photos."
echo "Logs: journalctl -u photo-button -f"
