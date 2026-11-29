#!/bin/bash
# Register the Kill AppImage in the user's application menu with its icon.
# Works for GNOME, KDE Plasma and Cinnamon (hicolor icon theme).
set -e

APPIMAGE="${1:-/home/master/Escritorio/Kill/Kill-x86_64.AppImage}"

if [ ! -f "$APPIMAGE" ]; then
    echo "No encontré el AppImage: $APPIMAGE"
    exit 1
fi

APP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor"
mkdir -p "$APP_DIR"
mkdir -p "$ICON_DIR/scalable/apps"
mkdir -p "$ICON_DIR/256x256/apps"

# Extract icon files from the AppImage itself (no external dependencies needed).
EXTRACT_DIR="$(mktemp -d)"
( cd "$EXTRACT_DIR" && "$APPIMAGE" --appimage-extract >/dev/null 2>&1 )

cp "$EXTRACT_DIR/squashfs-root/kill.png" "$ICON_DIR/256x256/apps/kill.png"
cp "$EXTRACT_DIR/squashfs-root/kill.svg" "$ICON_DIR/scalable/apps/kill.svg"
rm -rf "$EXTRACT_DIR"

cat > "$APP_DIR/kill-appimage.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Kill
GenericName=Kill Frozen Apps
Comment=Termina aplicaciones congeladas con un clic - Powered by agdala 2026
Exec=$APPIMAGE
Icon=kill
Terminal=false
Categories=Utility;
StartupNotify=false
EOF
chmod 644 "$APP_DIR/kill-appimage.desktop"

update-desktop-database "$APP_DIR" 2>/dev/null || true
gtk-update-icon-cache -f -t "$ICON_DIR" 2>/dev/null || true

echo "Kill (AppImage) registrado en el menú con su icono."
echo "Lanzador: $APP_DIR/kill-appimage.desktop"
