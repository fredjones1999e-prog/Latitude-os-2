#!/usr/bin/env python3
"""Latitude Power Center — laptop power profile controls."""
import os
import shutil
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} frame{border:1px solid #303954;border-radius:12px} frame>label{color:#b9c4e0;font-weight:bold} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:12px} button:hover{border-color:#a855f7} label.muted{color:#9ba7c4}"


class PowerCenter(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE POWER CENTER")
        self.set_default_size(650, 460); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-power-center")
        css = Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14); root.set_border_width(22); self.add(root)
        title = Gtk.Label(label="LATITUDE POWER CENTER"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE POWER CENTER</span>'); root.pack_start(title, False, False, 0)
        info = Gtk.Label(label="Choose a power profile. Availability depends on laptop firmware and hardware support."); info.set_xalign(0); info.set_line_wrap(True); info.get_style_context().add_class("muted"); root.pack_start(info, False, False, 0)
        frame = Gtk.Frame(label="Power profiles"); row = Gtk.Box(spacing=10); row.set_border_width(14); frame.add(row); root.pack_start(frame, False, False, 0)
        for label, profile, desc in [("Power saver", "power-saver", "Longer battery life"), ("Balanced", "balanced", "Everyday performance"), ("Performance", "performance", "Maximum supported speed")]:
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            button = Gtk.Button(label=label); button.connect("clicked", self.set_profile, profile); box.pack_start(button, False, False, 0)
            text = Gtk.Label(label=desc); text.get_style_context().add_class("muted"); box.pack_start(text, False, False, 0); row.pack_start(box, True, True, 0)
        frame2 = Gtk.Frame(label="Battery status"); self.battery = Gtk.Label(label="Reading battery information…"); self.battery.set_xalign(0); self.battery.set_line_wrap(True); self.battery.set_margin_top(12); self.battery.set_margin_bottom(12); self.battery.set_margin_start(14); self.battery.set_margin_end(14); frame2.add(self.battery); root.pack_start(frame2, False, False, 0)
        self.status = Gtk.Label(label="Ready."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status, False, False, 0)
        GLib.timeout_add_seconds(10, self.refresh_battery); self.refresh_battery()

    def set_profile(self, _button, profile):
        tool = shutil.which("powerprofilesctl")
        if not tool: self.status.set_text("Power profiles are unavailable on this machine."); return
        proc = subprocess.run([tool, "set", profile], capture_output=True, text=True)
        if proc.returncode == 0: self.status.set_text("Power profile set to " + profile + ".")
        else: self.status.set_text((proc.stderr or proc.stdout or "Could not change profile.").strip())

    def refresh_battery(self):
        batteries = []
        for name in os.listdir("/sys/class/power_supply") if os.path.isdir("/sys/class/power_supply") else []:
            base = os.path.join("/sys/class/power_supply", name)
            try:
                if open(os.path.join(base, "type"), encoding="utf-8").read().strip() != "Battery": continue
                capacity = open(os.path.join(base, "capacity"), encoding="utf-8").read().strip() + "%"
                state = open(os.path.join(base, "status"), encoding="utf-8").read().strip()
                batteries.append(f"{name}: {capacity} • {state}")
            except OSError: continue
        self.battery.set_text("\n".join(batteries) if batteries else "No battery telemetry detected (desktop or unsupported firmware).")
        return True


if __name__ == "__main__":
    window = PowerCenter(); window.connect("destroy", Gtk.main_quit); window.show_all(); Gtk.main()
