#!/bin/bash
# -----------------------------------------------------------------------------
# Automated Setup Script for Raspberry Pi WebRTC Intercom Endpoint
# -----------------------------------------------------------------------------
set -e

ROOM_NUMBER=${1:-1}
BACKEND_HOST=${2:-"http://192.168.1.100:8000"}

echo "======================================================================"
echo "Installing WebRTC Patient Endpoint for Room ${ROOM_NUMBER}..."
echo "Backend URL: ${BACKEND_HOST}"
echo "======================================================================"

# 1. Update APT packages and install audio/GPIO dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv libasound2-dev portaudio19-dev python3-gpiozero libatlas-base-dev

# 2. Setup Python virtual environment
cd "$(dirname "$0")"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 3. Configure audio devices (ALSA)
sudo usermod -aG audio $USER
sudo usermod -aG gpio $USER

# 4. Generate customized systemd service
SERVICE_FILE="/etc/systemd/system/intercom-room${ROOM_NUMBER}.service"
sudo bash -c "cat > ${SERVICE_FILE}" <<EOF
[Unit]
Description=Patient Intercom Endpoint Room ${ROOM_NUMBER}
After=network-online.target sound.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
ExecStart=$(pwd)/venv/bin/python patient_endpoint.py --room room-${ROOM_NUMBER} --backend ${BACKEND_HOST} --gpio 17
Restart=always
RestartSec=4

[Install]
WantedBy=multi-user.target
EOF

# 5. Enable and start systemd service
sudo systemctl daemon-reload
sudo systemctl enable intercom-room${ROOM_NUMBER}.service
sudo systemctl restart intercom-room${ROOM_NUMBER}.service

echo "======================================================================"
echo "Patient Endpoint Room ${ROOM_NUMBER} is now running!"
echo "Check logs with: sudo journalctl -u intercom-room${ROOM_NUMBER} -f"
echo "======================================================================"
