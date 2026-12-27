# Contributing

Run the tests described in README.md before submitting a change. Calendar
selection and dates should come from the Liturgical Calendar API. Keep artwork
selection independent of calendar computation.

For artwork, verify the subject against the museum record and confirm its
Open Access status. Record the source, artist, date, image URL and SHA-256
before preparing the local image. Use the exact API event key for a specific
celebration and a season key for a clearly identified fallback.

## Release checks

Run `python3 tools/check_release.py` to verify the version, artwork hashes,
brand icon and documentation links. Run the Python and JavaScript tests in
the README and the isolated HA smoke test when the Home Assistant Python
package is available.

To build a clean source archive, run
`python3 tools/build_release.py --output /path/to/release.zip`.
The archive excludes workspace instructions, private backups and caches.

See the [release guide](docs/releasing.md) for tagging and publication.

## Release checklist

1. Use this directory as the GitHub repository root. Do not commit private backups or workspace files.
2. Update the manifest documentation and codeowners to the actual repository
   and maintainers. Add an issue tracker URL if desired.
3. Run the tests and HACS validation. Test installation and setup on a
   separate Home Assistant instance.
4. Update the version in manifest.json, then tag and publish a GitHub release.
5. Add the repository as a HACS custom repository and install the release.

Submitting to the HACS default repository list is a separate review process.

## Documentation screenshots

Install Playwright in a virtual environment and run
`python -m playwright install chromium`, followed by
`python tools/render_screenshots.py`. Use `--chrome` to use an installed
Google Chrome. The screenshots use offline calendar fixtures and sample
weather. Review the images before committing changes to the card UI.
