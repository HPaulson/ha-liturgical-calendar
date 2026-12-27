# Household use cases

The calendar entities can inform a display, a routine or an automation.
These examples use a US calendar entity name. Find your own IDs under
**Settings → Devices & services → Entities** and replace the examples before
saving. Test actions with a quiet speaker and a light you are happy to change.

## 1. A wall-mounted liturgical clock

Put a clock on a kitchen tablet, a spare touchscreen or another wall display.

1. Create a dashboard view with the **Panel** layout.
2. Add a **Liturgical Calendar** card and choose the Today sensor.
3. Choose a weather entity, 24-hour time if preferred, and the side-panel
   artwork layout.
4. Open that view on the display. Use **Liturgical Calendar Preview** on a
   separate view to test dates before relying on the display.

The clock follows the Home Assistant time zone. The painting and celebration
change with the calendar. Weather is optional. See the [clock screenshot](screenshots/clock-stephen.png)
and [date preview](screenshots/date-preview.png).

### EchoLocal display

If you use [EchoLocal](https://github.com/ygelfand/echolocal-ha), try the same
Panel view as your Echo Show's screensaver dashboard. Keep the Today clock in
its own view so the display remains readable. Put lights and other controls
in your usual Home Assistant views. If your EchoLocal setup shows a playback
strip, leave room for it and check the card on the physical screen.

This integration does not configure EchoLocal or change the device. The
available screen and navigation options depend on your EchoLocal version.

## 2. Gentle seasonal or feast lighting

At sunset, color an already-on RGB light using the celebration's liturgical
color. The example uses warm tones for white and a deeper violet for purple.

1. Find an RGB-capable light and the **Liturgical color** sensor.
2. In **Settings → Automations & scenes**, create an automation and open its
   YAML editor.
3. Paste [the lighting example](../examples/automations/liturgical-lighting.yaml).
   Replace `light.living_room` and the sensor ID.
4. Save and use **Run actions** to test. The sunset trigger runs on its own
   afterward. Disable the automation whenever you want manual control.

The light must already be on. This example does not turn on an off light,
but it does change the color of an on light. The colors are decorative
approximations. For a season-long scheme, use the **Season** sensor instead
and choose your own palette.

## 3. A reminder before a selected holy day

At 18:00, look up tomorrow's celebration and create a Home Assistant
notification if its event key is on your list.

1. Create an automation using the YAML editor.
2. Paste [the reminder example](../examples/automations/holy-day-reminder.yaml)
   and replace the Today sensor ID.
3. Review the event keys for your country and diocese. The included list is
   an example of selected celebrations. Check your diocese's current holy days
   of obligation and adjust the list accordingly.
4. Save and run the actions to test tomorrow's lookup. The notification
   appears only when the event key matches.

A solemnity is not automatically a holy day of obligation. Obligations and
transfers vary by place and year, so confirm them locally. This example is a
reminder aid and does not determine whether attendance is obligatory.
Use `liturgical_calendar.get_day` in Developer tools to inspect a date's
`event_key`. The action can need internet access for an uncached year.

## 4. A morning hymn that follows the day

### With Virtual Carillon

[Virtual Carillon](https://github.com/HPaulson/virtual-carillon) can select
a hymn using its own configured LitCal calendar.

1. Set up Virtual Carillon and a working Home Assistant media player.
2. In Virtual Carillon's settings, choose the LitCal calendar for your
   location. Match it to the calendar used here where supported.
3. Create an automation from
   [the Carillon example](../examples/automations/carillon-hymn.yaml).
4. Replace the media player and set the desired time. Run the actions once
   at an appropriate volume to test.

The action prefers a hymn for the day's celebration and season. The optional
`canonical_hours: [lauds]` preference helps selection and does not schedule
the action. Virtual Carillon performs its own calendar lookup. Its automatic
media item and saved routines are also available through its interface.
See the [Automatic hymn guide](https://github.com/HPaulson/virtual-carillon/blob/main/docs/automatic-mode.md).

### With your own recordings

If you already have recordings you have permission to play, use the calendar's
`event_key` and `season` attributes to choose a local file.

1. Put your recordings in Home Assistant's local media folder under
   `hymns/`, or edit the example paths to match your library.
2. Create an automation from
   [the local hymn example](../examples/automations/daily-hymn.yaml).
3. Change the player, time and filenames. Add event-specific entries for
   important feasts. Other days use the season entry.
4. Test with a file you can play from Home Assistant's Media browser.

No recordings are included. The example skips playback if neither map has a
matching entry. Your player must support Home Assistant media-source URLs.

## 5. A seasonal panel on an everyday dashboard

Keep your usual home dashboard and show a small message only during Lent.

1. Add a **Conditional** card to your dashboard.
2. Set its condition to the Season sensor being `Lent`.
3. Put a Markdown card inside it with a prayer reminder or a parish link.
4. Use [the conditional card example](../examples/lenten-card.yaml)
   if you prefer YAML. Change the sensor ID and message to suit your home.

The same pattern works for Advent, Easter or a particular celebration using
the Today sensor's `event_key` attribute in a template condition.

## 6. Plan the week

Add the integration's read-only **Calendar** entity to a Home Assistant
Calendar card. Use the interactive date preview to inspect a future feast
and its artwork. For parish Mass times, add a separate calendar maintained
by your parish or household. The liturgical calendar lists celebrations
and does not provide local Mass schedules.


## Prepare for the coming week

Add the Liturgical Readings card for daily prayer. For a weekly notification,
call `liturgical_calendar.get_upcoming` with `days: 7` and
`min_grade: 4`, storing the response with `response_variable`.
Each item in `celebrations` contains a date, title, grade, rank, colors
and season. Grade 4 includes feasts and higher ranks. Confirm which dates
are holy days of obligation in your diocese before scheduling obligation
reminders.

### Weekly celebration bulletin

Create an automation and replace the entity ID with your Today sensor.
This creates a Home Assistant notification each Sunday morning. You can
replace the notification action with your preferred notification service.

```yaml
alias: Weekly liturgical bulletin
triggers:
  - trigger: time
    at: "08:00:00"
conditions:
  - condition: time
    weekday: [sun]
actions:
  - action: liturgical_calendar.get_upcoming
    data:
      entity_id: sensor.liturgical_calendar_us_today
      start_date: "{{ now().date().isoformat() }}"
      days: 7
      min_grade: 4
    response_variable: week
  - action: persistent_notification.create
    data:
      title: This week's celebrations
      message: >-
        {% for celebration in week.celebrations %}
        - {{ celebration.date }} — {{ celebration.title }}
        {% else %}
        No celebrations match the selected rank.
        {% endfor %}
mode: single
```

A grade of 4 includes feasts and higher ranks. Adjust the threshold to
include memorials or focus on solemnities. Consult the selected calendar's
source and local norms before treating a date as a day of obligation.
