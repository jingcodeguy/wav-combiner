# Contributing and releasing

## Commit messages

Use a short Conventional Commit title. Describe the change in terms a user can
understand when it affects them.

- `feat: add standalone downloads for macOS and Windows`
- `fix: handle WAV files with odd-sized data`
- `docs: clarify the 4 GiB WAV limit`
- `ci: build packages on GitHub Actions`

Use `!` in the title for a breaking change, for example `feat!: change the
command-line arguments`. Keep any `Co-authored-by:` trailers below the title or
body, separated by a blank line.

## Cut a release

1. Push the commits you want to release. Preview the notes with
   `python3 scripts/release_notes.py HEAD`.
2. Pick an unused version, create the tag on the release commit, and push it.
   Replace `vX.Y.Z` with the chosen version:

   ```sh
   git tag vX.Y.Z
   git push origin vX.Y.Z
   ```

3. In GitHub Actions, wait for the macOS and Windows build jobs. The release
   job attaches those exact packages to a Draft Release and fills in notes
   from the commits since the previous version tag.
4. Open the draft, check both downloads, and edit the notes for users before
   clicking **Publish**. The generator groups commit titles; review any
   changes that were reverted before release.

To reuse this workflow in another repository, copy
`.github/workflows/release.yml` and `scripts/release_notes.py`. Replace the
build steps, artifact names, and version checks for that project.
