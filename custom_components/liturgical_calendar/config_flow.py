"""Configure a Roman liturgical calendar."""
import asyncio

from aiohttp import ClientError
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from .api import calendar_url, parse_calendar
from .const import DOMAIN


class LiturgicalCalendarConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up a national, diocesan, or general calendar."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            kind = user_input["kind"]
            calendar_id = user_input.get("calendar_id", "").strip() if kind != "general" else ""
            try:
                url = calendar_url(kind, calendar_id, dt_util.now().year)
                await self.async_set_unique_id(f"{kind}:{calendar_id}")
                self._abort_if_unique_id_configured()
                async with asyncio.timeout(30):
                    async with async_get_clientsession(self.hass).get(
                        url, headers={"Accept": "application/json"}
                    ) as response:
                        if response.status == 404:
                            errors["calendar_id"] = "not_found"
                        else:
                            response.raise_for_status()
                            parse_calendar(await response.json(content_type=None), dt_util.now().year)
                if not errors:
                    title = "General Roman Calendar" if kind == "general" else f"Liturgical Calendar {calendar_id}"
                    return self.async_create_entry(title=title, data={"kind": kind, "calendar_id": calendar_id})
            except (ValueError, TypeError):
                errors["calendar_id"] = "invalid_id"
            except (ClientError, TimeoutError):
                errors["base"] = "cannot_connect"
        schema = vol.Schema({
            vol.Required("kind", default="nation"): vol.In({
                "general": "General Roman Calendar",
                "nation": "National calendar",
                "diocese": "Diocesan calendar",
            }),
            vol.Optional("calendar_id", default="US"): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
