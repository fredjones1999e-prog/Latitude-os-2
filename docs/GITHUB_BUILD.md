# Build LATITUDE OS 2 on GitHub

This repository includes a GitHub Actions workflow that builds the bootable Debian Live ISO on a GitHub-hosted runner.

## Upload the source to GitHub

1. Sign in to GitHub and create a new **public or private** repository named `latitude-os-2`.
2. Extract the project ZIP on your computer.
3. Open the repository page and choose **Add file → Upload files**.
4. Upload the *contents* of the extracted `latitude-os-2` folder, including the hidden `.github` folder. Do not upload only the ZIP file.
5. Commit the files to the `main` branch.

The workflow is stored at `.github/workflows/build-iso.yml`. A push to `main` that changes OS source files starts a build automatically. You can also start one manually:

1. Open the repository on GitHub.
2. Select **Actions**.
3. Choose **Build LATITUDE OS 2 ISO**.
4. Select **Run workflow** and then **Run workflow** again.
5. Open the completed workflow run.
6. In **Artifacts**, download `latitude-os-2-amd64-iso`.
7. Extract the downloaded artifact ZIP. It contains the `.iso` and its `.sha256` checksum.

## Important

- The GitHub workflow builds for `amd64` using Debian Trixie in a privileged Docker container. The runner needs to be able to run Docker containers with mount/chroot operations.
- GitHub Actions builds can take a while and are subject to GitHub's runner and artifact limits.
- A successful ISO build does not prove that the image boots on every Dell Latitude 3340 configuration. Test it in a virtual machine first, then boot it from USB in live mode before installing.
- The ISO is not automatically released or published as a GitHub Release. It is uploaded as a workflow artifact for 14 days.
- Keep the repository's `README.md`, `LICENSES.md`, `apps`, `auto`, `config`, `docs`, `scripts`, and `wallpapers` directories intact.
