#!/bin/bash
# Build a Debian/Ubuntu/Mint .deb package for Kill.
set -e

SRC="/home/master/Escritorio/Kill"
PKG="$SRC/packaging"
BUILD="$PKG/deb/kill_1.0-1_all"
OUT="$SRC/kill_1.0-1_all.deb"

rm -rf "$BUILD"
mkdir -p "$BUILD/DEBIAN" \
         "$BUILD/usr/bin" \
         "$BUILD/usr/share/kill" \
         "$BUILD/usr/share/applications" \
         "$BUILD/usr/share/icons/hicolor/scalable/apps" \
         "$BUILD/usr/share/icons/hicolor/256x256/apps"

cp "$SRC/kill_app.py" "$BUILD/usr/share/kill/kill_app.py"
cp "$SRC/kill-icon.svg" "$BUILD/usr/share/kill/kill-icon.svg"
cp "$PKG/kill.desktop" "$BUILD/usr/share/applications/kill.desktop"
cp "$SRC/kill-icon.svg" "$BUILD/usr/share/icons/hicolor/scalable/apps/kill.svg"
python3 "$PKG/make_icons.py" "$SRC/kill-icon.svg" "$BUILD/usr/share/icons/hicolor/256x256/apps"

cat > "$BUILD/usr/bin/kill-app" <<'EOF'
#!/bin/sh
exec python3 /usr/share/kill/kill_app.py "$@"
EOF
chmod 755 "$BUILD/usr/bin/kill-app"

cat > "$BUILD/DEBIAN/control" <<'EOF'
Package: kill
Version: 1.0-1
Section: utils
Priority: optional
Architecture: all
Depends: python3, python3-gi, gir1.2-gtk-3.0, wmctrl
Maintainer: agdala <aglada.sv@gmail.com>
Description: Termina aplicaciones congeladas con un clic
 Kill muestra un icono en la bandeja del sistema para cerrar con un solo
 clic las aplicaciones congeladas. Funciona en GNOME, Plasma y Cinnamon.
 Powered by agdala 2026.
EOF

dpkg-deb --build "$BUILD" "$OUT"
echo "Paquete creado: $OUT"
