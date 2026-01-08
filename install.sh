#!/bin/bash

# Industrial Stacker Watchdog - Installation Script
# Run this as sudo on the target machine

TARGET_DIR="/opt/stacker-watchdog"

echo "Installing Stacker Watchdog Service..."

# 1. Create Directory
if [ ! -d "$TARGET_DIR" ]; then
    mkdir -p "$TARGET_DIR"
    echo "Created $TARGET_DIR"
fi

# 2. Copy Files
echo "Copying files..."
cp -r ./* "$TARGET_DIR"

# 3. Setup Virtual Environment
echo "Setting up Python Environment..."
cd "$TARGET_DIR"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 4. Install Systemd Service
echo "Configuring Systemd Service..."
cp stacker-watchdog.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable stacker-watchdog
systemctl start stacker-watchdog

echo "Installation Complete!"
echo "Service is running. Check status with: systemctl status stacker-watchdog"
echo "Logs can be viewed at: $TARGET_DIR/service.log"
