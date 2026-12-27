"""Today's liturgical celebration."""
from .day import day_attributes

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN



async def async_setup_entry(hass, entry, async_add_entities):
    """Set up today's sensor."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        TodaySensor(coordinator, entry),
        *(LiturgicalDetailSensor(coordinator, entry, key, name, icon)
          for key, name, icon in DETAILS),
    ])


class TodaySensor(CoordinatorEntity, SensorEntity):
    """The primary celebration for the current local date."""

    _attr_has_entity_name = True
    _attr_name = "Today"
    _attr_icon = "mdi:calendar-star"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_today"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title, manufacturer="Liturgical Calendar")

    async def async_added_to_hass(self):
        await super().async_added_to_hass()

        @callback
        def midnight(_now):
            self.async_write_ha_state()
            if (not self.coordinator.today() or
                    (self.coordinator.kind == "nation" and self.coordinator.calendar_id.upper() == "US")):
                self.hass.async_create_task(self.coordinator.async_request_refresh())

        self.async_on_remove(async_track_time_change(self.hass, midnight, hour=0, minute=0, second=0))

    @property
    def native_value(self):
        event = self.coordinator.today()
        return event.get("display_title", event["name"])[:255] if event else None

    @property
    def extra_state_attributes(self):
        event = self.coordinator.today()
        if not event:
            return {}
        day = dt_util.now().date().isoformat()
        attributes = day_attributes(day, self.coordinator.data,
                                    self.coordinator.artwork_catalog, self.coordinator.years)
        return {**(attributes or {}), "calendar_kind": self.coordinator.kind,
                "calendar_id": self.coordinator.calendar_id}

# Separate entities make these fields available to native tiles and automations.
DETAILS = (
    ("season_label", "Season", "mdi:calendar-range"),
    ("colors", "Liturgical color", "mdi:palette"),
    ("rank_label", "Celebration rank", "mdi:star-outline"),
    ("first_reading", "First reading", "mdi:book-open-page-variant"),
    ("responsorial_psalm", "Responsorial Psalm", "mdi:music-note-outline"),
    ("second_reading", "Second reading", "mdi:book-open-page-variant"),
    ("gospel_acclamation", "Gospel acclamation", "mdi:music-note-outline"),
    ("gospel", "Gospel reading", "mdi:book-cross"),
)


class LiturgicalDetailSensor(TodaySensor):
    """A small, independently usable view of a field on today's celebration."""

    def __init__(self, coordinator, entry, key, name, icon):
        super().__init__(coordinator, entry)
        self._key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name
        self._attr_icon = icon

    @property
    def native_value(self):
        event = self.coordinator.today()
        if not event:
            return None
        value = event.get(self._key)
        if self._key in ("first_reading", "responsorial_psalm", "second_reading", "gospel_acclamation"):
            value = (event.get("readings") or {}).get(self._key)
        if isinstance(value, list):
            value = ", ".join(str(item).capitalize() for item in value)
        return str(value)[:255] if value else None

    @property
    def extra_state_attributes(self):
        event = self.coordinator.today()
        return {"event_key": event["event_key"]} if event else {}
