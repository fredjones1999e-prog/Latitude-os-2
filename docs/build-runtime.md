# ISO build time and resources

The full Latitude OS 2 image is deliberately larger than the original desktop-only build. It now installs office, creative, media, mail, password-vault, storage, diagnostics and remote-access applications in addition to the lightweight desktop and custom tools.

A clean build downloads the package set, resolves dependencies, installs a chroot filesystem, runs branding hooks, builds a compressed SquashFS root, and produces hybrid boot media. This may take around an hour on some GitHub-hosted runs, but the exact time depends on mirror speed, runner load, package-cache state and upstream package changes. The workflow has a six-hour job timeout; it does not insert artificial delays to force a one-hour duration.

## Build runner expectations

- GitHub Actions Ubuntu 24.04 runner with Docker available.
- `amd64` Debian Trixie container with privileged mount/chroot support.
- Reliable access to Debian package mirrors.
- Several GB of temporary working storage. The build expands far beyond the final compressed ISO.
- The output artifact is an ISO plus SHA-256 checksum. Diagnostic logs are retained separately even when a build fails.

## Output files

- `latitude-os-2-*.iso` — bootable amd64 hybrid image.
- `*.iso.sha256` — SHA-256 checksum.
- `build-manifest.txt` — version, commit, target suite, architecture and image name.
- `build.log` — live-build output retained as a troubleshooting artifact.

A successful Actions job only means the build command completed. Always boot-test the ISO in a VM and then on the intended laptop before installing it.
