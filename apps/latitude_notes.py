#!/usr/bin/env python3
"""Latitude Notes — a small local plain-text notes editor."""
import os
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:8px} button:hover{border-color:#a855f7} entry,textview{background:#101624;color:#edf0ff;border:1px solid #35415f;border-radius:8px;padding:8px} label.muted{color:#9ba7c4}"


class Notes(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE NOTES")
        self.set_default_size(760, 560); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-notes")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); root.set_border_width(16); self.add(root)
        top = Gtk.Box(spacing=8); root.pack_start(top, False, False, 0)
        self.filename = Gtk.Entry(); self.filename.set_text("Quick note.txt"); self.filename.set_placeholder_text("Note name"); top.pack_start(self.filename, True, True, 0)
        save = Gtk.Button(label="Save note"); save.connect("clicked", self.save_note); top.pack_start(save, False, False, 0)
        open_btn = Gtk.Button(label="Open note"); open_btn.connect("clicked", self.open_note); top.pack_start(open_btn, False, False, 0)
        scroller = Gtk.ScrolledWindow(); scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.editor = Gtk.TextView(); self.editor.set_wrap_mode(Gtk.WrapMode.WORD); self.editor.set_monospace(False); scroller.add(self.editor); root.pack_start(scroller, True, True, 0)
        self.status = Gtk.Label(label="Notes stay on this computer in your Latitude OS 2 notes folder."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)

    def folder(self):
        path = os.path.join(os.path.expanduser("~"), ".local", "share", "latitude-os2", "notes"); os.makedirs(path, exist_ok=True); return path

    def safe_name(self):
        raw = os.path.basename(self.filename.get_text().strip())
        if not raw: raw = "Quick note.txt"
        if not raw.lower().endswith(".txt"): raw += ".txt"
        return raw

    def save_note(self, *_):
        buf = self.editor.get_buffer(); text = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
        path = os.path.join(self.folder(), self.safe_name())
        try:
            with open(path, "w", encoding="utf-8") as out: out.write(text)
            self.status.set_text("Saved: " + path)
        except OSError as exc: self.status.set_text("Could not save note: " + str(exc))

    def open_note(self, *_):
        dialog = Gtk.FileChooserDialog(title="Open a Latitude note", parent=self, action=Gtk.FileChooserAction.OPEN)
        dialog.set_current_folder(self.folder()); dialog.add_buttons("Cancel", Gtk.ResponseType.CANCEL, "Open", Gtk.ResponseType.ACCEPT)
        if dialog.run() == Gtk.ResponseType.ACCEPT:
            path = dialog.get_filename()
            try:
                with open(path, "r", encoding="utf-8") as src: text = src.read()
                self.editor.get_buffer().set_text(text); self.filename.set_text(os.path.basename(path)); self.status.set_text("Opened: " + path)
            except OSError as exc: self.status.set_text("Could not open note: " + str(exc))
        dialog.destroy()


if __name__ == "__main__":
    window = Notes(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
