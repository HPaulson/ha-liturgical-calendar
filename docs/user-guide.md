# Beginner's guide

## Before you begin

Home Assistant runs the integration and stores the calendar cache. It needs
internet access to fetch a calendar from the Liturgical Calendar API. Recent
Home Assistant versions include the Marketplace. Older versions can use HACS.
A weather integration is optional.

## Install and configure

1. On Home Assistant 2026.11 or newer, open **Settings → Marketplace**.
2. Select **Add from link**, paste
   `https://github.com/HPaulson/ha-liturgical-calendar` and choose
   **Integration** if asked. Home Assistant may ask you to connect GitHub.
3. Install **Liturgical Calendar** and restart Home Assistant when prompted.
4. Go to **Settings → Devices & services → Add integration**. Search for
   **Liturgical Calendar**.
5. Choose the calendar type. For a US national calendar, choose **National**
   and enter `US`. For another national or diocesan calendar, use its API ID.
6. Finish setup and open the integration to see its entities.

On older Home Assistant versions, follow the
[HACS installation guide](https://hacs.xyz/docs/use/download/download/) if
needed. In HACS, add the repository URL above under **Custom repositories** as an
**Integration**, then download it and restart.

For a manual installation, copy the entire
`custom_components/liturgical_calendar` directory from the release into your
Home Assistant configuration directory under `custom_components`. The final
path should be `config/custom_components/liturgical_calendar/manifest.json`.
Restart Home Assistant, then follow steps 4–6.

## Update an existing installation

Make a Home Assistant backup before changing the installed integration. In
Marketplace or HACS, open Liturgical Calendar and install the offered update.
Restart Home Assistant when prompted and reload the browser. Keep the existing
calendar entry in **Devices & services** so its entities and dashboard
references remain in place.

If you installed the files manually, replace the
`custom_components/liturgical_calendar` directory with the one from the
release, then restart Home Assistant. Do not delete the calendar entry to
update the files. After restarting, check the integration and the Today sensor
before changing any dashboards.

## Add a clock

1. Open the dashboard you want to edit.
2. Select **Edit dashboard**, then **Add card**.
3. Search for **Liturgical Calendar** and select it.
4. Choose your calendar's **Today** sensor. Its name includes the calendar
   name, such as *Liturgical Calendar US Today*.
5. Optionally choose a weather entity. Select 24-hour or 12-hour time and
   choose an artwork layout.
6. Save. To make a full-screen display, use a Panel view with just this card.

If you cannot find the custom card, reload the browser after restarting Home
Assistant. You can also choose **Manual** and paste the clock example in the
[README](../README.md).

## Add a smaller card

Choose **Liturgical Day** in the card picker. Select your Today sensor and
choose a layout.

- **Compact** shows the title, rank and season.
- **Season** shows the liturgical season in its season color.
- **Artwork** shows the painting and a link to its source when available.

**Compact**

![Compact card](screenshots/live-compact-card.jpg)

**Season**

![Season card](screenshots/live-season-card.jpg)

**Artwork**

![Artwork card](screenshots/live-artwork-card.jpg)

The card uses the same Today sensor as the clock. Add multiple cards if you
want different layouts on different dashboards.

## Preview a date

Add **Liturgical Calendar Preview** from the card picker. Pick a date using
the date field above the clock. Select **Today** to clear the selection.
![Date preview](screenshots/date-preview.png)

The live Today sensor and calendar do not change. The clock and weather remain
live while you preview a different date.

For a one-off test in the card editor, edit a clock card and open **Date
preview**. A date saved in the editor remains fixed until you remove it or
select **Return to today**. The preview label appears on the clock.

## Use the native entities

Open **Settings → Devices & services → Entities** and search for your calendar
name. The integration creates these entities for each configured calendar.

| Entity | What it provides |
| --- | --- |
| Today | The primary celebration title and detailed attributes |
| Season | The current liturgical season |
| Liturgical color | The celebration's color or colors |
| Celebration rank | The API's normalized rank label |
| First reading | First reading reference |
| Responsorial Psalm | Psalm reference |
| Second reading | Second reading reference when available |
| Gospel acclamation | Acclamation reference |
| Gospel reading | Gospel reference when available |
| Calendar | All-day entries for the primary celebrations |

Use a native **Tile** or **Entities** card to display these sensors. Select the
actual entity IDs shown in your instance. A missing Gospel reference or rank
can appear as unknown when the API does not supply a value.

For example, add a native Entities card with **Manual** and adjust the IDs.

```yaml
type: entities
title: Liturgical day
entities:
  - sensor.liturgical_calendar_us_today
  - sensor.liturgical_calendar_us_season
  - sensor.liturgical_calendar_us_liturgical_color
  - sensor.liturgical_calendar_us_celebration_rank
  - sensor.liturgical_calendar_us_gospel_reading
```

## Look up another date in an automation

In **Developer tools → Actions**, select **Liturgical Calendar: Get liturgical
day**. Choose the Today sensor and enter a date. The action returns a `day`
object. A script can save it using a response variable.

```yaml
action: liturgical_calendar.get_day
data:
  entity_id: sensor.liturgical_calendar_us_today
  date: "2028-04-16"
response_variable: liturgical_day
```

An uncached year requires an API request. The returned `day` contains the
title, season, rank, colors and artwork metadata when available.

## Troubleshooting

- **Card missing** — Restart Home Assistant after installation, then reload
  the browser. Check that the integration is configured and loaded.
- **Unknown or unavailable sensor** — Check the integration's status and
  Home Assistant logs. Some fields are absent in the upstream data.
- **Preview fails** — Check internet access from Home Assistant. Try a year
  already cached or select **Retry** on the clock.
- **Wrong calendar** — Check the configured calendar type and ID. Add the
  intended calendar in Devices & services if needed.
- **Artwork looks different** — A thematic illustration may be used when no
  event-specific work is available. Tap the clock artwork or follow the
  artwork card's source link to see its attribution.
- **Entity IDs differ** — Home Assistant can rename entities. Select the
  correct entity in the visual editor or copy its ID from the entity list.


## Reading references and upcoming celebrations

Add a **Liturgical Readings** card and choose your calendar's Today sensor.
The card displays only references supplied by LitCal. You can also use
**First reading**, **Responsorial Psalm**, **Second reading**,
**Gospel acclamation**, and **Gospel reading** sensors individually.
A missing reference is unavailable, and a second reading is not expected
on every day. The USCCB link is shown by default for the US calendar.

In **Developer tools → Actions**, select
`liturgical_calendar.get_upcoming`, choose a Today sensor and enter a
start date. Set the number of days and minimum grade. The action returns
primary celebrations, including their dates, titles, grades, colors and
seasons. Grades are LitCal values and do not determine local obligations.

References reflect the selected calendar. Different permitted Masses,
including vigils and ritual Masses, may have different readings. The
integration does not provide the complete lectionary or scripture text.


## Use Dynamic Entity Card

For a custom layout, install [Dynamic Entity Card](https://github.com/HPaulson/ha-dynamic-entity-card)
according to its instructions. Add a Manual card and paste
[the liturgical example](../examples/dynamic-entity-card.yaml). Replace the
Today sensor ID throughout the example with your own. Dynamic Entity Card
is a separate frontend resource and is only needed for this example.

The card picker also offers **Liturgical Dynamic Card**. It uses Dynamic
Entity Card when that resource is installed and falls back to the built-in
Liturgical Day card otherwise. Choose `layout: hero` or `layout: compact`
in YAML. No separate app is needed to run Liturgical Calendar.
