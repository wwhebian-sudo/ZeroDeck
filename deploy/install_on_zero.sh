#!/usr/bin/env bash
# One-step installer for ZeroDeck on M5Stack CardputerZero (Raspberry Pi OS / Debian)
set -e

APP_DIR="${HOME}/ZeroDeck"
SRC_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "[ZeroDeck] Installing Python dependencies..."
sudo apt-get update -y
sudo apt-get install -y python3 python3-pil python3-pil.imagetk python3-tk \
  fonts-wqy-microhei network-manager i2c-tools || true

echo "[ZeroDeck] Copying project to ${APP_DIR}..."
mkdir -p "${APP_DIR}"
if [ "${SRC_DIR}" != "${APP_DIR}" ]; then
  cp -r "${SRC_DIR}/"* "${APP_DIR}/"
fi
chmod +x "${APP_DIR}/main.py"

echo "[ZeroDeck] Installing desktop shortcut..."
mkdir -p "${HOME}/.local/share/applications"
sed "s|__HOME__|${HOME}|g" "${APP_DIR}/deploy/zerodeck.desktop" > "${HOME}/.local/share/applications/zerodeck.desktop"

echo "[ZeroDeck] Done! Launch with:"
echo "  python3 ${APP_DIR}/main.py --fullscreen"
echo "(Optional auto-start: sudo cp ${APP_DIR}/deploy/zerodeck.service /etc/systemd/system/ && sudo systemctl enable --now zerodeck)"
