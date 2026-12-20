#!/usr/bin/env python3
"""Latitude Diagnostics — collect a local hardware/software report."""
import datetime
import os
import platform
import shutil
import subprocess
import threading
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:9px} button:hover{border-color:#a855f7} textview{background:#101624;color:#edf0ff;border:1px solid #35415f;border-radius:8px} label.muted{color:#9ba7c4}"
COMMANDS = [("CPU", ["lscpu"]), ("Memory", ["free", "-h"]), ("Storage", ["lsblk", "-o", "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL"]), ("Filesystem space", ["df", "-hT"]), ("PCI hardware", ["lspci", "-nn"]), ("USB hardware", ["lsusb"]), ("Network devices", ["ip", "-brief", "address"]), ("Wi-Fi radio", ["rfkill", "list"]), ("Sensors", ["sensors"]) ]


class Diagnostics(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE DIAGNOSTICS")
        self.set_default_size(820, 620); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-diagnostics")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); root.set_border_width(18); self.add(root)
        title = Gtk.Label(label="LATITUDE DIAGNOSTICS"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE DIAGNOSTICS</span>'); root.pack_start(title, False, False, 0)
        note = Gtk.Label(label="Local read-only checks. Reports may contain device names, network addresses, and hardware identifiers; review before sharing."); note.set_xalign(0); note.set_line_wrap(True); note.get_style_context().add_class("muted"); root.pack_start(note, False, False, 0)
        row = Gtk.Box(spacing=8); root.pack_start(row, False, False, 0)
        run = Gtk.Button(label="Run diagnostics"); run.connect("clicked", self.run_diagnostics); row.pack_start(run, False, False, 0)
        save = Gtk.Button(label="Export report"); save.connect("clicked", self.export_report); row.pack_start(save, False, False, 0)
        scroll = Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC); self.output = Gtk.TextView(); self.output.set_editable(False); self.output.set_monospace(True); scroll.add(self.output); root.pack_start(scroll, True, True, 0)
        self.status = Gtk.Label(label="Ready."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)

    def run_diagnostics(self, *_):
        self.status.set_text("Collecting local diagnostics…")
        def worker():
            sections = ["LATITUDE OS 2 DIAGNOSTIC REPORT", "Created: " + datetime.datetime.now().isoformat(timespec="seconds"), "Kernel: " + platform.release(), "Architecture: " + platform.machine(), ""]
            for name, command in COMMANDS:
                tool = shutil.which(command[0])
                sections += ["\n### " + name]
                if not tool: sections.append("Not installed."); continue
                try:
                    proc = subprocess.run(command, capture_output=True, text=True, timeout=25)
                    sections.append((proc.stdout or proc.stderr or "No output.").strip()[:12000])
                except Exception as exc: sections.append("ERROR: " + str(exc))
            GLib.idle_add(self.finish, "\n".join(sections))
        threading.Thread(target=worker, daemon=True).start()

    def finish(self, report):
        self.output.get_buffer().set_text(report); self.status.set_text("Diagnostics complete. Review the report before sharing it."); return False

    def export_report(self, *_):
        buf = self.output.get_buffer(); report = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
        if not report.strip(): self.status.set_text("Run diagnostics first."); return
        folder = os.path.join(os.path.expanduser("~"), "Documents"); os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "Latitude-Diagnostics-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".txt")
        with open(path, "w", encoding="utf-8") as out: out.write(report)
        self.status.set_text("Report saved to " + path)


if __name__ == "__main__":
    window = Diagnostics(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
