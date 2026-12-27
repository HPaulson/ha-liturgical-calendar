# Changelog

## 1.0.4

- Show a labeled readings example when the selected calendar has no references.
- Keep example readings consistent with their source.

## 1.0.3

- Show previews in the card picker and improve card configuration.
- Preserve artwork framing in the dynamic card.
- Fill missing US reading references from matching USCCB or Catholic Readings API entries.


## 1.0.2

- Refresh traditional artwork for major feasts and saints, with Commons attribution.
- Remove monochrome scene reproductions and prioritize reviewed biblical works.
- Improve artwork crop guidance and provenance checks.

## 1.0.0

- Restore standard MIT license detection for HACS.
- Declare config-entry-only setup for Home Assistant validation.
- Refresh the README showcase and credit the Liturgical Calendar API.

First stable release. Includes calendar sensors, actions, compact and clock cards,
optional Dynamic Entity Card presentation, bundled artwork and HACS packaging.


## 0.6.1

- Add an optional Dynamic Entity Card layout with a built-in fallback.
- Show separate Home Assistant previews of the small cards and expand usage examples.

## 0.6.0

- Add daily reading-reference sensors and a compact readings card.
- Add the bounded, read-only get_upcoming action for celebration reminders.
- Document source limitations and local holy-day considerations.

## 0.5.2

- Refresh the clock on minute boundaries and resync when the page resumes.

## 0.5.1

- Use season colors on the season widget and link artwork attribution.
- Prepare repository metadata for the HPaulson release location.

## 0.5.0

- Add compact, season, and artwork cards plus an interactive preview card.
- Expose season, color, rank, and Gospel reading as separate sensors.
- Document the public data contract and community card contributions.

## 0.4.0

- Add a date preview in the card editor and the read-only
  `liturgical_calendar.get_day` action.
- Share calendar, celebration, and artwork selection between previews and the Today sensor.
- Add a visual card editor with entity, clock, artwork, and preview settings.
- Cache up to three calendar years and retain the current year during preview requests.
- Add offline tests, frontend tests, and a Home Assistant runtime smoke test.
