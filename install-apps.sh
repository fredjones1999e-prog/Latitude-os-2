#!/usr/bin/env bash
# Installs Latitude OS 2 desktop apps and the branded XFCE session defaults on Debian 13 XFCE.
# This does not convert an existing OS into the full bootable Latitude OS 2 ISO.
set -euo pipefail
cd "$(dirname "$0")"
if [[ "${EUID}" -ne 0 ]]; then echo "Run: sudo ./install-apps.sh" >&2; exit 1; fi
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  python3-gi gir1.2-gtk-3.0 python3-psutil python3-cairo \
  xfce4-session xfce4-settings xfce4-terminal xfce4-power-manager \
  thunar thunar-volman firefox-esr \
  tint2 rofi picom papirus-icon-theme fonts-inter fonts-firacode \
  network-manager-gnome blueman mate-polkit pavucontrol \
  nmap lynis tcpdump wireshark ufw clamav clamav-freshclam openssl fail2ban \
  desktop-file-utils zsh zsh-syntax-highlighting zsh-autosuggestions \
  gimp inkscape vlc audacity libreoffice-writer libreoffice-calc libreoffice-impress \
  thunderbird keepassxc gparted gnome-disk-utility synaptic gufw timeshift restic borgbackup \
  smartmontools lm-sensors powertop fwupd power-profiles-daemon zram-tools thermald \
  usbutils pciutils iputils-ping dnsutils traceroute iproute2 ethtool simple-scan remmina \
  transmission-gtk gthumb ffmpegthumbnailer poppler-utils 7zip gstreamer1.0-libav \
  gstreamer1.0-plugins-good gstreamer1.0-plugins-bad iperf3
install -d /opt/latitude-os2/apps /usr/local/bin /usr/share/applications
install -m 755 apps/*.py /opt/latitude-os2/apps/
for pair in 'latitude-launcher:latitude_launcher.py' 'latitude-control-center:latitude_control_center.py' 'latitude-security-lab:latitude_security_lab.py' 'latitude-settings:latitude_settings.py' 'latitude-welcome:latitude_welcome.py' 'goobert-voip:latitude_voip.py' 'latitude-browser:latitude_browser.py' 'latitude-files:latitude_files.py' 'latitude-terminal:latitude_terminal.py' 'latitude-update-center:latitude_update_center.py' 'latitude-backup:latitude_backup.py' 'latitude-network-tools:latitude_network_tools.py' 'latitude-power-center:latitude_power_center.py' 'latitude-disk-center:latitude_disk_center.py' 'latitude-diagnostics:latitude_diagnostics.py' 'latitude-notes:latitude_notes.py' 'latitude-help:latitude_help.py'; do
  name=${pair%%:*}; file=${pair#*:}
  printf '#!/bin/sh\nexec /usr/bin/python3 /opt/latitude-os2/apps/%s "$@"\n' "$file" > "/usr/local/bin/$name"
  chmod 755 "/usr/local/bin/$name"
done
install -m 755 config/includes.chroot/usr/local/bin/latitude-panel /usr/local/bin/latitude-panel
install -m 755 config/includes.chroot/usr/local/bin/latitude-start-effects /usr/local/bin/latitude-start-effects
install -m 755 config/includes.chroot/usr/local/bin/latitude-sysinfo /usr/local/bin/latitude-sysinfo
cp -a config/includes.chroot/usr/local/bin/latitude-* /usr/local/bin/
install -d /usr/share/backgrounds/latitude-os-2 /usr/share/icons/hicolor/scalable/apps /usr/share/doc/latitude-os-2 /usr/share/xsessions
cp -a config/includes.chroot/usr/share/backgrounds/latitude-os-2/. /usr/share/backgrounds/latitude-os-2/
cp -a config/includes.chroot/usr/share/icons/hicolor/scalable/apps/. /usr/share/icons/hicolor/scalable/apps/
cp -a config/includes.chroot/usr/share/applications/. /usr/share/applications/
cp -a docs/. /usr/share/doc/latitude-os-2/
cp -a config/includes.chroot/usr/share/xsessions/. /usr/share/xsessions/
rm -f /usr/share/applications/latitude-installer.desktop
install -d /usr/share/themes/Latitude-Quantum/gtk-3.0 /usr/share/themes/Latitude-Cyan/gtk-3.0
for theme in Latitude-Quantum Latitude-Cyan; do
  if [[ -d /usr/share/themes/Adwaita ]]; then
    cp -a /usr/share/themes/Adwaita/. "/usr/share/themes/$theme/"
    [[ ! -f "/usr/share/themes/$theme/gtk-3.0/gtk-dark.css" ]] || cp "/usr/share/themes/$theme/gtk-3.0/gtk-dark.css" "/usr/share/themes/$theme/gtk-3.0/gtk.css"
  fi
done
cat >> /usr/share/themes/Latitude-Quantum/gtk-3.0/gtk.css <<'EOF_CSS'
@define-color theme_selected_bg_color #a855f7;
@define-color theme_selected_fg_color #ffffff;
button:hover { border-color: #a855f7; }
progressbar progress, scale highlight { background-color: #a855f7; }
EOF_CSS
cat >> /usr/share/themes/Latitude-Cyan/gtk-3.0/gtk.css <<'EOF_CSS'
@define-color theme_selected_bg_color #06b6d4;
@define-color theme_selected_fg_color #ffffff;
button:hover { border-color: #06b6d4; }
progressbar progress, scale highlight { background-color: #06b6d4; }
EOF_CSS
install -d /etc/xdg/autostart
cp -a config/includes.chroot/etc/xdg/autostart/. /etc/xdg/autostart/
# Seed the current invoking user's panel, theme, keyboard shortcuts and terminal preferences.
if [[ -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]]; then
  USER_HOME=$(getent passwd "$SUDO_USER" | cut -d: -f6)
  if [[ -n "$USER_HOME" && -d "$USER_HOME" ]]; then
    install -d "$USER_HOME/.config"
    cp -a config/includes.chroot/etc/skel/.config/. "$USER_HOME/.config/"
    install -m 644 config/includes.chroot/etc/skel/.zshrc "$USER_HOME/.zshrc"
    chown -R "$SUDO_USER":"$(id -gn "$SUDO_USER")" "$USER_HOME/.config"
  fi
fi
update-desktop-database || true
printf 'Latitude OS 2 desktop apps and user defaults installed. Log out and back in to start the custom taskbar.\n'
printf 'Note: this helper does not replace your existing bootloader, login manager, or OS identity.\n'
