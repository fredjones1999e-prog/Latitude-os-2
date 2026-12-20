# LATITUDE OS 2

**REIMAGINE YOUR MACHINE.**

Latitude OS 2 is a custom, lightweight Debian-based live operating system project targeted at older 64-bit Dell Latitude laptops, especially the Latitude 3340. The project uses Debian 13 (Trixie) packages and a deliberately curated XFCE session with a custom GTK themes, tint2 taskbar, Latitude Launcher, original wallpapers, branded login/boot screens, and purpose-built desktop tools. The desktop does not use Debian’s stock wallpaper, stock panel layout, or default desktop branding; Debian is the underlying package and kernel base.

> **Project status:** this ZIP contains the OS source tree and live-build configuration. It is not a prebuilt ISO. The ISO must be built on a Debian 13 amd64 machine with internet access. The current working environment could not reach Debian package mirrors, so an ISO could not be produced or boot-tested during this run. The Python app sources and configuration scripts received static syntax checks only.

## What is included

- **Custom desktop:** Latitude dark theme, purple/cyan accents, custom tint2 taskbar, Rofi theme, desktop shortcuts, keyboard shortcuts, LightDM greeter branding, GRUB styling, and a Plymouth splash theme.
- **Latitude Launcher:** searchable installed apps, category filters, favorites, quick system links, and power actions.
- **Latitude Control Center:** CPU, memory, disk, battery, network, uptime, and device identity display.
- **Latitude Settings:** wallpaper selection, accent colors, taskbar position, low-performance mode, and shortcuts to sound/network/power/startup controls.
- **Goobert VOIP:** opens the real `https://goobert-voip-9.vercel.app/` service in Firefox ESR (or Chromium if installed). It does not imitate or replace the service backend. WebRTC microphone/camera access is handled by the browser's normal HTTPS permission prompts.
- **Latitude Browser:** a Latitude-branded app entry that opens Firefox ESR. Firefox provides tabs, history, bookmarks, downloads, search, and privacy controls; the project does not ship a new browser engine.
- **Latitude Files and Latitude Terminal:** branded launchers for Thunar and XFCE Terminal. Latitude Terminal opens Zsh with command syntax highlighting, autosuggestions, persistent history, tabs, a purple/cyan prompt, and a `sysinfo` command.
- **Latitude Security Lab:** permission-gated local-network discovery, common TCP port auditing, local Lynis audit, firewall status, ClamAV Downloads scan, Wireshark, and tcpdump. Network scan targets are restricted in the UI to private IPv4 ranges of at most 256 addresses.
- **Installer:** Calamares with a Latitude OS 2 branding configuration, using Debian's installer modules as a starting point.
- **Hardware support:** Linux kernel, Intel microcode, Intel graphics firmware, Intel wireless firmware, Realtek/Broadcom/Atheros firmware, NetworkManager, BlueZ, PipeWire, and power-management tools.

## Build the ISO on GitHub Actions

A GitHub Actions workflow is included at `.github/workflows/build-iso.yml`. Upload the contents of this project folder to a GitHub repository (including the hidden `.github` directory), then open **Actions → Build LATITUDE OS 2 ISO → Run workflow**. The workflow builds the image inside Debian Trixie and uploads the `.iso` plus its SHA-256 checksum as the `latitude-os-2-amd64-iso` artifact. See [docs/GITHUB_BUILD.md](docs/GITHUB_BUILD.md) for the upload steps.

The artifact is temporary and is retained for 14 days; it is not a GitHub Release. GitHub-hosted builds are subject to runner time, disk, and artifact limits.

## Build a bootable ISO

Build the ISO from a real Debian 13 (Trixie) amd64 installation. Do not build directly on Windows. A Debian 13 virtual machine is acceptable if it has enough storage and internet access.

Suggested build-machine resources:

- 64-bit Intel/AMD processor.
- 8 GB RAM recommended for the build process.
- At least 35 GB free disk space.
- Reliable internet access to Debian repositories.

1. Extract this ZIP on the Debian 13 build machine.
2. Open a terminal in the extracted `latitude-os-2` directory.
3. Install the builder dependencies:

   ```bash
   sudo ./prepare-build.sh
   ```

4. Build the live system:

   ```bash
   sudo ./build.sh
   ```

5. When the build succeeds, the ISO will be in the project directory. A SHA-256 checksum file will be created beside it.

The live-build configuration targets Debian Trixie (`amd64`) and requests an ISO-hybrid image. On amd64, live-build configures BIOS and UEFI boot support using its supported bootloader defaults. The resulting ISO should still be tested on both firmware modes before general distribution.

## Make a bootable USB

Use an 8 GB or larger USB drive. **Writing the ISO erases the USB drive.**

- On Windows, open [Rufus](https://rufus.ie/), select the ISO and USB drive, then write it. When asked, use the recommended DD image mode if Rufus offers it.
- On Linux, identify the USB device carefully with `lsblk`, then write the ISO using a disk-image writer. Do not guess the device name; selecting the wrong disk destroys data.

## Install on the Latitude 3340

1. Back up personal files first.
2. Insert the USB drive and turn on the laptop.
3. Press **F12** during startup to open the Dell one-time boot menu.
4. Choose the USB drive. Try the UEFI entry first; use Legacy mode only if that is how the machine is configured.
5. Test Wi-Fi, audio, keyboard, touchpad, brightness, and external display in the live session before installing.
6. Open **Install Latitude OS 2** and follow the Calamares installer.
7. Read the disk/partition screen carefully. Selecting an erase/replace option can remove existing operating systems and files.
8. Reboot and remove the USB drive when prompted.

The Latitude 3340 was sold in multiple hardware configurations. Wi-Fi cards, storage, RAM, CPU generation, and firmware differ. The image includes common firmware packages, but compatibility must be checked on the exact laptop before installation.

## First use

- Press **Super + Space** to open Latitude Launcher.
- Press **Super + E** for Latitude Files.
- Press **Super + T** for Latitude Terminal.
- Press **Super + B** for Latitude Browser.
- In Latitude Terminal, type `sysinfo` for CPU, memory, disk, kernel, and uptime details.
- Open **Goobert VOIP** from the launcher. Allow microphone access when Firefox asks. Use the website's own controls for calls and messages.
- Open **Latitude Settings** to change wallpaper/accent/taskbar placement or enable low-performance mode.

## Latitude Security Lab safety

Only scan a network or host that you own or have explicit permission to assess. Network discovery and port auditing require the authorization checkbox and accept only private IPv4 networks with 256 addresses or fewer. This is a defensive diagnostics tool; it does not include exploitation, credential capture, malware deployment, stealth access, or destructive actions.

Wireshark/tcpdump packet capture may require administrator permission and may expose sensitive traffic. Capture only traffic you are authorized to inspect. Lynis performs local configuration checks; it does not prove that a system is vulnerability-free.

## Important technical notes

- **Debian is the foundation, not the visual product.** A Linux distribution still needs a kernel, init system, libraries, package manager, device drivers, and upstream applications. Latitude OS 2 customizes the user-facing shell, branding, app selection, and configuration while retaining Debian's package and security update infrastructure.
- **Not every app is a newly written engine.** Latitude Browser is a branded launcher for Firefox ESR; Latitude Files uses Thunar; Latitude Terminal uses XFCE Terminal. Those upstream applications are kept because reimplementing a browser, file manager, or terminal would make the OS heavier and less reliable on older hardware.
- **Goobert VOIP remains the real web service.** This project only provides a desktop launcher. Website features, login, calls, chat, and server availability depend on the Goobert VOIP service itself.
- **The installer needs real-world testing.** Test Calamares in a virtual machine first, then on spare hardware, before installing to a machine with important data.
- **No hardware model is guaranteed.** The exact Dell 3340 configuration should be tested in live mode.

## Local app development / testing

To install the Latitude desktop app sources on an existing Debian 13 XFCE machine (this does not convert it into the full ISO build), run:

```bash
sudo ./install-apps.sh
```

Then open the applications from the menu or run `latitude-launcher`.

Run static project checks with:

```bash
./scripts/validate.sh
```

These checks validate Python syntax, XML, and shell syntax. They do not prove GUI runtime behavior, installer correctness, hardware support, or ISO bootability.

## Directory map

```text
latitude-os-2/
├── apps/                         Python/GTK desktop applications
├── auto/config                    live-build target and ISO settings
├── config/
│   ├── hooks/live/                image branding and cleanup hooks
│   ├── package-lists/             curated Debian package selection
│   └── includes.chroot/           files installed into the live OS
├── docs/                         hardware, architecture and security notes
├── scripts/                      static validation tools
├── wallpapers/                   original Latitude OS 2 wallpapers
├── build.sh                      builds the bootable ISO
├── prepare-build.sh              installs live-build dependencies
└── install-apps.sh                installs the apps on Debian 13 XFCE
```

## Credits and trademarks

Latitude OS 2 is an independent community project and is not affiliated with or endorsed by Dell Technologies. Debian, XFCE, Firefox, Calamares, Nmap, Wireshark, and the other included projects retain their respective names, licenses, and trademarks. See `LICENSES.md`.
