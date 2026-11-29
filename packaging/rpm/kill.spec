Name:           kill
Version:        1.0
Release:        1%{?dist}
Summary:        Termina aplicaciones congeladas con un clic
License:        MIT
URL:            https://aglada.sv
Source0:        kill-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3
Requires:       python3-gobject
Requires:       gtk3
Requires:       wmctrl

%description
Kill muestra un icono en la bandeja del sistema para cerrar con un solo clic
las aplicaciones congeladas. Funciona en GNOME, Plasma y Cinnamon.
Powered by agdala 2026.

%prep
%setup -q

%build

%install
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/kill
mkdir -p %{buildroot}%{_datadir}/applications
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/256x256/apps

install -m 644 kill_app.py %{buildroot}%{_datadir}/kill/kill_app.py
install -m 644 kill-icon.svg %{buildroot}%{_datadir}/kill/kill-icon.svg
install -m 644 kill.desktop %{buildroot}%{_datadir}/applications/kill.desktop
install -m 644 kill-icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/kill.svg
install -m 644 kill.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/kill.png

cat > %{buildroot}%{_bindir}/kill-app <<'EOF'
#!/bin/sh
exec python3 %{_datadir}/kill/kill_app.py "$@"
EOF
chmod 755 %{buildroot}%{_bindir}/kill-app

%files
%{_bindir}/kill-app
%{_datadir}/kill/kill_app.py
%{_datadir}/kill/kill-icon.svg
%{_datadir}/applications/kill.desktop
%{_datadir}/icons/hicolor/scalable/apps/kill.svg
%{_datadir}/icons/hicolor/256x256/apps/kill.png

%post
update-desktop-database %{_datadir}/applications >/dev/null 2>&1 || :
gtk-update-icon-cache -f -t %{_datadir}/icons/hicolor >/dev/null 2>&1 || :

%changelog
* Sun Nov 29 2026 agdala <aglada.sv@gmail.com> - 1.0-1
- Primera version con icono en menus y cierre de apps congeladas.
