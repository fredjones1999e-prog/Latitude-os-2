# Installer and test notes

Latitude OS 2 configures Calamares with its own product name, logo, welcome artwork, module sequence and live SquashFS source. The installer is a high-risk part of any distribution because partition and bootloader changes can destroy data or leave an existing system unbootable.

Before a real installation:

1. Test the ISO in a disposable UEFI virtual machine.
2. Test Legacy BIOS boot separately if it is a supported target.
3. Install to a disposable VM disk and confirm the installed system reboots.
4. Confirm the installed user can log in and that NetworkManager, PipeWire, LightDM and the custom XFCE session start.
5. Confirm package repositories and system updates work after installation.
6. Test suspend/resume, Wi-Fi, audio, Bluetooth and the external display on the actual Latitude 3340.
7. Back up all data and verify the backup before touching a real disk.

Do not claim Secure Boot works until it is tested with an appropriate signed boot chain. The build configuration is amd64 ISO-hybrid media intended to support UEFI and legacy BIOS boot; firmware variants require separate testing.
