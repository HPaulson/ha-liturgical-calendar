# Card options

## Liturgical Calendar clock

`custom:liturgical-calendar-card` requires `entity`, the Today sensor for a
configured calendar. All other options are optional.

| Option | Default | Meaning |
| --- | --- | --- |
| `entity` | Required | Today sensor for the calendar |
| `weather_entity` | None | Optional Home Assistant weather entity |
| `hour_12` | HA preference | Set `true` for 12-hour or `false` for 24-hour time |
| `artwork_layout` | `inset` | `faded` uses the side panel, `inset` centers the image |
| `height` | Automatic | CSS height such as `55vh` |
| `show_artwork` | `true` | Show available artwork |
| `show_credit` | `false` | Keep artwork attribution visible |
| `show_picker` | `true` | Allow inspection of alternate celebrations when available |
| `show_tomorrow` | `false` | Show tomorrow's summary when its year is cached |
| `preview_date` | None | Fixed civil date in quoted `YYYY-MM-DD` format |

Use `faded` for the side panel or `inset` for a centered image. Artwork is
cropped around recorded focal points when possible and otherwise displayed
in full. Dates are subject to upstream API availability.

![Clock with side panel artwork](screenshots/clock-easter.png)

## Liturgical Day card

| Option | Default | Meaning |
| --- | --- | --- |
| `entity` | Required | Today sensor |
| `layout` | `compact` | `compact`, `season` or `artwork` |

Use `custom:liturgical-day-card` as the card type.

**Compact**

![Compact card](screenshots/card-compact.png)

**Season**

![Season card](screenshots/card-season.png)

**Artwork**

![Artwork card](screenshots/card-artwork.png)

## Interactive preview

`custom:liturgical-calendar-preview-card` accepts the clock options. Its date
input controls the preview for the current browser session. A configured
`preview_date` supplies the initial selection. The **Today** button clears it.

See the [beginner's guide](user-guide.md) for setup and examples.


## Daily readings

`custom:liturgical-readings-card` requires the Today sensor as `entity`.
The optional `usccb_link` boolean overrides the default link visibility.
It defaults to true for the US national calendar only. The link opens
the USCCB readings page for the sensor's date, or the USCCB home page
when the date is unavailable. A separate source link appears when supplemental
references provide one.

## Dynamic layout card

`custom:liturgical-dynamic-card` requires a Today sensor as `entity`.
Set `layout` to `hero` (default) or `compact`. If the optional
[Dynamic Entity Card](https://github.com/HPaulson/ha-dynamic-entity-card) resource
is loaded, the card uses it. Otherwise it uses the built-in artwork or
compact layout. The other Liturgical Calendar cards have no dependency on it.
