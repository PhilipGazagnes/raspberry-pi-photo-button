#!/usr/bin/env bash
# Install the photo button on the Raspberry Pi.
# Run it as your normal user, from the project folder (it calls sudo itself):
#   ./install.sh
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
USER_NAME="$(id -un)"
USER_ID="$(id -u)"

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

sudo systemctl daemon-reload
# Only the timer is enabled: it starts and stops the service on schedule.
sudo systemctl enable --now photo-button-switch.timer
echo "Installed. Photos go to ~/photos. Logs: journalctl -u photo-button -f"
