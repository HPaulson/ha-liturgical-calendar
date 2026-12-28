# Releasing

1. Update the integration version in
   `custom_components/liturgical_calendar/manifest.json`, the resource URLs in
   `const.py`, and `CHANGELOG.md`.
2. Run `python3 tools/check_release.py`, the Python and JavaScript tests in
   the README, and `python3 tools/ha_smoke.py` in a Home Assistant environment.
3. Merge the reviewed pull request after the required checks pass.
4. Tag the tested main commit. The first stable tag is `v1`; subsequent
   releases use `vMAJOR.MINOR.PATCH` matching the manifest.
5. Push the tag. The release workflow verifies the version and runs the
   checks before attaching `liturgical_calendar.zip` to the GitHub release.

HACS installs the integration from the tagged repository. For a manual install,
extract `liturgical_calendar.zip` into
`custom_components/liturgical_calendar/` in the Home Assistant configuration
directory and restart Home Assistant.
