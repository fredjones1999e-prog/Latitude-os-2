#!/usr/bin/env python3
"""Latitude Help — built-in getting-started and support links."""
import os
import shutil
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:10px} button:hover{border-color:#a855f7} label.muted{color:#9ba7c4}"


class Help(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE OS 2 HELP")
        self.set_default_size(720, 560); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-help")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13); root.set_border_width(22); self.add(root)
        title = Gtk.Label(label="LATITUDE OS 2 HELP"); title.set_xalign(0); title.set_markup('<span size="xx-large" weight="bold">LATITUDE OS <span foreground="#a855f7">2</span></span>'); root.pack_start(title, False, False, 0)
        tagline = Gtk.Label(label="REIMAGINE YOUR MACHINE."); tagline.set_xalign(0); tagline.get_style_context().add_class("muted"); root.pack_start(tagline, False, False, 0)
        body = Gtk.TextView(); body.set_editable(False); body.set_cursor_visible(False); body.set_wrap_mode(Gtk.WrapMode.WORD); body.set_pixels_above_lines(5)
        body.get_buffer().set_text("GETTING STARTED\n\nSuper + Space  —  Open Latitude Launcher\nSuper + E      —  Open Latitude Files\nSuper + T      —  Open Latitude Terminal\nSuper + B      —  Open Latitude Browser\n\nCONNECTIVITY\n\nUse the network icon on the taskbar to connect to Wi-Fi. Open Latitude Network Tools for ping and DNS diagnostics. Bluetooth devices can be managed from the Bluetooth icon or Blueman.\n\nPERSONALIZATION\n\nOpen Latitude Settings to change wallpapers, accent colors, desktop theme, taskbar position, and low-performance mode.\n\nSECURITY\n\nLatitude Security Lab is for defensive checks on systems and networks you own or have permission to assess. Never scan networks without authorization.\n\nUPDATES AND BACKUPS\n\nUse Latitude Update Center to review system updates. Use Latitude Backup to create dated archives on a separate drive. Always keep more than one copy of important data.\n\nINSTALLATION\n\nTest the live system before installing. Back up your files. Disk partitioning can erase data. Read the included hardware and installation documentation first.")
        scroll = Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC); scroll.add(body); root.pack_start(scroll, True, True, 0)
        row = Gtk.Box(spacing=8); root.pack_start(row, False, False, 0)
        for label, path in [("System overview", "/usr/share/doc/latitude-os-2/hardware.md"), ("Security policy", "/usr/share/doc/latitude-os-2/security-policy.md"), ("Full README", "/usr/share/doc/latitude-os-2/README.md")]:
            btn = Gtk.Button(label=label); btn.connect("clicked", self.open_file, path); row.pack_start(btn, True, True, 0)

    def open_file(self, _button, path):
        if os.path.exists(path): subprocess.Popen([shutil.which("xdg-open") or "xdg-open", path])
        else:
            dialog = Gtk.MessageDialog(transient_for=self, flags=0, message_type=Gtk.MessageType.INFO, buttons=Gtk.ButtonsType.OK, text="Documentation not found in this installation."); dialog.run(); dialog.destroy()


if __name__ == "__main__":
    window = Help(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
