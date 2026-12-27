# Releasing

The repository root contains `hacs.json` and one integration under
`custom_components/liturgical_calendar`. HACS installs the integration from
the repository or a tagged GitHub release.

1. Update the version in the integration manifest and resource URLs in
   `const.py`. Add the version to the changelog.
2. Run `python3 tools/check_release.py`, the Python tests and the JavaScript
   tests shown in the README. Run `tools/ha_smoke.py` in a Home Assistant
   Python environment.
3. Build a clean source archive with
   `python3 tools/build_release.py --output /tmp/ha-liturgical-calendar.zip`.
4. Push the public repository files to the default branch. Verify the
   **Validate** workflow, including HACS and hassfest.
5. Tag the tested commit with `v1.0.0` for the first stable release and
   create the GitHub release with the corresponding changelog notes.
6. Install the tagged release as a HACS custom integration and verify
   setup on a separate Home Assistant instance.

The source archive includes the repository layout for manual installation.
HACS can install directly from the GitHub release source archive. Listing
in the HACS default catalog requires a separate submission.
