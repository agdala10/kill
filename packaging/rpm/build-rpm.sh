#!/bin/bash
# Build an RPM package for Kill (Fedora / RHEL / openSUSE).
set -e

SRC="/home/master/Escritorio/Kill"
PKG="$SRC/packaging"
RPM="$PKG/rpm"
OUT="$SRC/kill-1.0-1.noarch.rpm"

if ! command -v rpmbuild >/dev/null 2>&1; then
    echo "rpmbuild no está instalado."
    echo "Fedora/RHEL: sudo dnf install rpm-build rpmdevtools"
    echo "openSUSE:    sudo zypper install rpm-build"
    exit 1
fi

rm -rf "$RPM/SOURCES" "$RPM/BUILD" "$RPM/RPMS" "$RPM/SRPMS" "$RPM/SPECS"
mkdir -p "$RPM/SOURCES" "$RPM/BUILD" "$RPM/RPMS" "$RPM/SRPMS" "$RPM/SPECS"

STAGE="$RPM/stage"
rm -rf "$STAGE"
mkdir -p "$STAGE/kill-1.0"
cp "$SRC/kill_app.py" "$STAGE/kill-1.0/"
cp "$PKG/kill.desktop" "$STAGE/kill-1.0/"
cp "$SRC/kill-icon.svg" "$STAGE/kill-1.0/"
python3 "$PKG/make_icons.py" "$SRC/kill-icon.svg" "$STAGE/kill-1.0/"

tar -czf "$RPM/SOURCES/kill-1.0.tar.gz" -C "$STAGE" kill-1.0
cp "$RPM/kill.spec" "$RPM/SPECS/kill.spec"

rpmbuild --define "_topdir $RPM" -ba "$RPM/SPECS/kill.spec"
find "$RPM/RPMS" -name '*.rpm' -exec cp {} "$OUT" \;
echo "Paquete creado: $OUT"
