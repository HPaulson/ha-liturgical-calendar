"""Read-only Home Assistant calendar for liturgical celebrations."""
from datetime import date, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the calendar."""
    async_add_entities([LiturgicalCalendar(hass.data[DOMAIN][entry.entry_id], entry)])


def as_event(day, data):
    """Convert one primary celebration to an all-day event."""
    start = date.fromisoformat(day)
    description = " · ".join(filter(None, [data.get("season_label"), data.get("grade_label"), data.get("octave")]))
    return CalendarEvent(start=start, end=start + timedelta(days=1), summary=data.get("display_title", data["name"]), description=description)


class LiturgicalCalendar(CoordinatorEntity, CalendarEntity):
    """A read-only calendar of the primary daily celebrations."""

    _attr_has_entity_name = True
    _attr_name = "Calendar"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_calendar"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title, manufacturer="Liturgical Calendar")

    @property
    def event(self):
        today = self.coordinator.today()
        return as_event(dt_util.now().date().isoformat(), today) if today else None

    async def async_get_events(self, hass, start_date, end_date):
        """Return events within the requested interval, including multi-year ranges."""
        start = dt_util.as_local(start_date)
        end = dt_util.as_local(end_date)
        if end <= start or end.year - start.year > 2:
            return []
        events = []
        try:
            for year in range(start.year, end.year + 1):
                data = await self.coordinator.async_get_year(year)
                for day, celebration in sorted(data["days"].items()):
                    day_start = dt_util.start_of_local_day(date.fromisoformat(day))
                    if day_start < end and day_start + timedelta(days=1) > start:
                        events.append(as_event(day, celebration))
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
        return events
