#!/usr/bin/env python3
"""Latitude Backup — create timestamped, non-destructive home-folder archives."""
import datetime
import os
import tarfile
from latitude_core import ensure_backup_destination_is_external
import threading
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} frame{border:1px solid #303954;border-radius:12px} frame>label{color:#b9c4e0;font-weight:bold} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:9px} button:hover{border-color:#a855f7} label.muted{color:#9ba7c4}"
FOLDERS = ["Desktop", "Documents", "Downloads", "Pictures", "Music", "Videos"]


class Backup(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE BACKUP")
        self.set_default_size(620, 570); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-backup")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); root.set_border_width(20); self.add(root)
        title = Gtk.Label(label="LATITUDE BACKUP"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE BACKUP</span>'); root.pack_start(title, False, False, 0)
        note = Gtk.Label(label="Create a dated archive of your personal folders. Existing files are never overwritten."); note.set_xalign(0); note.set_line_wrap(True); note.get_style_context().add_class("muted"); root.pack_start(note, False, False, 0)
        frame = Gtk.Frame(label="Choose folders")
        inside = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7); inside.set_border_width(12); frame.add(inside); root.pack_start(frame, False, False, 0)
        self.checks = {}
        for name in FOLDERS:
            row = Gtk.CheckButton(label=name); row.set_active(name in ("Documents", "Desktop", "Pictures", "Downloads")); inside.pack_start(row, False, False, 0); self.checks[name] = row
        destrow = Gtk.Box(spacing=8); root.pack_start(destrow, False, False, 0)
        self.dest = Gtk.Entry(); self.dest.set_text(os.path.join(os.path.expanduser("~"), "Backups")); self.dest.set_placeholder_text("Backup destination folder"); destrow.pack_start(self.dest, True, True, 0)
        browse = Gtk.Button(label="Browse…"); browse.connect("clicked", self.choose_destination); destrow.pack_start(browse, False, False, 0)
        self.start = Gtk.Button(label="Create backup archive"); self.start.connect("clicked", self.create_backup); root.pack_start(self.start, False, False, 0)
        self.status = Gtk.Label(label="Choose a USB drive or another safe destination for your backup."); self.status.set_xalign(0); self.status.set_line_wrap(True); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)

    def choose_destination(self, *_):
        dialog = Gtk.FileChooserDialog(title="Choose backup destination", parent=self, action=Gtk.FileChooserAction.SELECT_FOLDER)
        dialog.add_buttons("Cancel", Gtk.ResponseType.CANCEL, "Select", Gtk.ResponseType.ACCEPT)
        if dialog.run() == Gtk.ResponseType.ACCEPT: self.dest.set_text(dialog.get_filename())
        dialog.destroy()

    def create_backup(self, *_):
        chosen = [name for name, check in self.checks.items() if check.get_active() and os.path.isdir(os.path.join(os.path.expanduser("~"), name))]
        if not chosen:
            self.status.set_text("Select at least one existing personal folder."); return
        raw_destination = self.dest.get_text().strip()
        if not raw_destination:
            self.status.set_text("Choose a destination folder."); return
        sources = [os.path.join(os.path.expanduser("~"), name) for name in chosen]
        try:
            destination = str(ensure_backup_destination_is_external(raw_destination, sources))
        except ValueError as exc:
            self.status.set_text(str(exc)); return
        self.start.set_sensitive(False); self.status.set_text("Creating archive. Large folders may take a while…")
        def worker():
            try:
                os.makedirs(destination, exist_ok=True)
                stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
                output = os.path.join(destination, f"latitude-backup-{stamp}.tar.gz")
                # Exclusive creation prevents accidental replacement even on a timestamp collision.
                with tarfile.open(output, "x:gz", compresslevel=5) as archive:
                    home = os.path.expanduser("~")
                    for name in chosen:
                        archive.add(os.path.join(home, name), arcname=name, recursive=True)
                result = f"Backup created successfully:\n{output}\n\nFolders: {', '.join(chosen)}\nSize: {os.path.getsize(output):,} bytes"
            except Exception as exc: result = "Backup failed: " + str(exc)
            GLib.idle_add(self.finish, result)
        threading.Thread(target=worker, daemon=True).start()

    def finish(self, result):
        self.status.set_text(result); self.start.set_sensitive(True); return False


if __name__ == "__main__":
    window = Backup(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
