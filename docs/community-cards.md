# Community cards

The integration is designed to work with native Home Assistant cards and
independent custom cards. Community cards can be maintained in this repository
or distributed separately through HACS as a dashboard repository.

## Data contract

Select a Today sensor from the Liturgical Calendar integration. Its state is
the primary celebration title. Its attributes include `date`, `event_key`,
`display_title`, `season`, `season_label`, `grade`, `rank_label`,
`colors` (an array), `gospel`, `other_events`, and `artwork` (or null).
Artwork includes `url`, `title`, `artist`, `source`, dimensions and focal
metadata. A thematic illustration can differ from the named celebration.
Use the artwork source and attribution when displaying it.

The read-only `liturgical_calendar.get_day` action accepts `entity_id` and
an ISO `date`, and returns a `day` object with the same display fields.
In a custom card, call Home Assistant's `callWS` with `type: "call_service"`,
`domain: "liturgical_calendar"`, `service: "get_day"`,
`service_data: {entity_id, date}` and `return_response: true`.
The result is in `response.day`. A request for an uncached year may need
network access. Handle unavailable data and stale responses.

## Contribute a card

Open a pull request with a focused card, an example YAML configuration,
documentation of options, and tests for missing entities and long titles.
Use a distinct custom element name and avoid modifying the clock's layout.
Include accessible controls, responsive sizing, and attribution for artwork.
Never require access to private Home Assistant configuration or external
credentials. Independent cards are welcome too. Open an issue with a link
if you would like the project to list yours.


## Reading and upcoming data

Today and `get_day` expose a `readings` object with any available
`first_reading`, `responsorial_psalm`, `second_reading`,
`gospel_acclamation`, and `gospel` reference strings. Missing keys are
normal. The top-level `gospel` field remains available for compatibility.
When LitCal provides multiple Mass forms, the daytime form is selected
when present. Other forms can have different readings. For US national
calendars, supplemental references include `readings_source` when available.
The integration checks the date and celebration before using a supplement.

`get_upcoming` accepts `entity_id`, `start_date`, `days` (1–90,
default 7) and `min_grade` (0–7, default 0). Its response contains
`celebrations`, an ordered list with `date`, `title`, `event_key`,
`grade`, `rank`, `colors` and `season`. The range is inclusive of
the start date. Only primary celebrations are returned. An uncached
year requires a network request. These grades do not encode obligations.
