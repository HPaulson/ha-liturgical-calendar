"""Set up Liturgical Calendar."""
from datetime import date
from pathlib import Path

import voluptuous as vol

from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.update_coordinator import UpdateFailed

from .api import celebrations_in_range
from .const import CARD_URL, DOMAIN, PLATFORMS, STATIC_URL, SWIPE_URL
from .coordinator import LiturgicalCoordinator


CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register the read-only date lookup action."""
    async def get_day(call: ServiceCall) -> dict:
        coordinator = await calendar_coordinator(call)
        try:
            selected = date.fromisoformat(call.data["date"])
            if selected.year == 9999:
                raise ValueError
        except ValueError as err:
            raise HomeAssistantError("Enter a valid ISO date before year 9999") from err
        try:
            result = await coordinator.async_day(selected.isoformat())
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
        if result is None:
            raise HomeAssistantError("The calendar has no celebration for this date")
        return {"day": result}

    async def calendar_coordinator(call):
        entity_id = call.data["entity_id"]
        registry_entry = er.async_get(hass).async_get(entity_id)
        if (not registry_entry or registry_entry.platform != DOMAIN
                or not entity_id.startswith("sensor.")
                or not registry_entry.config_entry_id
                or registry_entry.unique_id != f"{registry_entry.config_entry_id}_today"):
            raise HomeAssistantError("Choose a Liturgical Calendar sensor")
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if not user or not user.permissions.check_entity(entity_id, POLICY_READ):
                raise Unauthorized(context=call.context, entity_id=entity_id)
        coordinator = hass.data.get(DOMAIN, {}).get(registry_entry.config_entry_id)
        if coordinator is None:
            raise HomeAssistantError("Calendar is not loaded")
        return coordinator

    async def get_upcoming(call: ServiceCall) -> dict:
        """Return primary celebrations in a bounded date range."""
        from datetime import timedelta
        coordinator = await calendar_coordinator(call)
        try:
            start = date.fromisoformat(call.data["start_date"])
            end = start + timedelta(days=call.data["days"] - 1)
        except (ValueError, OverflowError) as err:
            raise HomeAssistantError("Enter a valid ISO start date") from err
        results = []
        for year in range(start.year, end.year + 1):
            try:
                data = await coordinator.async_get_year(year)
            except UpdateFailed as err:
                raise HomeAssistantError(str(err)) from err
            results.extend(celebrations_in_range(
                data["days"], start.isoformat(), end.isoformat(), call.data["min_grade"]))
        return {"celebrations": results}

    hass.services.async_register(
        DOMAIN, "get_day", get_day,
        schema=vol.Schema({vol.Required("entity_id"): cv.entity_id,
                           vol.Required("date"): cv.string}),
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN, "get_upcoming", get_upcoming,
        schema=vol.Schema({
            vol.Required("entity_id"): cv.entity_id,
            vol.Required("start_date"): cv.string,
            vol.Optional("days", default=7): vol.All(vol.Coerce(int), vol.Range(min=1, max=90)),
            vol.Optional("min_grade", default=0): vol.All(vol.Coerce(int), vol.Range(min=0, max=7)),
        }),
        supports_response=SupportsResponse.ONLY,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a calendar and register the frontend card."""
    coordinator = LiturgicalCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    if not hass.data.get(f"{DOMAIN}_frontend"):
        await hass.http.async_register_static_paths([
            StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "www"), True)
        ])
        frontend.add_extra_js_url(hass, CARD_URL)
        frontend.add_extra_js_url(hass, SWIPE_URL)
        hass.data[f"{DOMAIN}_frontend"] = True
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a calendar."""
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
        return True
    return False
