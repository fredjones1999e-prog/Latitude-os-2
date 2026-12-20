#!/usr/bin/env python3
"""One-time first-start setup window for Latitude OS 2."""
import os, shutil, subprocess
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk, Gdk

CSS=b"window{background:#0b0d15;color:#edf0ff} button{background:#171d2c;color:#edf0ff;border:1px solid #35415f;border-radius:10px;padding:10px} button:hover{border-color:#a855f7} label.muted{color:#9ba7c4}"
class Welcome(Gtk.Window):
    def __init__(self):
        super().__init__(title="Welcome to Latitude OS 2");self.set_default_size(620,460);self.set_position(Gtk.WindowPosition.CENTER);self.set_icon_name("latitude-os")
        css=Gtk.CssProvider();css.load_from_data(CSS);Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=14);box.set_border_width(28);self.add(box)
        h=Gtk.Label();h.set_markup('<span size="xx-large" weight="bold">LATITUDE OS <span foreground="#a855f7">2</span></span>');box.pack_start(h,False,False,0)
        tagline=Gtk.Label(label="REIMAGINE YOUR MACHINE.");tagline.get_style_context().add_class("muted");box.pack_start(tagline,False,False,0)
        text=Gtk.Label(label="Your custom desktop is ready. Connect to your network, choose a look, and open the tools you need.");text.set_line_wrap(True);text.set_justify(Gtk.Justification.CENTER);text.set_margin_top(16);text.set_margin_bottom(10);box.pack_start(text,True,True,0)
        actions=Gtk.Grid(column_spacing=10,row_spacing=10);box.pack_start(actions,False,False,0)
        for col,(label,command) in enumerate([("Connect to Wi-Fi","nm-connection-editor"),("Personalize desktop","latitude-settings"),("Open Latitude Launcher","latitude-launcher")]):
            b=Gtk.Button(label=label);b.connect("clicked",self.open_command,command);actions.attach(b,col,0,1,1)
        done=Gtk.Button(label="Finish setup");done.connect("clicked",self.finish);box.pack_start(done,False,False,0)
        note=Gtk.Label(label="You can reopen Latitude Settings at any time from the launcher.");note.get_style_context().add_class("muted");box.pack_start(note,False,False,0)
    def open_command(self,_button,command):
        path=shutil.which(command)
        if path:subprocess.Popen([path])
    def finish(self,*_):
        path=os.path.expanduser("~/.config/latitude-os2/welcome-complete");os.makedirs(os.path.dirname(path),exist_ok=True);open(path,"w").close();self.destroy()
if __name__=="__main__":
    if os.path.exists(os.path.expanduser("~/.config/latitude-os2/welcome-complete")):raise SystemExit(0)
    w=Welcome();w.connect("destroy",Gtk.main_quit);w.show_all();Gtk.main()
