# Upgrade and maintenance policy

- Keep the base on Debian Stable Trixie during the Latitude OS 2 series unless a deliberate release migration is planned.
- Retain Debian repositories and security updates; do not replace APT with an untrusted package source.
- Use Latitude Update Center to review the normal APT upgrade plan before installation.
- Keep custom apps and configuration under `/opt/latitude-os2`, `/usr/local/bin`, `/usr/share/applications`, `/usr/share/icons`, `/etc/skel`, and `config/includes.chroot`.
- Avoid editing generated `binary/`, `chroot/`, `cache/`, or ISO files by hand. Change source config and rebuild.
- Record package changes in `config/package-lists/` and describe visible behavior changes in `CHANGELOG.md`.
- Test upgrades in a disposable VM before applying a new image to a daily-use laptop.
