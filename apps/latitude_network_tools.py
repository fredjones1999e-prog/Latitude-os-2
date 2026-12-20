#!/usr/bin/env python3
"""Latitude Network Tools — local connectivity and DNS diagnostics, not a scanner."""
from latitude_core import validate_network_host
import re
import shutil
import subprocess
import threading
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} frame{border:1px solid #303954;border-radius:12px} frame>label{color:#b9c4e0;font-weight:bold} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:9px} button:hover{border-color:#a855f7} entry,textview{background:#101624;color:#edf0ff;border:1px solid #35415f;border-radius:8px;padding:8px} label.muted{color:#9ba7c4}"



class NetworkTools(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE NETWORK TOOLS")
        self.set_default_size(760, 560); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-network-tools")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); root.set_border_width(20); self.add(root)
        title = Gtk.Label(label="LATITUDE NETWORK TOOLS"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE NETWORK TOOLS</span>'); root.pack_start(title, False, False, 0)
        sub = Gtk.Label(label="Ping, DNS lookup, and route diagnostics for a host you choose. No network scanning."); sub.set_xalign(0); sub.get_style_context().add_class("muted"); root.pack_start(sub, False, False, 0)
        row = Gtk.Box(spacing=8); root.pack_start(row, False, False, 0)
        self.host = Gtk.Entry(); self.host.set_placeholder_text("example.com or 1.1.1.1"); self.host.set_text("debian.org"); row.pack_start(self.host, True, True, 0)
        for label, callback in [("Ping", self.ping), ("DNS lookup", self.dns), ("Trace route", self.trace)]:
            button = Gtk.Button(label=label); button.connect("clicked", callback); row.pack_start(button, False, False, 0)
        frame = Gtk.Frame(label="Diagnostic output"); scroller = Gtk.ScrolledWindow(); scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.output = Gtk.TextView(); self.output.set_editable(False); self.output.set_monospace(True); scroller.add(self.output); frame.add(scroller); root.pack_start(frame, True, True, 0)
        self.status = Gtk.Label(label="Ready."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)

    def run(self, label, command):
        try: host = validate_network_host(self.host.get_text())
        except ValueError as exc: self.status.set_text(str(exc)); return
        self.status.set_text(label + " running…")
        def worker():
            try:
                proc = subprocess.run(command(host), capture_output=True, text=True, timeout=90)
                text = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")
                if not text: text = f"Command exited with code {proc.returncode}."
                status = f"{label} completed (exit {proc.returncode})."
            except Exception as exc: text = "ERROR: " + str(exc); status = "Diagnostic failed."
            GLib.idle_add(self.finish, text, status)
        threading.Thread(target=worker, daemon=True).start()

    def finish(self, text, status):
        self.output.get_buffer().set_text(text); self.status.set_text(status); return False

    def ping(self, *_):
        if not shutil.which("ping"): self.status.set_text("ping is not installed."); return
        self.run("Ping", lambda host: ["ping", "-c", "4", "-W", "2", "--", host])

    def dns(self, *_):
        if not shutil.which("getent"): self.status.set_text("getent is not installed."); return
        self.run("DNS lookup", lambda host: ["getent", "ahosts", host])

    def trace(self, *_):
        tool = shutil.which("tracepath") or shutil.which("traceroute")
        if not tool: self.status.set_text("Install tracepath or traceroute to use this feature."); return
        self.run("Route trace", lambda host: [tool, "-m", "12", host] if tool.endswith("tracepath") else [tool, "-m", "12", "-w", "2", host])


if __name__ == "__main__":
    window = NetworkTools(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
