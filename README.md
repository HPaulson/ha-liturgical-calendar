# Liturgical Calendar for Home Assistant

A Roman Catholic liturgical calendar for Home Assistant. Use the calendar's
sensors in automations and templates, add a small dashboard card, or put a
clock on a wall display.

Calendar data comes from the [Liturgical Calendar API](https://github.com/Liturgical-Calendar/LiturgicalCalendarAPI).

![Liturgical clock on Ash Wednesday](docs/screenshots/clock-lent.png)

## What you can do

- Read the day's celebration, season, color, rank and available Mass reading
  references from native Home Assistant sensors.
- Use the read-only calendar and date lookup actions for reminders and
  automations.
- Add compact, season, artwork or readings cards to an existing dashboard.
- Use the full clock with optional weather on a tablet or unlocked Echo Show.
- Choose the General Roman Calendar or a supported national or diocesan calendar.

## Get started

### 1. Install the integration

You need Home Assistant. No separate app or server is required. Recent versions use the built-in Marketplace.
Older installations can use HACS.

1. On Home Assistant 2026.11 or newer, open **Settings → Marketplace**.
2. Select **Add from link** and enter
   `https://github.com/HPaulson/ha-liturgical-calendar`. Choose **Integration** if asked.
3. Open **Liturgical Calendar** and select **Install**.
4. Restart Home Assistant when prompted. Reload your browser afterward.

On older versions, open HACS and add the repository URL above under
**Custom repositories** with category **Integration**. See the [Marketplace guide](https://www.home-assistant.io/integrations/marketplace/)
for details.

For a manual installation, copy the `custom_components/liturgical_calendar`
folder into your Home Assistant `config/custom_components` folder. Restart
Home Assistant. See the [beginner's guide](docs/user-guide.md) for details.

### 2. Add a calendar

1. Open **Settings → Devices & services → Add integration**.
2. Search for **Liturgical Calendar**.
3. Choose **General** for the General Roman Calendar, or select **National**
   or **Diocesan** and enter the calendar's API ID. For the US national
   calendar, enter `US`.
4. Wait for setup to finish. No API key is required.

### 3. Use the entities or add a card

Open **Settings → Devices & services → Entities** and search for your calendar.
Each configured calendar creates a Today sensor, season, liturgical color,
celebration rank and reading-reference sensors, plus a read-only calendar.
Some readings or ranks can be unknown when the source does not provide them.

The Today sensor also has attributes such as `event_key`, `season`,
`colors`, `readings`, `other_events` and `artwork`. Use these in templates
and automation conditions. See the [data contract](docs/community-cards.md)
for details.

| Entity | Example use |
| --- | --- |
| Today | Display the celebration or read its event key in an automation |
| Season | Show an Advent or Lent message |
| Liturgical color | Choose a light color for the day |
| Celebration rank | Display the rank or filter celebrations |
| Reading sensors | Show available first reading, Psalm, second reading and Gospel references |
| Calendar | Browse all-day celebrations in Home Assistant |

For example, a template can show today's season and celebration:

```jinja
{{ state_attr('sensor.liturgical_calendar_us_today', 'season_label') }}
{{ states('sensor.liturgical_calendar_us_today') }}
```

See [household use cases](docs/use-cases.md) for lighting, reminders and hymn
automations. The date lookup actions also work in scripts without a custom card.

A native Entities card is a simple place to start. Replace these example IDs
with the IDs in your instance.

```yaml
type: entities
title: Liturgical day
entities:
  - sensor.liturgical_calendar_us_today
  - sensor.liturgical_calendar_us_season
  - sensor.liturgical_calendar_us_liturgical_color
  - sensor.liturgical_calendar_us_gospel_reading
```

Add the **Calendar** entity to a native Calendar card to browse upcoming days.
For automation examples, see [household use cases](docs/use-cases.md).

## Dashboard cards

Choose **Edit dashboard → Add card** and search for the card name. All cards
use the same Today sensor. No custom card is required to use the entities.

### Compact cards

Use **Liturgical Day** for a compact title, season or artwork card.

```yaml
type: custom:liturgical-day-card
entity: sensor.liturgical_calendar_us_today
layout: compact
```

Use `layout: season` or `layout: artwork` for the other layouts. The
**Liturgical Readings** card is another small option.

The three layouts in an isolated Home Assistant dashboard

**Compact**

![Compact card](docs/screenshots/card-compact.png)

**Season**

![Season card](docs/screenshots/card-season.png)

**Artwork**

![Artwork card](docs/screenshots/card-artwork.png)

### Clock and date preview

For a clock, add **Liturgical Calendar** and optionally choose a weather entity.
A Panel view gives it the full view. For a one-off date lookup, add
**Liturgical Calendar Preview** on a separate view.

```yaml
type: custom:liturgical-calendar-card
entity: sensor.liturgical_calendar_us_today
weather_entity: weather.home
hour_12: false
artwork_layout: faded
```

The weather entity is optional. `hour_12: false` uses 24-hour time.

![Liturgical clock in Home Assistant](docs/screenshots/card-clock.png)
See [card options](docs/card-options.md) for other settings.

### Optional Dynamic Entity Card layout

Add **Liturgical Dynamic Card** from the card picker or use this YAML.

```yaml
type: custom:liturgical-dynamic-card
entity: sensor.liturgical_calendar_us_today
layout: hero
```

The card uses [Dynamic Entity Card](https://github.com/HPaulson/ha-dynamic-entity-card)
when its frontend resource is installed. Otherwise it displays the built-in
artwork card. Set `layout: compact` for a smaller card. No separate resource
is required for the integration or its other cards. See the
[custom YAML example](examples/dynamic-entity-card.yaml) to style Dynamic
Entity Card directly.

![Liturgical Dynamic Card in Home Assistant](docs/screenshots/card-dynamic.png)

### EchoLocal and wall displays

The clock also works in a Panel view on a wall display. Here it is running on
an Echo Show 5 with [EchoLocal](https://github.com/ygelfand/echolocal-ha).

![Photo of the Liturgical Calendar clock running on an Echo Show 5 with EchoLocal](docs/screenshots/echolocal-echo-show.jpg)

## Daily Mass readings

Add **Liturgical Readings** to a dashboard for the first reading, Psalm,
second reading when present, Gospel acclamation and Gospel references.

```yaml
type: custom:liturgical-readings-card
entity: sensor.liturgical_calendar_us_today
```

The card links to the USCCB daily readings page for the US national calendar. When LitCal omits references, the US calendar checks the [USCCB daily page](https://bible.usccb.org/) for the matching date and celebration, then the [Catholic Readings API](https://github.com/cpbjr/catholic-readings-api) if needed.
![Daily Mass readings in Home Assistant](docs/screenshots/card-readings.png)

Set `usccb_link: false` to hide that link. The link opens the USCCB site,
which may show different Mass options. The integration displays references and does not distribute scripture text. Some dates and
Mass forms have missing references. When the API supplies a daytime form,
that form is used. Individual reading sensors are also available.

## Upcoming celebrations

Use the read-only `liturgical_calendar.get_upcoming` action to retrieve a
date range for reminders or dashboards. For example, in an automation:

```yaml
action: liturgical_calendar.get_upcoming
data:
  entity_id: sensor.liturgical_calendar_us_today
  start_date: "{{ now().date().isoformat() }}"
  days: 7
  min_grade: 4
response_variable: upcoming
```

The response contains `upcoming.celebrations`, ordered by date. The range
includes the start date and supports 1–90 days. Grades filter the primary
celebration, so optional memorials displaced by a higher-ranked day are
not included. A feast or solemnity is not automatically a holy day of
obligation. Verify local obligations separately.

See the [use cases guide](docs/use-cases.md) for automation ideas.

## Preview a date

![Interactive date preview](docs/screenshots/date-preview.png)

Add **Liturgical Calendar Preview** to a dashboard. Select a date to see its
celebration and artwork, then select **Today** to return to the live date.
The clock and weather stay live during a preview.

```yaml
type: custom:liturgical-calendar-preview-card
entity: sensor.liturgical_calendar_us_today
weather_entity: weather.home
hour_12: false
artwork_layout: faded
```

You can also set a fixed `preview_date: "2028-04-16"` on the clock card.
Remove it to follow today again. The card editor has a date picker too.

![Visual card editor](docs/screenshots/card-editor.png)

## Ideas for your home

| Use | Data to start with |
| --- | --- |
| Seasonal lighting | Liturgical color sensor and the lighting automation |
| Feast reminders | Today sensor's `event_key` or `get_upcoming` |
| Prayer prompts | Season sensor and a conditional Markdown card |
| Morning hymn | Today sensor's `season` and `event_key` |
| Weekly planning | Calendar entity or `get_upcoming` |

For example, show a Lent reminder with a native card.

```yaml
type: conditional
conditions:
  - condition: state
    entity: sensor.liturgical_calendar_us_season
    state: Lent
card:
  type: markdown
  content: Take a moment for prayer today.
```


- **Wall display or EchoLocal** — Put the clock in a Panel view for a kitchen
  tablet or Echo Show screensaver.
- **Liturgical lighting** — Set an already-on RGB light to the day's color
  at sunset.
- **Holy-day reminders** — Look up tomorrow's celebration and notify the
  household for selected local observances.
- **Morning hymns** — Play a permitted local recording based on the feast or
  season, or use [Virtual Carillon](https://github.com/HPaulson/virtual-carillon)
  for calendar-aware hymn selection.
- **Seasonal dashboard** — Show a prayer reminder during Lent or Advent and
  add the read-only calendar to a weekly view.

The [household use cases guide](docs/use-cases.md) walks through each setup
and includes ready-to-adapt Home Assistant YAML examples.

## Learn more

- [Beginner's guide](docs/user-guide.md) covers installation, cards, sensors,
  previews and troubleshooting.
- [Card options](docs/card-options.md) lists the available YAML settings.
- [Community cards](docs/community-cards.md) explains the data contract and
  how to contribute a card.
- [Swipe navigation](docs/swipe-navigation.md) is optional.
- [Contributing](CONTRIBUTING.md) explains tests and release checks.

## Calendar data and artwork

Calendar data comes from the independent
[Liturgical Calendar API](https://litcal.johnromanodorazio.com/). Home Assistant
fetches a civil year and refreshes it every 12 hours. It keeps up to three
years of successful responses. Cached data remains available during an outage.

Artwork is bundled locally with source, rights and focal-point metadata. Tap
the clock artwork to see its attribution. A thematic illustration can depict
a related biblical scene rather than the named saint. The integration reserves
event-specific works first and then selects distinct thematic illustrations
where available. It omits artwork if no suitable unused work is available.

Code is MIT licensed. Artwork rights and source links are recorded in the
catalogs, separately from the code license. See the [artwork guide](docs/artwork.md)
for the catalog format and attribution information.

## Development

```sh
python3 -m unittest discover -s tests -v
node --test tests/*.test.cjs
node --check custom_components/liturgical_calendar/www/liturgical-calendar-card.js
```

CI also runs HACS validation, hassfest and an isolated Home Assistant runtime
smoke test. See [CONTRIBUTING.md](CONTRIBUTING.md) for release checks.

The documentation screenshots can be regenerated locally with Playwright.
Install it in a virtual environment, run `python -m playwright install chromium`,
then run `python tools/render_screenshots.py`. Use `--chrome` to use an installed
Google Chrome instead.
