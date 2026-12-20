#!/usr/bin/env python3
"""Resource and hardware dashboard for Latitude OS 2."""
import os, platform, subprocess, time
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk
try:
    import psutil
except ImportError:
    psutil = None

CSS = b"window{background:#0b0d15;color:#edf0ff} frame{border:1px solid #303954;border-radius:12px} frame>label{color:#b8c2de;font-weight:bold} label.value{font-size:23px;font-weight:bold;color:#c4a2ff} label.muted{color:#98a5c3} progressbar trough{background:#20283a;border-radius:7px;min-height:9px} progressbar progress{background:#a855f7;border-radius:7px} button{background:#171d2c;color:#edf0ff;border:1px solid #303954;border-radius:10px;padding:8px}"


def read_text(path, default="Unknown"):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip() or default
    except OSError:
        return default


class Dashboard(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE CONTROL CENTER")
        self.set_default_size(850, 590)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("latitude-control-center")
        css = Gtk.CssProvider(); css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14); root.set_border_width(22); self.add(root)
        heading = Gtk.Label(label="LATITUDE CONTROL CENTER"); heading.set_xalign(0); heading.get_style_context().add_class("value"); root.pack_start(heading, False, False, 0)
        sub = Gtk.Label(label="Live system telemetry • updated every 2 seconds"); sub.set_xalign(0); sub.get_style_context().add_class("muted"); root.pack_start(sub, False, False, 0)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12); root.pack_start(grid, True, True, 0)
        self.labels = {}
        metrics = [("CPU usage", "cpu", 0, 0), ("Memory", "memory", 1, 0), ("Storage", "disk", 2, 0), ("Battery", "battery", 0, 1), ("Network", "network", 1, 1), ("Uptime", "uptime", 2, 1), ("Temperature", "temperature", 0, 2)]
        for title, key, col, row in metrics:
            frame = Gtk.Frame(label=title); box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7); box.set_border_width(15)
            value = Gtk.Label(label="Reading…"); value.get_style_context().add_class("value"); box.pack_start(value, False, False, 0)
            detail = Gtk.Label(label=""); detail.get_style_context().add_class("muted"); box.pack_start(detail, False, False, 0)
            bar = Gtk.ProgressBar(); box.pack_start(bar, False, False, 0)
            frame.add(box); grid.attach(frame, col, row, 1, 1); self.labels[key] = (value, detail, bar)
        hw = Gtk.Frame(label="Hardware identity")
        cpu_model = next((line.split(":",1)[1].strip() for line in read_text("/proc/cpuinfo", "").splitlines() if line.lower().startswith("model name")), platform.processor() or "Unknown")
        hardware = Gtk.Label(label=f"{platform.node()}   •   {platform.machine()}   •   {platform.system()} {platform.release()}\n{read_text('/sys/class/dmi/id/sys_vendor')} {read_text('/sys/class/dmi/id/product_name')}\nCPU: {cpu_model}")
        hardware.set_xalign(0); hardware.set_line_wrap(True); hardware.set_margin_start(14); hardware.set_margin_end(14); hardware.set_margin_top(10); hardware.set_margin_bottom(10); hw.add(hardware)
        root.pack_start(hw, False, False, 0)
        self.update_metrics(); GLib.timeout_add_seconds(2, self.update_metrics)

    def set_metric(self, key, value, detail, percent=None):
        a,b,c = self.labels[key]; a.set_text(value); b.set_text(detail); c.set_fraction(max(0, min(1, (percent or 0)/100))); c.set_visible(percent is not None)

    def update_metrics(self):
        if psutil:
            cpu = psutil.cpu_percent(interval=None); self.set_metric("cpu", f"{cpu:.0f}%", f"{psutil.cpu_count(logical=True) or '?'} logical CPUs", cpu)
            mem = psutil.virtual_memory(); self.set_metric("memory", f"{mem.percent:.0f}%", f"{mem.used/1024**3:.1f} / {mem.total/1024**3:.1f} GB", mem.percent)
            d = psutil.disk_usage("/"); self.set_metric("disk", f"{d.percent:.0f}%", f"{d.used/1024**3:.1f} / {d.total/1024**3:.1f} GB", d.percent)
            try:
                bat = psutil.sensors_battery()
            except Exception:
                bat = None
            self.set_metric("battery", f"{bat.percent:.0f}%" if bat else "No battery data", "Charging" if bat and bat.power_plugged else ("On battery" if bat else "Not reported by firmware"), bat.percent if bat else None)
            stats = psutil.net_if_stats(); up = [n for n,s in stats.items() if s.isup and n != "lo"]
            address_text = ""
            try:
                addresses = psutil.net_if_addrs()
                address_text = next((a.address for name in up for a in addresses.get(name, []) if a.family == 2), "")
            except Exception:
                pass
            self.set_metric("network", "Connected" if up else "Offline", (", ".join(up) + (" • " + address_text if address_text else "")) if up else "No active network interface", 100 if up else 0)
            uptime = int(time.time() - psutil.boot_time()); self.set_metric("uptime", f"{uptime//3600}h {(uptime%3600)//60}m", "Since last boot", None)
            try:
                readings = psutil.sensors_temperatures() or {}
                values = [entry.current for group in readings.values() for entry in group if entry.current is not None]
                highest = max(values) if values else None
            except Exception:
                highest = None
            self.set_metric("temperature", f"{highest:.0f} °C" if highest is not None else "Unavailable", "Highest exposed hardware sensor", None)
        else:
            self.set_metric("cpu", "Unavailable", "Install python3-psutil", None)
            self.set_metric("memory", "Unavailable", "Install python3-psutil", None)
            self.set_metric("disk", "Unavailable", "Install python3-psutil", None)
            self.set_metric("battery", "Unknown", "", None); self.set_metric("network", "Unknown", "", None); self.set_metric("uptime", "Unknown", "", None); self.set_metric("temperature", "Unknown", "", None)
        return True

if __name__ == "__main__":
    win = Dashboard(); win.connect("destroy", Gtk.main_quit); win.show_all(); Gtk.main()
