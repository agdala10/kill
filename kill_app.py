#!/usr/bin/env python3
"""Kill - termina aplicaciones congeladas con un solo clic.

Funciona en GNOME, KDE Plasma, Cinnamon y cualquier escritorio X11/Linux.
Powered by agdala 2026
"""

import os
import signal
import subprocess
import sys

try:
    import psutil
except ImportError:
    psutil = None

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_FILE = os.path.join(BASE_DIR, 'kill-icon.svg')
ICON_NAME = 'kill'
ICON_PATH = ICON_FILE if os.path.exists(ICON_FILE) else ICON_NAME
APP_ID = 'com.aglada.kill'
ABOUT = ("Kill - Termina apps congeladas\n\n"
         "Powered by agdala 2026\n"
         "Invita a un café: agdala.sv@gmail.com\n"
         "Si te gusta, envíame un correo de agradecimiento.")

# Try AppIndicator (GNOME + extension, Plasma, Cinnamon), else fall back to StatusIcon
try:
    gi.require_version('AppIndicator3', '0.1')
    from gi.repository import AppIndicator3 as AppIndicator
except (ValueError, ImportError):
    try:
        gi.require_version('AyatanaAppIndicator3', '0.1')
        from gi.repository import AyatanaAppIndicator3 as AppIndicator
    except (ValueError, ImportError):
        AppIndicator = None

# Frozen states: T = stopped, D = uninterruptible sleep (disk sleep).
FROZEN_STATE_CODES = {'T', 'D'}
PSUTIL_TO_CODE = {'stopped': 'T', 'disk-sleep': 'D', 'tracing-stop': 'T'}


def is_frozen(status):
    return status in FROZEN_STATE_CODES or PSUTIL_TO_CODE.get(status) in FROZEN_STATE_CODES


def iter_processes():
    """Yield {'pid': int, 'name': str, 'status': str} using psutil or /proc."""
    if psutil:
        for proc in psutil.process_iter(['pid', 'name', 'status']):
            try:
                yield {'pid': proc.info['pid'],
                       'name': proc.info['name'],
                       'status': proc.info['status']}
            except Exception:
                continue
    else:
        for entry in os.listdir('/proc'):
            if not entry.isdigit():
                continue
            try:
                with open(f'/proc/{entry}/stat', 'r') as handle:
                    data = handle.read()
                open_paren = data.find('(')
                close_paren = data.rfind(')')
                name = data[open_paren + 1:close_paren]
                state = data[close_paren + 2:].split()[0]
                yield {'pid': int(entry), 'name': name, 'status': state}
            except Exception:
                continue


def kill_frozen():
    """Send SIGKILL to processes in a frozen/stopped state."""
    killed = []
    for proc in iter_processes():
        try:
            if is_frozen(proc['status']):
                os.kill(proc['pid'], signal.SIGKILL)
                killed.append(f"{proc['name']} (PID {proc['pid']})")
        except (ProcessLookupError, PermissionError, OSError):
            pass
    if killed:
        return "Aplicaciones cerradas:\n" + "\n".join(killed)
    return "No hay aplicaciones congeladas en este momento."


def show_message(title, message):
    dialog = Gtk.MessageDialog(message_type=Gtk.MessageType.INFO,
                               buttons=Gtk.ButtonsType.OK, text=title)
    dialog.format_secondary_text(message)
    dialog.run()
    dialog.destroy()


class KillApp:
    def __init__(self):
        self.indicator = None
        self.tray = None
        menu = self.build_menu()

        if AppIndicator:
            self.indicator = AppIndicator.Indicator.new(
                APP_ID, ICON_PATH, AppIndicator.IndicatorCategory.SYSTEM_SERVICES)
            self.indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)
            self.indicator.set_icon_full(ICON_PATH, 'Kill')
            self.indicator.set_menu(menu)
        else:
            self.tray = Gtk.StatusIcon()
            if os.path.exists(ICON_FILE):
                self.tray.set_from_file(ICON_FILE)
            else:
                self.tray.set_from_icon_name(ICON_NAME)
            self.tray.set_tooltip_text('Kill - cerrar apps congeladas')
            self.tray.connect('activate', self.on_tray_activate)
            self.tray.connect('popup-menu', self.on_tray_popup, menu)

    def build_menu(self):
        menu = Gtk.Menu()

        kill_item = Gtk.MenuItem(label='Kill Frozen Apps (1 clic)')
        kill_item.connect('activate', lambda _: show_message('Kill', kill_frozen()))
        menu.append(kill_item)

        select_item = Gtk.MenuItem(label='Select Application...')
        select_item.connect('activate', lambda _: self.select_and_kill())
        menu.append(select_item)

        coffee_item = Gtk.MenuItem(label='Invita a un café ☕ - agdala.sv@gmail.com')
        coffee_item.connect('activate', lambda _: self.invite_coffee())
        menu.append(coffee_item)

        thanks_item = Gtk.MenuItem(label='Si te gusta, envía un correo de agradecimiento ✉')
        thanks_item.connect('activate', lambda _: self.send_thanks())
        menu.append(thanks_item)

        about_item = Gtk.MenuItem(label='About / Powered by agdala 2026')
        about_item.connect('activate', lambda _: self.show_about())
        menu.append(about_item)

        quit_item = Gtk.MenuItem(label='Quit')
        quit_item.connect('activate', lambda _: Gtk.main_quit())
        menu.append(quit_item)

        menu.show_all()
        return menu

    def on_tray_activate(self, icon):
        show_message('Kill', kill_frozen())

    def on_tray_popup(self, icon, button, time, menu):
        menu.popup(None, None, Gtk.StatusIcon.position_menu, icon, button, time)

    def select_and_kill(self):
        try:
            output = subprocess.check_output(['wmctrl', '-lp'], text=True)
        except Exception as exc:
            show_message('Error', f'No se pudo ejecutar wmctrl: {exc}')
            return

        windows = []
        for line in output.splitlines():
            parts = line.split(None, 4)
            if len(parts) >= 5:
                win_id, desktop, pid, host, title = parts
                windows.append((win_id, pid, title))

        if not windows:
            show_message('Sin ventanas', 'No se detectaron ventanas gráficas.')
            return

        dialog = Gtk.Dialog(title='Kill - Select Application', flags=0)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                           Gtk.STOCK_OK, Gtk.ResponseType.OK)
        store = Gtk.ListStore(str, str, str)
        for win_id, pid, title in windows:
            store.append([win_id, pid, title])
        tree = Gtk.TreeView(model=store)
        for index, label in enumerate(['Window', 'PID', 'Title']):
            renderer = Gtk.CellRendererText()
            column = Gtk.TreeViewColumn(label, renderer, text=index)
            tree.append_column(column)
        dialog.get_content_area().add(tree)
        dialog.set_size_request(560, 360)
        dialog.show_all()

        if dialog.run() == Gtk.ResponseType.OK:
            selection = tree.get_selection()
            model, iterator = selection.get_selected()
            if iterator:
                win_id, pid, title = model[iterator]
                try:
                    os.kill(int(pid), signal.SIGKILL)
                    show_message('Kill', f'Cerrado: {title} (PID {pid})')
                except Exception as exc:
                    show_message('Error', f'No se pudo cerrar: {exc}')
        dialog.destroy()

    def invite_coffee(self):
        email = 'aglada.sv@gmail.com'
        show_message('Invita a un café ☕', f'Gracias por apoyar Kill.\nEscríbele a: {email}')
        try:
            subprocess.Popen(['xdg-open', f'mailto:{email}'])
        except Exception:
            pass

    def send_thanks(self):
        email = 'aglada.sv@gmail.com'
        subject = 'Gracias%20Kill%20-%20aglada%202026'
        show_message('Correo de agradecimiento ✉',
                     f'¡Gracias! Si Kill te fue útil, escríbele a:\n{email}')
        try:
            subprocess.Popen(['xdg-open', f'mailto:{email}?subject={subject}'])
        except Exception:
            pass

    def show_about(self):
        about = Gtk.AboutDialog()
        about.set_program_name('Kill')
        about.set_comments(ABOUT)
        about.set_license_type(Gtk.License.MIT_X11)
        about.run()
        about.destroy()


def main():
    if '--kill-now' in sys.argv:
        print(kill_frozen())
        return
    KillApp()
    Gtk.main()


if __name__ == '__main__':
    main()
