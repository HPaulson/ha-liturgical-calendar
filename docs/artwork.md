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
illustrations for other days. Within equally relevant matches it prefers
recognizable works marked `curated` in the scene catalog. Named celebrations
may use a portrait or a significant episode from the saint's life. Biblical
scenes are labelled as illustrations when they do not depict the named saint.
The allocator avoids repeating a work within a civil year and may omit artwork
when no suitable unused work remains. The clock and artwork card expose
attribution links.

## Contributing artwork

Prefer a recognizable, relevant classical work. For saints, look for a
significant scene or a traditional portrait. Wikimedia Commons is a useful
starting point, especially the lead image of the relevant article. Museum
Open Access collections are also suitable. Verify the depicted subject and
the individual image's reuse terms on its source page.

Add the title, artist, source page, rights statement, pinned image URL and
checksum to the appropriate catalog. Record any source crop in `crop` as
pixel coordinates in the original image. Use `artwork_focus.json` to protect
the main subject in narrow display crops. Check both the full image and the
display crop, and avoid substituting unrelated images merely to fill a gap.
Run the release checks described in [CONTRIBUTING](../CONTRIBUTING.md).
