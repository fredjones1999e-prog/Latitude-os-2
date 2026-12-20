#!/usr/bin/env python3
"""Latitude Disk Center — read-only disk inventory and links to trusted tools."""
import json
import shutil
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:10px} button:hover{border-color:#a855f7} textview{background:#101624;color:#edf0ff;border:1px solid #35415f;border-radius:8px} label.muted{color:#9ba7c4}"


class DiskCenter(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE DISK CENTER")
        self.set_default_size(780, 560); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-disk-center")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); root.set_border_width(20); self.add(root)
        title = Gtk.Label(label="LATITUDE DISK CENTER"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE DISK CENTER</span>'); root.pack_start(title, False, False, 0)
        note = Gtk.Label(label="This page inventories drives only. Partitioning and formatting are separate tools and can erase data."); note.set_xalign(0); note.set_line_wrap(True); note.get_style_context().add_class("muted"); root.pack_start(note, False, False, 0)
        actions = Gtk.Box(spacing=8); root.pack_start(actions, False, False, 0)
        refresh = Gtk.Button(label="Refresh inventory"); refresh.connect("clicked", lambda *_: self.load_disks()); actions.pack_start(refresh, False, False, 0)
        for label, command in [("Disks utility", "gnome-disks"), ("Partition editor", "gparted")]:
            button = Gtk.Button(label=label); button.connect("clicked", self.open_tool, command); actions.pack_start(button, False, False, 0)
        scroller = Gtk.ScrolledWindow(); scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.output = Gtk.TextView(); self.output.set_editable(False); self.output.set_monospace(True); scroller.add(self.output); root.pack_start(scroller, True, True, 0)
        self.status = Gtk.Label(label="Drive information is read-only."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)
        self.load_disks()

    def load_disks(self):
        if not shutil.which("lsblk"): self.status.set_text("lsblk is not installed."); return
        proc = subprocess.run(["lsblk", "-J", "-o", "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL,TRAN,RO"], capture_output=True, text=True)
        if proc.returncode != 0: self.output.get_buffer().set_text(proc.stderr); return
        try: data = json.loads(proc.stdout)
        except json.JSONDecodeError: self.output.get_buffer().set_text(proc.stdout); return
        lines = ["LATITUDE OS 2 — STORAGE INVENTORY", "=" * 42, ""]
        def render(devices, indent=0):
            for item in devices:
                label = item.get("name", "?")
                lines.append("  " * indent + f"{label}  {item.get('size','?')}  [{item.get('type','?')}]  {item.get('model') or ''}")
                meta = [item.get("fstype"), item.get("mountpoints", [None])[0] if item.get("mountpoints") else None, "USB" if item.get("tran") == "usb" else None, "read-only" if item.get("ro") else None]
                lines.extend("  " * (indent + 1) + str(x) for x in meta if x)
                render(item.get("children", []), indent + 1)
        render(data.get("blockdevices", [])); self.output.get_buffer().set_text("\n".join(lines)); self.status.set_text("Inventory refreshed. No disk contents were changed.")

    def open_tool(self, _button, command):
        if not shutil.which(command): self.status.set_text(command + " is not installed."); return
        subprocess.Popen([command])


if __name__ == "__main__":
    window = DiskCenter(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
