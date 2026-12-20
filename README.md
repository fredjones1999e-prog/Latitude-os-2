# LATITUDE OS 2

**REIMAGINE YOUR MACHINE.**

Latitude OS 2 is a custom, lightweight Debian-based operating system project for older 64-bit Dell Latitude laptops, with the Latitude 3340 as the primary target. It uses Debian 13 (Trixie) as its kernel, driver, package and security-update foundation, while replacing the stock desktop presentation with a custom Latitude-branded XFCE session, Tint2 taskbar, Rofi launcher, themes, icons, boot/login artwork and first-party tools.

> **Build status:** this repository is a buildable source project, not a prebuilt ISO. The ISO is produced by GitHub Actions or a Debian Trixie amd64 build machine. It has not yet been boot-tested on a physical Latitude 3340. Treat it as a development build until the release checklist has been completed.

## What's inside

### Custom Latitude desktop

- Latitude OS 2 boot branding, Plymouth splash, GRUB appearance and LightDM login screen.
- XFCE desktop session with a custom Tint2 taskbar, Rofi application launcher, dark GTK themes, Papirus icon theme and original wallpapers.
- Latitude Launcher with search, favorites, categories, running-app hints, quick settings and power options.
- Keyboard shortcuts: Super+Space (launcher), Super+E (files), Super+T (terminal), Super+B (browser), Super+N (notes), Super+U (updates), Super+D (diagnostics).
- Latitude Settings for wallpaper, accent color, themes, taskbar placement and low-performance mode.
- Optional Picom effects; low-performance mode disables the compositor.

### First-party Latitude apps

- **Latitude Control Center** — CPU, memory, disk, battery, network, uptime and temperature readings when supported.
- **Latitude Security Lab** — authorized private-network discovery, limited top-port auditing, Lynis local checks, UFW/Fail2ban status, ClamAV, TLS inspection and packet-analysis launchers.
- **Latitude Update Center** — refreshes APT metadata, simulates upgrades and requests confirmation before normal upgrades.
- **Latitude Backup** — makes timestamped `.tar.gz` archives of selected home folders. It refuses destinations inside the source folders and does not overwrite old backups.
- **Latitude Network Tools** — ping, DNS lookup and route diagnostics; it is not a scanner.
- **Latitude Power Center** — power profiles and battery status where supported.
- **Latitude Disk Center** — read-only disk inventory and launchers for GNOME Disks/GParted.
- **Latitude Diagnostics** — collects a local hardware/software report for review before sharing.
- **Latitude Notes** — local plain-text notes.
- **Latitude Help** — integrated getting-started guidance.
- **Latitude Files** (Thunar), **Latitude Terminal** (XFCE Terminal + Zsh), and **Latitude Browser** (Firefox ESR).

### Included desktop software

The full image also includes LibreOffice Writer/Calc/Impress, GIMP, Inkscape, VLC, Audacity, Thunderbird, KeePassXC, Remmina, Simple Scan, Transmission, GParted, GNOME Disks, Synaptic, GUFW, Timeshift, Restic, BorgBackup, SMART tools, sensor utilities and common hardware/network diagnostics. These programs do not start automatically; they remain available in the launcher to keep the idle desktop lightweight.

### GOOBERT VOIP

The Goobert VOIP entry opens the actual `https://goobert-voip-9.vercel.app/` service in Firefox ESR or another installed browser. It does not recreate, imitate or bundle its backend. Calls, messaging and account behavior depend on the actual service. The browser handles HTTPS microphone/camera permissions.

## Build the ISO on GitHub

1. Create a GitHub repository named `latitude-os-2`.
2. Upload the **contents** of this folder, including the hidden `.github` directory.
3. Commit everything to the `main` branch.
4. Open **Actions → Build LATITUDE OS 2 ISO → Run workflow**.
5. Download the `latitude-os-2-amd64-iso` artifact from the completed run.
6. Download the `latitude-os-2-build-diagnostics` artifact too if you need the build log or manifest.

The workflow runs inside Debian Trixie in a privileged Docker container, validates source files, builds the hybrid ISO, checks its checksum and uploads the artifacts. It has a six-hour timeout. A clean build may take around an hour, but timing varies with GitHub runner load, mirrors and package-cache state; there is no artificial delay added to force a specific duration.

See [docs/GITHUB_BUILD.md](docs/GITHUB_BUILD.md) and [docs/build-runtime.md](docs/build-runtime.md).

## Build locally

Use a real Debian 13 (Trixie) amd64 system or a Debian 13 VM with internet access. Do not try to build the ISO directly on Windows.

Suggested builder resources:

- 64-bit Intel/AMD system.
- 8 GB RAM recommended.
- At least 40 GB free disk space for the expanded chroot, packages and ISO output.
- Stable access to Debian mirrors.

```bash
sudo ./prepare-build.sh
./scripts/validate.sh
sudo ./build.sh
```

The ISO and SHA-256 checksum appear in the project root when the build succeeds. Use `make check`, `make prepare`, `make build`, and `make clean` as shortcuts.

## Make a bootable USB

Use a USB drive of at least 16 GB. Writing the ISO erases the selected USB drive.

- Windows: use [Rufus](https://rufus.ie/), select the ISO and the correct USB device, then write it.
- Linux: use a graphical image writer or a carefully verified `dd` command. Check the device with `lsblk`; never guess a disk name.

## Install on a Dell Latitude 3340

1. Back up all important files.
2. Boot from the USB using the Dell F12 one-time boot menu.
3. Select the UEFI USB option first; test Legacy BIOS separately if required.
4. Test Wi-Fi, Bluetooth, audio, microphone, keyboard, touchpad, brightness, suspend/resume and external display in live mode.
5. Open **Install Latitude OS 2** and follow Calamares.
6. Read partitioning choices carefully. Erasing/replacing a disk can permanently remove files and other operating systems.
7. Reboot and remove the USB when asked.

The Latitude 3340 shipped with different processors, RAM amounts, storage and wireless cards. This project targets `amd64` and includes common Intel/Realtek/Broadcom/Atheros firmware, but compatibility must be tested on the exact machine. See [docs/hardware.md](docs/hardware.md).

## Safety and limitations

- Use Latitude Security Lab only on devices and networks you own or have explicit permission to assess. Network discovery/port auditing requires a consent checkbox and is limited to private IPv4 networks with at most 256 addresses.
- Never use packet-capture tools on traffic you are not authorized to inspect.
- Disk utilities can erase data. Latitude Disk Center's inventory view is read-only, but GNOME Disks and GParted can modify disks.
- Latitude Backup is a simple personal-folder archive tool, not a complete disaster-recovery system. Keep multiple copies on separate devices.
- A static validation pass does not prove GUI behavior, installer correctness, ISO bootability or hardware compatibility.
- Secure Boot, suspend/resume and every Latitude 3340 hardware variant require real testing before release.
- Debian is the technical foundation. A Linux operating system necessarily uses a kernel, init system, libraries, firmware and maintained upstream applications. The stock Debian desktop look and default layout are replaced with Latitude OS 2 branding and configuration; the OS does not fork or rewrite all Debian system components.

## Development checks

```bash
./scripts/validate.sh
python3 -m unittest discover -s tests -v
```

These checks cover Python syntax, shared safety helpers, XML, desktop entries and shell syntax. They are not a substitute for building and boot-testing the ISO.

## Directory layout

```text
latitude-os-2/
├── .github/workflows/       GitHub Actions ISO builder
├── apps/                    Python/GTK apps and shared policy helpers
├── assets/icons/            Source SVG app icons
├── auto/                    live-build configuration entry point
├── config/
│   ├── hooks/live/          image branding and cleanup hooks
│   ├── includes.chroot/     files installed into the live filesystem
│   └── package-lists/       curated desktop and application packages
├── docs/                    build, app, hardware, performance and security docs
├── scripts/                 validation and release helpers
├── tests/                   dependency-free unit tests
├── wallpapers/              original desktop wallpapers
├── build.sh                 builds the hybrid ISO
├── prepare-build.sh         installs ISO builder dependencies
└── install-apps.sh          installs Latitude apps onto Debian XFCE
```

## Legal and trademarks

Latitude OS 2 is an independent community project and is not affiliated with or endorsed by Dell Technologies. Debian, XFCE, Firefox, Calamares and other included software retain their respective names, trademarks and licenses. Review `LICENSES.md` and package copyright information for license obligations.
