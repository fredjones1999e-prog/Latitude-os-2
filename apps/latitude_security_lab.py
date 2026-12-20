#!/usr/bin/env python3
"""Authorized-only local network and host security auditing dashboard."""
import ipaddress, os, re, shutil, subprocess, threading, datetime
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

CSS = b"window{background:#0b0d15;color:#edf0ff} entry,textview{background:#131a29;color:#e8edff;border:1px solid #34405e;border-radius:8px;padding:8px} button{background:#171d2c;color:#edf0ff;border:1px solid #38435f;border-radius:10px;padding:9px} button:hover{border-color:#a855f7} label.muted{color:#9ba7c4}"

class SecurityLab(Gtk.Window):
    def __init__(self):
        super().__init__(title="LATITUDE SECURITY LAB")
        self.set_default_size(950, 690); self.set_position(Gtk.WindowPosition.CENTER); self.set_icon_name("latitude-security-lab")
        css=Gtk.CssProvider(); css.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12); root.set_border_width(20); self.add(root)
        title=Gtk.Label(label="LATITUDE SECURITY LAB"); title.set_xalign(0); title.set_markup('<span size="x-large" weight="bold">LATITUDE SECURITY LAB</span>'); root.pack_start(title,False,False,0)
        desc=Gtk.Label(label="Defensive diagnostics for systems and networks you own or are explicitly allowed to test."); desc.set_xalign(0); desc.get_style_context().add_class("muted"); root.pack_start(desc,False,False,0)
        row=Gtk.Box(spacing=8); root.pack_start(row,False,False,0)
        self.target=Gtk.Entry(); self.target.set_placeholder_text("Private network CIDR, e.g. 192.168.1.0/24"); self.target.set_text("192.168.1.0/24"); row.pack_start(self.target,True,True,0)
        self.consent=Gtk.CheckButton(label="I own this network or have permission to test it"); root.pack_start(self.consent,False,False,0)
        tlsrow=Gtk.Box(spacing=8); root.pack_start(tlsrow,False,False,0)
        self.tls_host=Gtk.Entry(); self.tls_host.set_placeholder_text("HTTPS host for certificate check, e.g. example.com"); tlsrow.pack_start(self.tls_host,True,True,0)
        tls_button=Gtk.Button(label="Inspect TLS certificate"); tls_button.connect("clicked",self.tls_check); tlsrow.pack_start(tls_button,False,False,0)
        actions=Gtk.FlowBox(); actions.set_max_children_per_line(3); actions.set_selection_mode(Gtk.SelectionMode.NONE); actions.set_column_spacing(8); actions.set_row_spacing(8); root.pack_start(actions,False,False,0)
        for label,cb in [("Discover local devices",self.scan_network),("Audit common TCP ports",self.port_audit),("Audit this computer",self.audit_host),("Open Wireshark",lambda *_:self.launch("wireshark")),("Live packet diagnostics",lambda *_:self.launch_terminal("sudo tcpdump -i any -nn")),("Firewall status",self.firewall_status),("Enable firewall",self.enable_firewall),("Disable firewall",self.disable_firewall),("Fail2ban status",self.fail2ban_status),("Update ClamAV signatures",self.update_signatures),("Malware scan",self.malware_scan)]:
            b=Gtk.Button(label=label); b.connect("clicked",cb); actions.add(b)
        self.status=Gtk.Label(label="Ready. Select an action; network scans are restricted to private IPv4 ranges up to 256 addresses."); self.status.set_xalign(0); self.status.get_style_context().add_class("muted"); root.pack_start(self.status,False,False,0)
        sc=Gtk.ScrolledWindow(); sc.set_vexpand(True); root.pack_start(sc,True,True,0)
        self.output=Gtk.TextView(); self.output.set_editable(False); self.output.set_monospace(True); self.output.set_wrap_mode(Gtk.WrapMode.WORD_CHAR); sc.add(self.output)
        footer=Gtk.Box(spacing=8); save=Gtk.Button(label="Export report"); save.connect("clicked",self.export_report); footer.pack_start(save,False,False,0); root.pack_start(footer,False,False,0)
        self.write("Latitude Security Lab started. No exploit or credential-harvesting functionality is included.\n")

    def write(self, text):
        buf=self.output.get_buffer(); end=buf.get_end_iter(); buf.insert(end,text); mark=buf.create_mark(None,buf.get_end_iter(),False); self.output.scroll_to_mark(mark,0.0,True,0,1)

    def set_status(self,text): self.status.set_text(text)
    def begin(self,text):
        self.set_status(text+"…"); self.write("\n["+datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")+"] "+text+"\n")

    def worker(self, label, fn):
        self.begin(label)
        def run():
            try: result=fn()
            except Exception as e: result=f"ERROR: {e}"
            GLib.idle_add(self.write,str(result)+"\n"); GLib.idle_add(self.set_status,label+" finished.")
        threading.Thread(target=run,daemon=True).start()

    def scan_network(self,*_):
        if not self.consent.get_active():
            self.set_status("Confirm authorization before running a network scan."); return
        raw=self.target.get_text().strip()
        try: net=ipaddress.ip_network(raw,strict=False)
        except ValueError: self.set_status("Enter a valid CIDR network."); return
        if net.version != 4 or not net.is_private or net.num_addresses > 256:
            self.set_status("Only private IPv4 networks containing at most 256 addresses are allowed."); return
        if not shutil.which("nmap"):
            self.set_status("Nmap is not installed."); return
        def run():
            p=subprocess.run(["nmap","-sn","-n",str(net)],capture_output=True,text=True,timeout=180)
            return p.stdout + ("\n"+p.stderr if p.stderr else "")
        self.worker(f"Discovery scan: {net}",run)

    def port_audit(self,*_):
        if not self.consent.get_active():
            self.set_status("Confirm authorization before running a port audit."); return
        raw=self.target.get_text().strip()
        try: net=ipaddress.ip_network(raw,strict=False)
        except ValueError: self.set_status("Enter a valid CIDR network."); return
        if net.version != 4 or not net.is_private or net.num_addresses > 256:
            self.set_status("Only private IPv4 networks containing at most 256 addresses are allowed."); return
        if not shutil.which("nmap"):
            self.set_status("Nmap is not installed."); return
        def run():
            p=subprocess.run(["nmap","-sT","-n","-T3","--top-ports","50",str(net)],capture_output=True,text=True,timeout=600)
            return p.stdout + ("\n"+p.stderr if p.stderr else "")
        self.worker(f"Authorized common TCP port audit: {net}",run)

    def audit_host(self,*_):
        if not shutil.which("lynis"):
            self.set_status("Lynis is not installed."); return
        executable=shutil.which("lynis")
        command=["pkexec",executable,"audit","system","--quick","--no-colors"] if shutil.which("pkexec") else [executable,"audit","system","--quick","--no-colors"]
        self.worker("Local Lynis security audit",lambda: (lambda p: p.stdout or p.stderr)(subprocess.run(command,capture_output=True,text=True,timeout=600)))

    def firewall_status(self,*_):
        def run():
            cmd=subprocess.run(["ufw","status","verbose"],capture_output=True,text=True,timeout=20)
            return cmd.stdout or cmd.stderr
        self.worker("Firewall status",run)

    def confirm_firewall_action(self, action):
        dialog=Gtk.MessageDialog(transient_for=self,flags=0,message_type=Gtk.MessageType.WARNING,buttons=Gtk.ButtonsType.YES_NO,text=f"{action.title()} the local firewall?")
        dialog.format_secondary_text("This changes firewall policy on this computer. Review existing network access before continuing.")
        response=dialog.run();dialog.destroy()
        if response != Gtk.ResponseType.YES:return
        if not shutil.which("pkexec"):
            self.set_status("pkexec is not installed; cannot request administrator access.");return
        self.worker(f"{action.title()} UFW firewall",lambda: (lambda p: p.stdout or p.stderr)(subprocess.run(["pkexec","ufw","--force",action],capture_output=True,text=True,timeout=60)))

    def enable_firewall(self,*_):
        self.confirm_firewall_action("enable")

    def disable_firewall(self,*_):
        self.confirm_firewall_action("disable")

    def fail2ban_status(self,*_):
        def run():
            cmd=subprocess.run(["systemctl","status","fail2ban","--no-pager"],capture_output=True,text=True,timeout=20)
            return cmd.stdout or cmd.stderr
        self.worker("Fail2ban service status",run)

    def update_signatures(self,*_):
        if not shutil.which("pkexec"):
            self.set_status("pkexec is not installed; cannot request administrator access."); return
        self.worker("Update ClamAV signatures",lambda: (lambda p: p.stdout or p.stderr)(subprocess.run(["pkexec","systemctl","restart","clamav-freshclam.service"],capture_output=True,text=True,timeout=600)))

    def malware_scan(self,*_):
        if not shutil.which("clamscan"):
            self.set_status("ClamAV is not installed."); return
        folder=os.path.expanduser("~/Downloads")
        self.worker("ClamAV Downloads scan",lambda: subprocess.run(["clamscan","-r","--infected","--no-summary",folder],capture_output=True,text=True,timeout=600).stdout)

    def launch(self, command):
        if not shutil.which(command): self.set_status(command+" is not installed."); return
        subprocess.Popen([command])
    def launch_terminal(self, command):
        if shutil.which("xfce4-terminal"): subprocess.Popen(["xfce4-terminal","--command",command])
        else: self.set_status("Terminal application is not installed.")

    def tls_check(self,*_):
        host=self.tls_host.get_text().strip()
        if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}",host) or host.startswith(".") or host.endswith(".") or ".." in host:
            self.set_status("Enter a valid host name without a URL or port."); return
        if not shutil.which("openssl"):
            self.set_status("OpenSSL is not installed."); return
        def run():
            cmd=subprocess.run(["openssl","s_client","-connect",host+":443","-servername",host,"-brief"],input="",capture_output=True,text=True,timeout=30)
            return (cmd.stdout+"\n"+cmd.stderr).strip()[:6000]
        self.worker("TLS certificate inspection: "+host,run)

    def export_report(self,*_):
        buf=self.output.get_buffer(); text=buf.get_text(buf.get_start_iter(),buf.get_end_iter(),True)
        folder=os.path.expanduser("~/Documents"); os.makedirs(folder,exist_ok=True)
        path=os.path.join(folder,"Latitude-Security-Report-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S")+".txt")
        with open(path,"w",encoding="utf-8") as f:f.write(text)
        self.set_status("Report exported to "+path)

if __name__ == "__main__":
    win=SecurityLab(); win.connect("destroy",Gtk.main_quit); win.show_all(); Gtk.main()
