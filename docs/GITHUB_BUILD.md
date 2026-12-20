# Build LATITUDE OS 2 with GitHub Actions

The repository includes a workflow at `.github/workflows/build-iso.yml`. It runs static checks, builds a Debian Trixie `amd64` hybrid ISO inside a privileged Docker container, verifies the generated checksum, and uploads the ISO and build diagnostics.

## Add the files to GitHub

1. Go to [GitHub New Repository](https://github.com/new) and create `latitude-os-2`.
2. On your PC, extract the project folder.
3. In the GitHub repository, choose **Add file → Upload files**.
4. Upload every file inside the `latitude-os-2` folder. Keep the `.github` folder; it is hidden in some file managers, so enable hidden files if needed.
5. Commit the files to the `main` branch.

## Run the ISO build

1. Open the repository and select **Actions**.
2. Choose **Build LATITUDE OS 2 ISO**.
3. Click **Run workflow**, select `main`, then click **Run workflow** again.
4. Open the running job to watch the validation, package install, live-build and verification steps.
5. When it finishes, open the workflow run and find **Artifacts**.
6. Download `latitude-os-2-amd64-iso`. That artifact contains the ISO and its SHA-256 checksum.
7. Download `latitude-os-2-build-diagnostics` for `build.log`, `build-manifest.txt` and diagnostic metadata.

A push to `main` that changes tracked system files also starts the workflow automatically.

## Build duration and failures

The workflow allows up to six hours because it must download a larger desktop application collection and create a compressed root filesystem. Some clean builds can approach an hour; the exact duration depends on GitHub runner availability, mirror throughput and package changes. It does not add a sleep to artificially consume build time.

If the build fails, download `latitude-os-2-build-diagnostics` (when available) and inspect `build.log`. Common causes include package mirror errors, disk exhaustion, transient mirror sync, malformed live-build configuration, or an unavailable package name. Fix the source project and rerun the workflow.

## Important limits

- This is an `amd64` build, not an ARM ISO.
- The workflow does not guarantee that the ISO works on every Latitude 3340 configuration.
- A successful workflow does not mean Calamares has been hardware-tested.
- Workflow artifacts expire after 14 days unless you publish a release or retain the ISO elsewhere.
- GitHub runner resources and artifact limits may change.

## Local build

For the same build on a Debian 13 amd64 machine, run `sudo ./prepare-build.sh`, `./scripts/validate.sh`, and `sudo ./build.sh`.
