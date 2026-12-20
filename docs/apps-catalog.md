# LATITUDE OS 2 — application catalog

This catalog describes the desktop apps shipped in the current source project. Some are first-party Python/GTK tools; others are carefully branded launchers for maintained upstream applications. Reusing mature engines avoids duplicating large, security-sensitive projects such as browsers, media players, disk partitioners, and office suites.

## Latitude OS applications

| Application | What it does |
|---|---|
| Latitude Launcher | Search, categories, favorites, running-app hints, quick settings, and power menu. |
| Latitude Control Center | CPU, RAM, storage, battery, network, uptime, and temperature telemetry when supported. |
| Latitude Settings | Wallpaper, theme, accent, taskbar placement, low-performance mode, and quick system settings. |
| Latitude Browser | Starts Firefox ESR with the Latitude browser identity. |
| Goobert VOIP | Opens the real Goobert VOIP HTTPS service; no copied or simulated backend. |
| Latitude Files | Starts Thunar using the Latitude Files identity. |
| Latitude Terminal | Opens XFCE Terminal with the custom Zsh profile. |
| Latitude Security Lab | Authorized private-network discovery, bounded port audit, local audit, firewall, ClamAV, TLS and packet tools. |
| Latitude Update Center | Refreshes APT metadata, simulates upgrades, and asks before installing regular upgrades. |
| Latitude Backup | Creates timestamped compressed archives of selected home folders without overwriting older backups. |
| Latitude Network Tools | Ping, DNS and route diagnostics; it is not a network scanner. |
| Latitude Power Center | Selects power-profiles-daemon profiles and displays battery status where available. |
| Latitude Disk Center | Read-only `lsblk` device inventory plus links to GNOME Disks and GParted. |
| Latitude Diagnostics | Collects local hardware, storage, network and sensor information into a reviewable report. |
| Latitude Notes | Stores plain-text notes in the user's local data directory. |
| Latitude OS 2 Help | Built-in getting started guide and local documentation links. |

## Branded upstream applications

- Latitude Office → LibreOffice Writer, Calc and Impress.
- Latitude Image Studio → GIMP.
- Latitude Vector Studio → Inkscape.
- Latitude Media Player → VLC.
- Latitude Audio Editor → Audacity.
- Latitude Mail → Thunderbird.
- Latitude Password Vault → KeePassXC.
- Latitude Software Center → Synaptic.
- Latitude Firewall Center → GUFW.
- Latitude Remote Desktop → Remmina.
- Latitude Scanner → Simple Scan.
- Latitude Bluetooth Manager → Blueman.
- Latitude Downloads → Transmission GTK for torrent downloads (use only for content you have rights to download).
- Latitude System Restore → Timeshift for local system snapshots.
- Latitude Network Settings → NetworkManager connection editor.
- Latitude Sound Center → PulseAudio/PipeWire volume control.
- Latitude Lock Screen → XFCE screen locker.
- Latitude File Search → Catfish.
- Latitude Startup Manager → XFCE session settings.
- Latitude Notification Settings → XFCE notification configuration.

## Utility applications

The image also includes a calculator, text editor, screenshot utility, image viewer, archive manager, file search, system monitor, process monitor, Wi-Fi and Bluetooth helpers, printer/scanner support, hardware information utilities, and a terminal-based process monitor.

## Performance policy

Apps are available in the launcher but do not start automatically. The default session only starts the core display, panel, network/power helpers, notification service and welcome app. Heavy creative and productivity applications should be opened only when needed on machines with limited RAM.
