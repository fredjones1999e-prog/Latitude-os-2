# Pre-release test checklist

Do not distribute or install a generated image until these checks are complete.

## Build
- [ ] Build from a clean Debian 13 amd64 host with `sudo ./build.sh`.
- [ ] Confirm the ISO and SHA-256 checksum exist.
- [ ] Inspect the ISO volume/application labels; no Debian Live branding should remain in the boot identity.

## Firmware and boot
- [ ] Boot a UEFI virtual machine.
- [ ] Boot a Legacy BIOS virtual machine.
- [ ] Test Secure Boot separately; do not claim it works until verified.
- [ ] Confirm the custom GRUB/boot splash and LightDM login branding appear.

## Desktop and applications
- [ ] Confirm Latitude Launcher search, categories, favorites, running-app list, quick links, and power menu.
- [ ] Confirm Tint2 starts, icons display, and taskbar position changes work.
- [ ] Confirm both GTK themes and all wallpapers apply.
- [ ] Confirm low-performance mode stops Picom and restores it when disabled.
- [ ] Confirm Zsh syntax highlighting, autosuggestions, tabs, history, and `sysinfo`.
- [ ] Confirm Goobert VOIP opens the real HTTPS site and microphone permission works.
- [ ] Confirm Firefox tabs, bookmarks, downloads, history, and privacy controls.
- [ ] Confirm camera/microphone and PipeWire audio on the exact laptop.

## Hardware
- [ ] Test the exact Latitude 3340 Wi-Fi card and firmware.
- [ ] Test Bluetooth pairing.
- [ ] Test speaker, headphones, microphone, and volume keys.
- [ ] Test keyboard, touchpad, function keys, brightness, and suspend/resume.
- [ ] Test battery reporting, temperature sensors, and external display.
- [ ] Test USB mass storage and external drives.

## Installer
- [ ] Test Calamares in a disposable UEFI virtual machine.
- [ ] Test Calamares in a disposable BIOS virtual machine.
- [ ] Confirm the correct LightDM session is installed and the system reboots into Latitude OS 2.
- [ ] Verify apt repositories and updates after installation.
- [ ] Verify the bootloader survives a kernel update.
- [ ] Confirm no Debian-branded installer/helper desktop entries remain visible.

## Security tools
- [ ] Confirm the GUI refuses network scan without the authorization checkbox.
- [ ] Confirm the GUI rejects public IPv4 ranges and networks larger than 256 addresses.
- [ ] Confirm device discovery and common-port audit report only the entered private subnet.
- [ ] Confirm Lynis, UFW, Fail2ban, ClamAV, OpenSSL TLS inspection, Wireshark, and tcpdump launch.
- [ ] Confirm exported reports save under the user's Documents directory.
