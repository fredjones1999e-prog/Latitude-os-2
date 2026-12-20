#!/usr/bin/env python3
"""Latitude Update Center — safe, reviewable APT updates."""
import os
import shutil
import subprocess
import threading
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} frame{border:1px solid #303954;border-radius:12px} frame>label{color:#b9c4e0;font-weight:bold} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:9px} button:hover{border-color:#a855f7} label.muted{color:#9ba7c4}"


class UpdateCenter(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE UPDATE CENTER")
        self.set_default_size(760, 540)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("latitude-update-center")
        provider = Gtk.CssProvider(); provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); root.set_border_width(20); self.add(root)
        title = Gtk.Label(label="LATITUDE UPDATE CENTER"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE UPDATE CENTER</span>'); root.pack_start(title, False, False, 0)
        sub = Gtk.Label(label="Review operating-system updates before installing them."); sub.set_xalign(0); sub.get_style_context().add_class("muted"); root.pack_start(sub, False, False, 0)
        actions = Gtk.Box(spacing=8)
        self.check_btn = Gtk.Button(label="Refresh and check updates"); self.check_btn.connect("clicked", self.check_updates); actions.pack_start(self.check_btn, False, False, 0)
        self.install_btn = Gtk.Button(label="Install available updates"); self.install_btn.connect("clicked", self.install_updates); self.install_btn.set_sensitive(False); actions.pack_start(self.install_btn, False, False, 0)
        root.pack_start(actions, False, False, 0)
        frame = Gtk.Frame(label="Update details")
        scroller = Gtk.ScrolledWindow(); scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.output = Gtk.TextView(); self.output.set_editable(False); self.output.set_monospace(True); self.output.set_wrap_mode(Gtk.WrapMode.WORD_CHAR); scroller.add(self.output); frame.add(scroller); root.pack_start(frame, True, True, 0)
        self.status = Gtk.Label(label="Ready. Refresh the package index to check for updates."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)
        self.write("LATITUDE OS 2 UPDATE CENTER\n\nUpdates are reviewed using APT's simulation mode before installation.\n")

    def write(self, content):
        buf = self.output.get_buffer(); buf.set_text(content)

    def run_task(self, label, fn, done):
        self.status.set_text(label + "…")
        self.check_btn.set_sensitive(False); self.install_btn.set_sensitive(False)
        def worker():
            try: result = fn()
            except Exception as exc: result = f"ERROR: {exc}"
            GLib.idle_add(self.finish_task, label, result, done)
        threading.Thread(target=worker, daemon=True).start()

    def finish_task(self, label, result, done):
        self.write(str(result))
        self.status.set_text(label + " finished. Review the output.")
        self.check_btn.set_sensitive(True)
        done(str(result))
        return False

    def check_updates(self, *_):
        if not shutil.which("pkexec"):
            self.status.set_text("pkexec is not installed; administrator access is unavailable."); return
        def task():
            refresh = subprocess.run(["pkexec", "apt-get", "update"], capture_output=True, text=True, timeout=900)
            if refresh.returncode != 0:
                return "Package index refresh failed:\n" + refresh.stdout + "\n" + refresh.stderr
            simulation = subprocess.run(["apt-get", "-s", "upgrade"], capture_output=True, text=True, timeout=180)
            return "PACKAGE INDEX REFRESH\n" + refresh.stdout + "\nUPDATE SIMULATION\n" + simulation.stdout + "\n" + simulation.stderr
        def done(result):
            self.install_btn.set_sensitive("Inst " in result and "0 upgraded" not in result)
        self.run_task("Refreshing package lists and checking updates", task, done)

    def install_updates(self, *_):
        dialog = Gtk.MessageDialog(transient_for=self, flags=0, message_type=Gtk.MessageType.WARNING, buttons=Gtk.ButtonsType.YES_NO, text="Install the available system updates?")
        dialog.format_secondary_text("This runs apt-get upgrade through the system authorization prompt. Save your work first.")
        answer = dialog.run(); dialog.destroy()
        if answer != Gtk.ResponseType.YES: return
        def task():
            proc = subprocess.run(["pkexec", "apt-get", "upgrade", "-y"], capture_output=True, text=True, timeout=3600)
            return proc.stdout + "\n" + proc.stderr + f"\nExit code: {proc.returncode}"
        self.run_task("Installing approved package upgrades", task, lambda _result: self.install_btn.set_sensitive(False))


if __name__ == "__main__":
    window = UpdateCenter(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
