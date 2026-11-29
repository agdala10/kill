#!/bin/bash
# Build Kill-x86_64.AppImage. Requires internet the first time to fetch appimagetool.
set -e

SRC="/home/master/Escritorio/Kill"
PKG="$SRC/packaging"
AI="$PKG/appimage"
APPDIR="$AI/AppDir"
OUT="$SRC/Kill-x86_64.AppImage"
TOOL="$AI/appimagetool-x86_64.AppImage"
URL="https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage"

rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" \
         "$APPDIR/usr/share/kill" \
         "$APPDIR/usr/share/applications" \
         "$APPDIR/usr/share/icons/hicolor/scalable/apps" \
         "$APPDIR/usr/share/icons/hicolor/256x256/apps"

cp "$SRC/kill_app.py" "$APPDIR/usr/share/kill/kill_app.py"
cp "$SRC/kill-icon.svg" "$APPDIR/usr/share/kill/kill-icon.svg"
cp "$PKG/kill.desktop" "$APPDIR/usr/share/applications/kill.desktop"
cp "$SRC/kill-icon.svg" "$APPDIR/usr/share/icons/hicolor/scalable/apps/kill.svg"
python3 "$PKG/make_icons.py" "$SRC/kill-icon.svg" "$APPDIR/usr/share/icons/hicolor/256x256/apps"
cp "$PKG/kill.desktop" "$APPDIR/kill.desktop"
cp "$SRC/kill-icon.svg" "$APPDIR/kill.svg"
cp "$APPDIR/usr/share/icons/hicolor/256x256/apps/kill.png" "$APPDIR/kill.png"
cp "$AI/AppRun" "$APPDIR/AppRun"
chmod 755 "$APPDIR/AppRun"

cat > "$APPDIR/usr/bin/kill-app" <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec python3 "$HERE/../share/kill/kill_app.py" "$@"
EOF
chmod 755 "$APPDIR/usr/bin/kill-app"

export ARCH=x86_64

if [ ! -f "$TOOL" ]; then
    echo "Descargando appimagetool..."
    curl -L --fail -o "$TOOL" "$URL"
    chmod 755 "$TOOL"
fi

"$TOOL" --appimage-extract-and-run "$APPDIR" "$OUT"
echo "AppImage creado: $OUT"
