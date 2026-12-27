# Artwork and attribution

The integration bundles images so the clock and cards can display artwork
without contacting an image host. Calendar updates still require access to the
Liturgical Calendar API.

The source catalogs are part of the integration.

- [artwork.json](../custom_components/liturgical_calendar/artwork.json) maps
  exact calendar event keys to works.
- [scenes.json](../custom_components/liturgical_calendar/scenes.json) records
  thematic illustrations and their subjects.
- [artwork_focus.json](../custom_components/liturgical_calendar/artwork_focus.json)
  records crop positions for the display.

Each catalog entry includes the title, artist, source page, license, image
filename and SHA-256 of the bundled image. Follow the source page for the
museum or Wikimedia Commons record and its rights statement. The MIT license
covers the project code. Artwork rights are listed in the catalogs.

The allocator reserves exact event matches first, then selects thematic
illustrations for other days. It avoids repeating a work within a civil year
and may omit artwork when no suitable unused work remains. A thematic scene
does not necessarily depict the saint named that day. The clock and artwork
card expose attribution links.

To contribute artwork, verify the source's reuse terms, add the catalog
metadata and run the release checks described in [CONTRIBUTING](../CONTRIBUTING.md).
