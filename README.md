# Kill — Mata aplicaciones congeladas de un solo clic

> **Powered by agdala 2026** · [Sitio web](https://agdala10.github.io/kill/) · [Descargas](https://github.com/agdala10/kill/releases/latest)

`Kill` es una utilidad ligera para **Linux** que vive en la bandeja del sistema y cierra
**con un solo clic** las aplicaciones que se han congelado o dejado de responder.
Funciona en **GNOME**, **KDE Plasma**, **Cinnamon** y cualquier escritorio X11.

---

## ¿Para qué sirve?

Cuando una aplicación se cuelga (el_cursor no responde, la ventana se pone en blanco,
el proceso deja de contestar), lo habitual es abrir un terminal, buscar el PID y
ejecutar `kill -9`, o recurrir a `Ctrl+Alt+Supr`. **Kill** hace exactamente eso, pero
con un icono: detecta los procesos en estado **congelado** y les envía `SIGKILL`.

Casos típicos:

- Un navegador (Firefox/Chrome) que dejó de responder al cerrar una pestaña pesada.
- Un editor o IDE que se quedó "en pensamiento" y no cierra.
- Procesos en estado **D** (uninterruptible sleep) que bloquean la sesión.
- Apps que se niegan a cerrar desde el botón «X».

---

## ¿Cómo funciona? (en detalle)

1. **Detección.** Kill recorre `/proc` (o usa `psutil` si está disponible) y lee el
   estado de cada proceso. Busca dos estados problemáticos:
   - `T` — *stopped* (proceso detenido).
   - `D` — *uninterruptible sleep* / disk sleep (proceso esperando E/S y que no
     responde a señales normales).

2. **Cierre.** A cada proceso detectado le envía `SIGKILL` (`os.kill(pid, signal.SIGKILL)`).
   No usa `SIGTERM`, porque una app colgada suele ignorarlo; `SIGKILL` la cierra
   de forma inmediata.

3. **Interfaz.** Muestra un icono de bandeja (AppIndicator cuando está disponible;
   `Gtk.StatusIcon` como respaldo) con menú:
   - **Kill Frozen Apps (1 clic)** — cierra todo lo detectado como congelado.
   - **Select Application...** — lista las ventanas con `wmctrl` para cerrar una
     específica manualmente.
   - **Invita a un café ☕** y **Enviar correo de agradecimiento ✉** — abren
     `mailto:aglada.sv@gmail.com`.
   - **About** — muestra *Powered by agdala 2026*.
   - **Quit** — cierra Kill.

4. **Icono en los menús.** El lanzador `.desktop` usa `Icon=kill` y el icono se
   instala en `hicolor` (SVG escalable + PNG 256×256), de modo que GNOME, Plasma y
   Cinnamon lo muestran igual. En Flatpak el icono se identifica como
   `org.aglada.Kill`. El AppImage incluye un script para registrarlo en el menú.

> Kill **no** instala servicios, **no** pide root y **no** mata procesos de otros
> usuarios: solo cierra tus propios procesos.

---

## ¿Cómo se usa?

```bash
# Modo interfaz (icono en la bandeja)
kill-app

# Modo directo / sin interfaz: cierra y sale
kill-app --kill-now

# Desde el código fuente
python3 kill_app.py
python3 kill_app.py --kill-now
```

Pasos normales:

1. Instala Kill con tu formato preferido (ver abajo).
2. Ábrelo desde el menú de aplicaciones (icono rojo con la **K**).
3. Cuando una app se congele, **clic izquierdo** en el icono de la bandeja.
4. Verás el mensaje: *«Aplicaciones cerradas: firefox (PID 4821)…»*.
5. Si prefieres elegir, **clic derecho → Select Application…** y selecciona la ventana.

---

## Instalación

| Formato | Archivo | Comando |
|---|---|---|
| **.deb** | `kill_1.0-1_all.deb` | `sudo apt install ./kill_1.0-1_all.deb` |
| **.AppImage** | `Kill-x86_64.AppImage` | `chmod +x Kill-x86_64.AppImage && ./Kill-x86_64.AppImage` |
| **.rpm** | `kill-1.0-1.noarch.rpm` | `sudo dnf install kill-1.0-1.noarch.rpm` |
| **Flatpak** | `Kill.flatpak` | `flatpak install --user Kill.flatpak` |

Si usas el **AppImage** y quieres que aparezca en el menú con su icono:

```bash
./packaging/appimage/install-menu.sh
# o: ./packaging/appimage/install-menu.sh /ruta/a/Kill-x86_64.AppImage
```

Instalación local desde el fuente (sin paquete):

```bash
./install.sh
```

---

## Estructura del proyecto

```
.
├── kill_app.py              # Aplicación principal (GTK3 + AppIndicator/StatusIcon)
├── kill-icon.svg            # Logo / icono (usado también en el sitio web)
├── kill.desktop             # Lanzador local
├── install.sh               # Instala lanzador + icono a nivel de usuario
├── packaging/
│   ├── make_icons.py         # SVG -> PNG con GdkPixbuf
│   ├── kill.desktop          # Lanzador para los paquetes
│   ├── build-all.sh          # Construye todos los instaladores posibles
│   ├── deb/build-deb.sh      # Genera el .deb
│   ├── rpm/kill.spec         # Receta RPM + build-rpm.sh
│   ├── appimage/             # AppDir, AppRun, build y install-menu.sh
│   └── flatpak/              # org.aglada.Kill.json + build-flatpak.sh
└── docs/                     # Sitio web de GitHub Pages
    ├── index.html            # 7 secciones, HTML5
    ├── styles.css            # CSS moderno, tema oscuro
    ├── script.js             # three.js, split text, botones magnéticos, FAQ
    └── images/               # logo, menú y uso (2 capturas)
```

### Dependencias

- `python3`
- `python3-gi`, `gir1.2-gtk-3.0` (interfaz GTK3)
- *Opcional:* `gir1.2-appindicator3-0.1` o `gir1.2-ayatanaappindicator3-0.1` (mejor integración en bandeja)
- *Opcional:* `python3-psutil` (si no está, se lee `/proc`)
- *Opcional:* `wmctrl` (para «Select Application...»)

En Debian/Ubuntu/Mint:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-appindicator3-0.1 python3-psutil wmctrl
```

---

## Sitio web

La documentación visual está en [`docs/`](docs/) y se publica con GitHub Pages en
**https://agdala10.github.io/kill/**. Si aún no se ve, actívalo en
`Settings → Pages → Build and deployment → Deploy from a branch → main / docs`. Incluye:

- Fondo de partículas con **three.js**.
- Efecto **Split Text** letra por letra.
- **Botones magnéticos**.
- Tema oscuro y las 7 secciones: *hero, prueba social, beneficios, cómo funciona,
  descargas, preguntas frecuentes y llamado final*.
- Las dos imágenes: **①** Kill en el menú principal y **②** Kill cerrando apps
  congeladas.

---

## Construir los instaladores

```bash
./packaging/build-all.sh
```

Requiere `dpkg-deb`, `rpmbuild`, `appimagetool` (se descarga solo) y
`flatpak-builder`. Los archivos terminados se generan en la raíz del proyecto.

---

## Contacto y agradecimientos

Si Kill te fue útil, puedes **invitar a un café ☕** o enviar un correo de
agradecimiento a **[aglada.sv@gmail.com](mailto:aglada.sv@gmail.com)**.

Hecho con cariño para la comunidad Linux.

**Powered by agdala 2026.**
