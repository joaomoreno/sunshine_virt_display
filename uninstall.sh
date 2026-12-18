#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR=/opt/sunshine-vd
SERVICE_DEST=/etc/systemd/system/sunshineVD.service
SOCKET_PATH=/tmp/sunshineVD.sock

[[ $EUID -eq 0 ]] || { echo "Run as root: sudo ./uninstall.sh"; exit 1; }

echo "==> Stopping and disabling systemd service..."
if systemctl is-active --quiet sunshineVD 2>/dev/null || systemctl is-enabled --quiet sunshineVD 2>/dev/null; then
    systemctl disable --now sunshineVD || true
fi

if [[ -f "$SERVICE_DEST" ]]; then
    echo "==> Removing systemd service file ($SERVICE_DEST)..."
    rm -f "$SERVICE_DEST"
    systemctl daemon-reload
    systemctl reset-failed 2>/dev/null || true
fi

if [[ -d "$INSTALL_DIR" ]]; then
    echo "==> Removing installation directory ($INSTALL_DIR)..."
    rm -rf "$INSTALL_DIR"
fi

if [[ -S "$SOCKET_PATH" || -f "$SOCKET_PATH" ]]; then
    echo "==> Removing socket file ($SOCKET_PATH)..."
    rm -f "$SOCKET_PATH"
fi

echo ""
echo "Sunshine Virtual Display has been successfully uninstalled."
