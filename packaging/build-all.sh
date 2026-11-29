#!/bin/bash
# Build all available Kill installers. Missing build tools are skipped with a notice.
set -e

SRC="/home/master/Escritorio/Kill"

"$SRC/packaging/deb/build-deb.sh"

"$SRC/packaging/rpm/build-rpm.sh" || echo "AVISO: RPM no generado (falta rpmbuild)."

"$SRC/packaging/appimage/build-appimage.sh"

"$SRC/packaging/flatpak/build-flatpak.sh" || echo "AVISO: Flatpak no generado (falta flatpak-builder)."

echo "Archivos resultantes:"
ls -lh "$SRC"/*.deb "$SRC"/*.rpm "$SRC"/*.AppImage "$SRC"/*.flatpak 2>/dev/null || true
