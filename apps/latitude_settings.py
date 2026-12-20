#!/usr/bin/env python3
"""Personalization and performance controls for Latitude OS 2."""
import os, re, subprocess, shutil
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

WALLPAPER_DIR="/usr/share/backgrounds/latitude-os-2"
ACCENTS={"Violet":"#a855f7","Electric blue":"#3b82f6","Cyan":"#06b6d4","Magenta":"#ec4899"}
CSS=b"window{background:#0b0d15;color:#edf0ff} button,combobox{background:#171d2c;color:#edf0ff;border:1px solid #34405e;border-radius:9px;padding:8px} label.muted{color:#9ba7c4} frame{border:1px solid #303954;border-radius:10px}"

class Settings(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE SETTINGS"); self.set_default_size(720,680); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-settings")
        css=Gtk.CssProvider();css.load_from_data(CSS);Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);root.set_border_width(20);self.add(root)
        title=Gtk.Label(label="LATITUDE SETTINGS");title.set_xalign(0);title.set_markup('<span size="x-large" weight="bold">LATITUDE SETTINGS</span>');root.pack_start(title,False,False,0)
        sub=Gtk.Label(label="Make the desktop yours. Changes stay in your user profile.");sub.set_xalign(0);sub.get_style_context().add_class("muted");root.pack_start(sub,False,False,0)

        appearance=Gtk.Frame(label="Appearance");box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);box.set_border_width(13);appearance.add(box);root.pack_start(appearance,False,False,0)
        self.wall=Gtk.ComboBoxText();self.wall_paths=[]
        if os.path.isdir(WALLPAPER_DIR):
            for name in sorted(os.listdir(WALLPAPER_DIR)):
                if name.lower().endswith((".png",".jpg",".jpeg")):
                    self.wall.append_text(name);self.wall_paths.append(os.path.join(WALLPAPER_DIR,name))
        if self.wall_paths:self.wall.set_active(0)
        box.pack_start(Gtk.Label(label="Wallpaper",xalign=0),False,False,0);box.pack_start(self.wall,False,False,0)
        apply=Gtk.Button(label="Apply wallpaper");apply.connect("clicked",self.apply_wallpaper);box.pack_start(apply,False,False,0)
        self.theme=Gtk.ComboBoxText()
        self.theme.append_text("Latitude-Quantum")
        self.theme.append_text("Latitude-Cyan")
        self.theme.set_active(0)
        box.pack_start(Gtk.Label(label="Desktop theme",xalign=0),False,False,0);box.pack_start(self.theme,False,False,0)
        theme_btn=Gtk.Button(label="Apply desktop theme");theme_btn.connect("clicked",self.apply_theme);box.pack_start(theme_btn,False,False,0)
        self.accent=Gtk.ComboBoxText()
        for name in ACCENTS:self.accent.append_text(name)
        self.accent.set_active(0)
        box.pack_start(Gtk.Label(label="Accent color",xalign=0),False,False,0);box.pack_start(self.accent,False,False,0)
        accent_btn=Gtk.Button(label="Apply accent color");accent_btn.connect("clicked",self.apply_accent);box.pack_start(accent_btn,False,False,0)
        self.position=Gtk.ComboBoxText()
        for label in ("Bottom","Top","Left","Right"):self.position.append_text(label)
        self.position.set_active(0)
        box.pack_start(Gtk.Label(label="Taskbar position",xalign=0),False,False,0);box.pack_start(self.position,False,False,0)
        pos_btn=Gtk.Button(label="Apply taskbar position");pos_btn.connect("clicked",self.apply_position);box.pack_start(pos_btn,False,False,0)

        perf=Gtk.Frame(label="Performance")
        pbox=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);pbox.set_border_width(13);perf.add(pbox);root.pack_start(perf,False,False,0)
        self.low=Gtk.Switch();self.low.set_active(os.path.exists(os.path.expanduser("~/.config/latitude-os2/low-performance")))
        row=Gtk.Box();row.pack_start(Gtk.Label(label="Low-performance mode — disable compositor effects",xalign=0),True,True,0);row.pack_end(self.low,False,False,0);pbox.pack_start(row,False,False,0)
        self.low.connect("notify::active",self.toggle_low)

        quick=Gtk.Frame(label="System settings")
        qbox=Gtk.FlowBox();qbox.set_max_children_per_line(3);qbox.set_selection_mode(Gtk.SelectionMode.NONE);qbox.set_column_spacing(8);qbox.set_row_spacing(8);qbox.set_border_width(12);quick.add(qbox);root.pack_start(quick,False,False,0)
        for label,cmd in [("Network","nm-connection-editor"),("Sound","pavucontrol"),("Power","xfce4-power-manager-settings"),("Startup apps","xfce4-session-settings"),("Desktop settings","xfce4-settings-manager"),("Launcher themes","rofi-theme-selector")]:
            b=Gtk.Button(label=label);b.connect("clicked",self.launch_setting,cmd);qbox.add(b)
        self.status=Gtk.Label(label="Ready. Low-performance mode can help older machines stay responsive.");self.status.set_xalign(0);self.status.get_style_context().add_class("muted");root.pack_start(self.status,False,False,0)

    def launch_setting(self,_button,cmd):
        path=shutil.which(cmd)
        if not path:self.status.set_text(cmd+" is not installed.");return
        subprocess.Popen([path])

    def apply_wallpaper(self,*_):
        i=self.wall.get_active()
        if i<0:return
        path=self.wall_paths[i]
        subprocess.run(["xfconf-query","--create","-c","xfce4-desktop","-p","/backdrop/screen0/monitor0/workspace0/last-image","-t","string","-s",path],check=False,capture_output=True)
        subprocess.run(["xfconf-query","--create","-c","xfce4-desktop","-p","/backdrop/screen0/monitor0/workspace0/image-style","-t","int","-s","5"],check=False,capture_output=True)
        self.status.set_text("Wallpaper applied: "+os.path.basename(path))

    def apply_theme(self,*_):
        name=self.theme.get_active_text() or "Latitude-Quantum"
        subprocess.run(["xfconf-query","--create","-c","xsettings","-p","/Net/ThemeName","-t","string","-s",name],check=False,capture_output=True)
        subprocess.run(["xfconf-query","--create","-c","xsettings","-p","/Gtk/ThemeName","-t","string","-s",name],check=False,capture_output=True)
        self.status.set_text("Desktop theme set to "+name+". Reopen windows to refresh them.")

    def apply_accent(self,*_):
        name=self.accent.get_active_text() or "Violet";color=ACCENTS[name]
        path=os.path.expanduser("~/.config/gtk-3.0/gtk.css");os.makedirs(os.path.dirname(path),exist_ok=True)
        css=f"""/* Latitude OS 2 user accent: {name} */
@define-color theme_selected_bg_color {color};
@define-color theme_selected_fg_color #ffffff;
button:checked, check:checked, radio:checked {{ background-color: {color}; }}
button:hover {{ border-color: {color}; }}
progressbar progress, scale highlight {{ background-color: {color}; }}
"""
        with open(path,"w",encoding="utf-8") as f:f.write(css)
        self.status.set_text("Accent saved. Reopen apps to apply it everywhere.")

    def apply_position(self,*_):
        val=(self.position.get_active_text() or "Bottom").lower()
        cfg=os.path.expanduser("~/.config/tint2/tint2rc")
        os.makedirs(os.path.dirname(cfg),exist_ok=True)
        try:
            data=open(cfg,encoding="utf-8").read()
            setting,size={"bottom":("bottom center horizontal","100% 42"),"top":("top center horizontal","100% 42"),"left":("center left vertical","42 100%"),"right":("center right vertical","42 100%")}[val]
            if re.search(r"^panel_position\s*=.*$",data,re.M):data=re.sub(r"^panel_position\s*=.*$","panel_position = "+setting,data,flags=re.M)
            else:data="panel_position = "+setting+"\n"+data
            if re.search(r"^panel_size\s*=.*$",data,re.M):data=re.sub(r"^panel_size\s*=.*$","panel_size = "+size,data,flags=re.M)
            else:data="panel_size = "+size+"\n"+data
            open(cfg,"w",encoding="utf-8").write(data)
            subprocess.run(["pkill","-x","tint2"],capture_output=True)
            if shutil.which("tint2"):subprocess.Popen(["tint2","-c",cfg])
            self.status.set_text("Taskbar moved to the "+val+" edge.")
        except OSError as e:self.status.set_text(str(e))

    def toggle_low(self,*_):
        marker=os.path.expanduser("~/.config/latitude-os2/low-performance");os.makedirs(os.path.dirname(marker),exist_ok=True)
        if self.low.get_active():
            open(marker,"w").close();subprocess.run(["pkill","-x","picom"],capture_output=True)
            self.status.set_text("Low-performance mode enabled. Compositor effects are off.")
        else:
            try:os.remove(marker)
            except FileNotFoundError:pass
            if shutil.which("picom"):subprocess.Popen(["picom","--config",os.path.expanduser("~/.config/picom/picom.conf")])
            self.status.set_text("Standard visual mode enabled.")

if __name__=="__main__":
    w=Settings();w.connect("destroy",Gtk.main_quit);w.show_all();Gtk.main()
