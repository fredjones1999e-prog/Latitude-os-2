# Latitude 3340 hardware notes

The Latitude 3340 is an older laptop family, not one identical bill of materials. Before installation, inspect the actual machine:

```bash
lscpu
lspci -nnk
lsusb
lsblk -o NAME,SIZE,MODEL,TRAN
rfkill list
```

The project targets `amd64` and includes the standard Linux `i915` graphics stack through the kernel and Mesa, Intel microcode, `firmware-iwlwifi`, and common Realtek/Broadcom/Atheros firmware. It includes NetworkManager, BlueZ, PipeWire, UPower, and XFCE power management.

For Intel HD 4400 / Haswell generation hardware, the kernel's `i915` driver is the baseline. `i965-va-driver` is included for legacy VA-API acceleration; `intel-media-va-driver` is aimed at newer Intel generations and is not a substitute for the i965 stack on older hardware.

Test Wi-Fi, Bluetooth, audio output/input, suspend/resume, brightness keys, touchpad, and external monitors from the live USB. If Wi-Fi is missing, identify the exact PCI/USB device and check the kernel log (`journalctl -k`) before installing. Firmware packages cannot make unsupported hardware work, and some OEM wireless cards may require additional drivers.

The build targets BIOS and UEFI bootable amd64 media. Secure Boot behavior, BIOS settings, legacy option ROMs, and individual firmware revisions require testing on the target laptop.

Recommended live-mode test checklist:

- Cold boot and reboot from USB in UEFI mode.
- If needed, test Legacy BIOS mode separately.
- Confirm Intel graphics and correct display resolution.
- Connect to Wi-Fi and transfer a small file.
- Pair a Bluetooth device.
- Test speakers, headphones, and microphone.
- Test keyboard, touchpad, brightness, and function keys.
- Test suspend/resume and battery reporting.
- Attach an external monitor and USB storage device.
