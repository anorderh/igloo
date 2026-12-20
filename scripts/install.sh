#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARTIFACTS="$ROOT_DIR/artifacts"
APP_DIR="/opt/igloo"
VENV="$APP_DIR/venv"
ICON_DIR="/usr/share/icons/hicolor/512x512/apps"
DESKTOP_DIR="/usr/share/applications"

if [[ "$EUID" -eq 0 ]]; then
    echo "Run this script as your normal user. It calls sudo when needed." >&2
    exit 1
fi

bash -n "$ARTIFACTS/igloo"

echo "Creating application directory..."
sudo install -d -m 0700 -o "$(id -u)" -g "$(id -g)" "$APP_DIR"
mkdir -p "$APP_DIR/assets"

echo "Creating virtual environment..."
python3 -m venv --system-site-packages "$VENV"

echo "Installing Igloo..."
"$VENV/bin/python" -m pip install "$ROOT_DIR"
test -x "$VENV/bin/igloo"

echo "Installing launcher, icon and desktop entry..."
sudo install -m 0755 "$ARTIFACTS/igloo" /usr/bin/igloo
sudo install -D -m 0644 "$ARTIFACTS/igloo_icon.png" "$ICON_DIR/igloo_icon.png"
sudo install -D -m 0644 "$ARTIFACTS/igloo.desktop" "$DESKTOP_DIR/igloo.desktop"

echo "Igloo installed successfully. Run 'igloo' to launch."
