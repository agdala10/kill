#!/bin/bash
# Build and install the Flatpak for Kill, then export Kill.flatpak bundle.
set -e

SRC="/home/master/Escritorio/Kill"
PKG="$SRC/packaging"
FP="$PKG/flatpak"
OUT="$SRC/Kill.flatpak"

if ! command -v flatpak-builder >/dev/null 2>&1; then
    echo "flatpak-builder no está instalado."
    echo "Debian/Ubuntu: sudo apt install flatpak-builder"
    echo "Fedora:        sudo dnf install flatpak-builder"
    exit 1
fi

flatpak install -y flathub org.freedesktop.Platform//23.08 org.freedesktop.Sdk//23.08

cp "$SRC/kill_app.py" "$FP/kill_app.py"
cp "$SRC/kill-icon.svg" "$FP/kill-icon.svg"
python3 "$PKG/make_icons.py" "$SRC/kill-icon.svg" "$FP"

cd "$FP"
rm -rf build-dir repo
flatpak-builder --force-clean --repo=repo build-dir org.aglada.Kill.json
flatpak build-bundle repo "$OUT" org.aglada.Kill

echo "Bundle creado: $OUT"
echo "Para instalar: flatpak install --user $OUT"
