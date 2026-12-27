# Liturgical Calendar for Home Assistant

A Roman Catholic liturgical calendar for Home Assistant. Use the day's
celebration, season and color in automations, browse the calendar, or show
the day on a dashboard or wall display.

## Start with the data

Each configured calendar creates native Home Assistant sensors and a
read-only calendar. No custom card is required.

- **Today** provides the celebration title and attributes such as `event_key`,
  `season`, `colors`, `readings` and `artwork`.
- **Season**, **Liturgical color** and **Celebration rank** are separate sensors
  for conditions, templates and lighting.
- **Reading sensors** expose available Mass reading references. A reference
  can be unknown when the source does not provide it.
- **Calendar** shows upcoming primary celebrations. The
  `liturgical_calendar.get_day` and `liturgical_calendar.get_upcoming` actions
  support date lookups in scripts and automations.

For example, a Markdown card or notification can use this template. Replace
the entity ID with your own Today sensor.

```jinja
{{ state_attr('sensor.liturgical_calendar_us_today', 'season_label') }} ·
{{ states('sensor.liturgical_calendar_us_today') }}
```

Use the [household examples](docs/use-cases.md) for seasonal lighting,
selected feast reminders, a weekly bulletin and hymn playback. The hymn
example can work with [Virtual Carillon](https://github.com/HPaulson/virtual-carillon)
or your own permitted recordings. Check local obligations separately from
liturgical rank.

## Install

1. On Home Assistant 2026.11 or newer, open **Settings → Marketplace → Add from link** and enter
   `https://github.com/HPaulson/ha-liturgical-calendar`. Choose **Integration**
   if prompted.
2. Open **Liturgical Calendar**, select **Install**, and restart Home Assistant
   when prompted.
3. Open **Settings → Devices & services → Add integration**, search for
   **Liturgical Calendar**, and choose the General Roman Calendar or a supported
   national or diocesan calendar. For the US national calendar, choose
   **National** and enter `US`.

No separate app, server or API key is required. Home Assistant needs internet
access to fetch calendar data from the [Liturgical Calendar API](https://litcal.johnromanodorazio.com/).
For older Home Assistant versions, HACS and manual installation, see the
[beginner's guide](docs/user-guide.md#install-and-configure).

## Dashboard options

Add a card from **Edit dashboard → Add card**, then select your calendar's
Today sensor. You can also use native Home Assistant cards with the sensors.

### Small cards

**Liturgical Day** has compact, season and artwork layouts. **Liturgical
Readings** shows available reading references and can link to the USCCB daily
readings page for the US calendar.

**Compact**

![Liturgical Day compact card in Home Assistant](docs/screenshots/live-compact-card.jpg)

**Season**

![Liturgical Day season card in Home Assistant](docs/screenshots/live-season-card.jpg)

**Artwork**

![Liturgical Day artwork card in Home Assistant](docs/screenshots/live-artwork-card.jpg)

### Clock and date preview

The **Liturgical Calendar** card combines time, date, optional weather,
season, celebration and artwork. Use a Panel view for a wall display.
**Liturgical Calendar Preview** lets you inspect another date without
changing the live Today sensor.

![Clock card rendered for Saint Stephen with sample weather](docs/screenshots/clock-stephen.png)

![Date preview rendered for Easter](docs/screenshots/date-preview.png)

### Wall displays and EchoLocal

The clock can run in a Panel view on a tablet or an Echo Show using
[EchoLocal](https://github.com/ygelfand/echolocal-ha). EchoLocal is optional
and is configured separately.

![Liturgical Calendar running on an Echo Show 5 with EchoLocal](docs/screenshots/echolocal-echo-show.jpg)

### Optional Dynamic Entity Card

**Liturgical Dynamic Card** uses
[Dynamic Entity Card](https://github.com/HPaulson/ha-dynamic-entity-card) when
its frontend resource is installed. Otherwise it falls back to a built-in
Liturgical Day layout. The other cards and sensors work without it. See the
[custom YAML example](examples/dynamic-entity-card.yaml) for direct styling.

## Data, artwork and limits

Home Assistant refreshes the calendar every 12 hours and keeps up to three
years of successful responses. Cached data remains available during an API
outage. Reading references depend on the source and selected calendar.
The integration does not bundle scripture text or local Mass schedules.

Artwork is bundled with source, rights and crop metadata. Tap the clock
artwork or follow the artwork card's attribution link for details. A thematic
illustration may depict a related scene rather than the named saint. The
allocator avoids repeating works within a year and can omit artwork when no
suitable unused work is available. See the [artwork guide](docs/artwork.md).

## Guides

- [Beginner's guide](docs/user-guide.md) — installation, entities, cards and troubleshooting
- [Card options](docs/card-options.md) — layouts, defaults and YAML settings
- [Household use cases](docs/use-cases.md) — lighting, reminders, hymns and planning
- [Community cards](docs/community-cards.md) — data contract and contributing a card
- [Swipe navigation](docs/swipe-navigation.md) — optional dashboard navigation helper
- [Contributing](CONTRIBUTING.md) — tests, artwork contributions and release checks

## License

Project code is [MIT licensed](LICENSE). Artwork has separate rights and
attribution records in the bundled catalogs.
