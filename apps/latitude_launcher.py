#!/usr/bin/env python3
"""LATITUDE LAUNCHER — lightweight GTK application finder for Latitude OS 2."""
import os
import subprocess
import gi
try:
    import psutil
except ImportError:
    psutil = None

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gio, Gdk, GLib

ACCENT = "#a855f7"
CSS = b"""
window { background: #0b0d15; color: #edf0ff; }
headerbar { background: #111522; border-bottom: 1px solid #29304a; }
button { background: #171d2c; color: #edf0ff; border: 1px solid #29334d; border-radius: 12px; padding: 9px; }
button:hover { background: #222b41; border-color: #a855f7; }
button.category { text-align: left; padding: 12px; }
button.category.selected { background: #2a1b40; border-color: #a855f7; }
button.app-card { min-width: 130px; min-height: 112px; background: #121827; }
entry { background: #151b2b; color: #ffffff; border: 1px solid #38415d; border-radius: 12px; padding: 13px; }
label.muted { color: #9ba7c4; }
label.brand { color: #ffffff; font-size: 23px; font-weight: 800; letter-spacing: 2px; }
"""

CATEGORIES = ["All apps", "Favorites", "Internet", "Communication", "System", "Utilities", "Multimedia", "Office"]
FAVORITES = {"Latitude Browser", "Goobert VOIP", "Latitude Files", "Latitude Terminal", "Latitude Control Center", "Latitude Security Lab", "Latitude Update Center", "Latitude Backup", "Latitude Notes"}


def categorize(name, categories):
    value = (name + " " + (categories or "")).lower()
    if any(x in value for x in ("browser", "web", "internet", "firefox")):
        return "Internet"
    if any(x in value for x in ("voip", "chat", "mail", "messaging", "communication")):
        return "Communication"
    if any(x in value for x in ("security", "terminal", "control center", "settings", "system", "monitor")):
        return "System"
    if any(x in value for x in ("video", "music", "audio", "media", "image", "photo")):
        return "Multimedia"
    if any(x in value for x in ("office", "document", "spreadsheet", "presentation")):
        return "Office"
    return "Utilities"


class Launcher(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE LAUNCHER")
        self.set_default_size(980, 660)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("latitude-launcher")
        self.category = "All apps"
        self.apps = []
        self.buttons = []
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        root.set_border_width(20)
        self.add(root)

        top = Gtk.Box(spacing=12)
        brand = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        title = Gtk.Label(label="LATITUDE LAUNCHER")
        title.get_style_context().add_class("brand")
        title.set_xalign(0)
        subtitle = Gtk.Label(label="REIMAGINE YOUR MACHINE.")
        subtitle.get_style_context().add_class("muted")
        subtitle.set_xalign(0)
        brand.pack_start(title, False, False, 0)
        brand.pack_start(subtitle, False, False, 0)
        top.pack_start(brand, True, True, 0)
        power = Gtk.Button(label="⏻  Power")
        power.connect("clicked", self.show_power_menu)
        top.pack_end(power, False, False, 0)
        root.pack_start(top, False, False, 0)

        self.search = Gtk.SearchEntry()
        self.search.set_placeholder_text("Search apps and tools…")
        self.search.connect("search-changed", self.refresh_apps)
        root.pack_start(self.search, False, False, 0)

        body = Gtk.Box(spacing=16)
        root.pack_start(body, True, True, 0)
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        side.set_size_request(165, -1)
        body.pack_start(side, False, False, 0)
        for cat in CATEGORIES:
            btn = Gtk.Button(label=cat)
            btn.get_style_context().add_class("category")
            if cat == self.category:
                btn.get_style_context().add_class("selected")
            btn.connect("clicked", self.change_category, cat)
            side.pack_start(btn, False, False, 0)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        body.pack_start(content, True, True, 0)
        self.status = Gtk.Label(label="Finding installed applications…")
        self.status.get_style_context().add_class("muted")
        self.status.set_xalign(0)
        content.pack_start(self.status, False, False, 0)
        self.running = Gtk.Label(label="RUNNING  •  Detecting open applications…")
        self.running.get_style_context().add_class("muted")
        self.running.set_xalign(0)
        self.running.set_ellipsize(3)
        content.pack_start(self.running, False, False, 0)
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        content.pack_start(scroller, True, True, 0)
        self.grid = Gtk.FlowBox()
        self.grid.set_selection_mode(Gtk.SelectionMode.NONE)
        self.grid.set_max_children_per_line(5)
        self.grid.set_min_children_per_line(2)
        self.grid.set_homogeneous(True)
        self.grid.set_row_spacing(10)
        self.grid.set_column_spacing(10)
        scroller.add(self.grid)

        bottom = Gtk.Box(spacing=9)
        for label, command in [("Quick settings", ["latitude-settings"]), ("System overview", ["latitude-control-center"]), ("Search files", ["catfish"]), ("Help", ["xdg-open", "file:///usr/share/doc/latitude-os-2/README.html"])]:
            btn = Gtk.Button(label=label)
            btn.connect("clicked", lambda _b, cmd=command: self.run_command(cmd))
            bottom.pack_start(btn, False, False, 0)
        root.pack_start(bottom, False, False, 0)

        self.load_apps()
        self.refresh_apps()
        GLib.timeout_add_seconds(4, self.update_running)

    def load_apps(self):
        self.apps = []
        for app in Gio.AppInfo.get_all():
            try:
                if not app.should_show():
                    continue
                name = app.get_display_name() or app.get_name() or "Application"
                if name in ("Latitude Launcher",):
                    continue
                cats = app.get_string("Categories") or ""
                self.apps.append((name, app, cats, categorize(name, cats)))
            except Exception:
                continue
        self.apps.sort(key=lambda item: item[0].lower())

    def change_category(self, _button, category):
        self.category = category
        self.refresh_apps()

    def refresh_apps(self, *_args):
        for child in self.grid.get_children():
            self.grid.remove(child)
        query = self.search.get_text().strip().lower()
        shown = 0
        for name, app, cats, cat in self.apps:
            if self.category == "Favorites" and name not in FAVORITES:
                continue
            if self.category not in ("All apps", "Favorites") and cat != self.category:
                continue
            if query and query not in (name + " " + cats).lower():
                continue
            button = Gtk.Button()
            button.get_style_context().add_class("app-card")
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            try:
                icon = app.get_icon()
                image = Gtk.Image.new_from_gicon(icon, Gtk.IconSize.DIALOG) if icon else Gtk.Image.new_from_icon_name("application-x-executable", Gtk.IconSize.DIALOG)
            except Exception:
                image = Gtk.Image.new_from_icon_name("application-x-executable", Gtk.IconSize.DIALOG)
            card.pack_start(image, True, True, 0)
            label = Gtk.Label(label=name)
            label.set_line_wrap(True)
            label.set_max_width_chars(18)
            card.pack_start(label, False, False, 0)
            button.add(card)
            button.set_tooltip_text("Open " + name)
            button.connect("clicked", self.launch_app, app)
            self.grid.add(button)
            shown += 1
        self.grid.show_all()
        self.status.set_text(f"{shown} applications   •   {self.category}")
        self.update_running()

    def update_running(self):
        if not psutil:
            self.running.set_text("RUNNING  •  Process list unavailable")
            return True
        found = set()
        for process in psutil.process_iter(["name", "cmdline"]):
            try:
                pname = (process.info.get("name") or "").lower()
                command = " ".join(process.info.get("cmdline") or []).lower()
                if "firefox" in pname or "firefox-esr" in pname:
                    found.add("Browser / Goobert VOIP")
                elif "thunar" in pname:
                    found.add("Latitude Files")
                elif "xfce4-terminal" in pname:
                    found.add("Latitude Terminal")
                elif "latitude_launcher.py" in command:
                    found.add("Latitude Launcher")
                elif "latitude_control_center.py" in command:
                    found.add("Control Center")
                elif "latitude_security_lab.py" in command:
                    found.add("Security Lab")
                elif "latitude_settings.py" in command:
                    found.add("Latitude Settings")
                elif "latitude_update_center.py" in command:
                    found.add("Update Center")
                elif "latitude_backup.py" in command:
                    found.add("Latitude Backup")
                elif "latitude_network_tools.py" in command:
                    found.add("Network Tools")
                elif "latitude_power_center.py" in command:
                    found.add("Power Center")
                elif "latitude_diagnostics.py" in command:
                    found.add("Diagnostics")
                elif "latitude_notes.py" in command:
                    found.add("Latitude Notes")
                elif "wireshark" in pname:
                    found.add("Wireshark")
                elif "parole" in pname:
                    found.add("Media Player")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        names = ", ".join(sorted(found)) if found else "No recognized apps running"
        self.running.set_text("RUNNING  •  " + names)
        return True

    def launch_app(self, _button, app):
        try:
            app.launch([], None)
        except Exception as exc:
            self.status.set_text("Could not open application: " + str(exc))

    def run_command(self, command):
        try:
            subprocess.Popen(command)
        except FileNotFoundError:
            self.status.set_text("Not installed: " + command[0])

    def show_power_menu(self, button):
        menu = Gtk.Menu()
        for label, command in [("Lock screen", ["loginctl", "lock-session"]), ("Log out", ["xfce4-session-logout", "--logout"]), ("Restart", ["systemctl", "reboot"]), ("Shut down", ["systemctl", "poweroff"])]:
            item = Gtk.MenuItem(label=label)
            item.connect("activate", lambda _i, cmd=command: self.run_command(cmd))
            menu.append(item)
        menu.show_all()
        menu.popup_at_widget(button, Gdk.Gravity.SOUTH_WEST, Gdk.Gravity.NORTH_WEST, None)


if __name__ == "__main__":
    Launcher().connect("destroy", Gtk.main_quit)
    Gtk.main()
