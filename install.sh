#!/bin/bash
# Install launcher for Kill into the user applications menu
set -e

APP_DIR="/home/master/Escritorio/Kill"
mkdir -p "$HOME/.local/share/applications"
mkdir -p "$HOME/.local/share/icons/hicolor/scalable/apps"
cp "$APP_DIR/kill.desktop" "$HOME/.local/share/applications/kill.desktop"
cp "$APP_DIR/kill-icon.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/kill.svg"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true

echo "Kill instalado en el menú de aplicaciones (icono incluido)."
echo "Powered by agdala 2026"
