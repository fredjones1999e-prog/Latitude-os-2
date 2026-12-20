# Latitude OS 2 architecture

## System layers

- **Base:** Debian 13 Trixie repositories, Linux kernel, systemd, apt/dpkg, Debian security updates and firmware packages.
- **Display/session:** Xorg, LightDM, XFCE session/window manager/desktop, GTK 3.
- **Shell:** Tint2 taskbar, Rofi theme, custom GTK Latitude Launcher, custom XFCE defaults, Picom optional compositor.
- **Applications:** GTK/Python tools under `/opt/latitude-os2/apps`, launched through `/usr/local/bin` wrappers and `.desktop` entries.
- **Hardware services:** NetworkManager, BlueZ, PipeWire/WirePlumber, UPower, udisks2/GVfs.
- **Installer:** Calamares with a Latitude OS 2 branding directory and Debian Calamares settings/module package.

## App boundaries

The launcher enumerates installed desktop entries through GIO. The Control Center reads operating-system metrics via `psutil`. Settings writes user-scoped GTK accent and Tint2 position settings and delegates device/network/audio controls to standard desktop utilities. Goobert VOIP opens the real HTTPS service in the installed browser. The Security Lab calls known defensive tools with bounded target validation.

## Performance strategy

- Avoid a full GNOME/KDE desktop metapackage.
- Use XFCE and Tint2 with limited autostart services.
- Do not enable a resident ClamAV scanning daemon.
- Keep Picom optional; low-performance mode disables it.
- Prefer kernel `i915` modesetting rather than forcing the old Intel Xorg DDX.
- Keep the app utilities in Python/GTK 3 so they share libraries already installed by the desktop.

## Build strategy

`auto/config` defines the ISO target. `config/package-lists/latitude-os.list.chroot` defines the package selection. `config/includes.chroot` overlays product configuration and assets into the target root filesystem. The live hooks add app launch wrappers and set branding after packages and includes are present. Calamares uses its settings sequence plus the live filesystem squashfs source.
