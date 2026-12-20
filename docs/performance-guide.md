# Performance guide — Latitude 3340

The Latitude 3340 exists with different processors, memory sizes, storage devices and wireless cards. The default build is intended to remain usable on older dual-core Intel hardware and modest RAM, but exact performance must be measured on the target laptop.

## Design decisions

- XFCE session, Tint2 taskbar and Rofi launcher rather than a full GNOME/KDE session.
- Picom compositor is optional and disabled by Latitude Settings' low-performance mode.
- No heavy office, media, backup or creative app is added to desktop autostart.
- ZRAM compresses memory pages under pressure; it does not replace adequate RAM or disk space.
- NetworkManager, BlueZ, PipeWire/WirePlumber, UPower and udisks2 are retained for hardware usability.
- Browser tabs, LibreOffice documents, GIMP images and video editing can still use substantial memory. Close unused apps on low-RAM machines.

## Suggested hardware profiles

| Machine | Recommended use |
|---|---|
| 4 GB RAM, HDD | Enable low-performance mode; use one or two browser tabs; avoid opening multiple creator apps. SSD upgrade is strongly recommended. |
| 8 GB RAM, SSD | Standard mode should be comfortable for everyday browsing, office documents and light image work. |
| 16 GB RAM, SSD | Standard mode can handle more simultaneous apps, subject to the CPU and cooling condition. |

These are practical starting points, not benchmark guarantees.

## Low-performance mode

Open **Latitude Settings → Performance → Low-performance mode**. This stops Picom and leaves the normal window manager in charge of compositing. The setting is stored in `~/.config/latitude-os2/low-performance`.

## Battery and thermal advice

Use Latitude Power Center to select Power Saver or Balanced when the hardware supports power-profiles-daemon. Keep vents clear, check fan condition, and use the laptop on a hard surface. Temperature readings are not exposed on every firmware configuration.
