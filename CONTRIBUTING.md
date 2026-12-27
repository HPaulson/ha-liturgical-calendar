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

The [release guide](docs/releasing.md) covers version changes and the
automated GitHub release workflow.

## Documentation screenshots

Install Playwright in a virtual environment and run
`python -m playwright install chromium`, followed by
`python tools/render_screenshots.py`. Use `--chrome` to use an installed
Google Chrome. The screenshots use offline calendar fixtures and sample
weather. Review the images before committing changes to the card UI.
