"""Fetch and cache calendar years using Home Assistant's shared HTTP session."""
import asyncio
from datetime import timedelta
import logging

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import calendar_url, parse_calendar
from .artwork_selection import allocate, allocate_alternates, load_artwork
from .calendar_coverage import missing_dates
from .year_cache import retain_years
from .us_readings import async_readings
from pathlib import Path
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class LiturgicalCoordinator(DataUpdateCoordinator):
    """Refresh the selected calendar every twelve hours."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN,
                         update_interval=timedelta(hours=12))
        self.kind = entry.data["kind"]
        self.calendar_id = entry.data.get("calendar_id", "")
        self.store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self.years = {}
        self.lock = asyncio.Lock()
        self.loaded = False
        self.artwork_catalog = None
        self._views = {}
        self._view_lock = asyncio.Lock()
        self._reading_cache = {}

    async def _async_setup(self) -> None:
        """Load the last successful responses, if any."""
        self.artwork_catalog = await self.hass.async_add_executor_job(
            load_artwork, Path(__file__).parent)
        saved = await self.store.async_load()
        if isinstance(saved, dict):
            self.years = saved.get("years", {})
        self.loaded = True

    async def async_get_year(self, year: int, *, refresh: bool = False) -> dict:
        """Get a year, preserving the last good copy during outages."""
        async with self.lock:
            key = str(year)
            if key in self.years and not refresh:
                data = self.years.pop(key)
                self.years[key] = data
                return data
            url = calendar_url(self.kind, self.calendar_id, year)
            session = async_get_clientsession(self.hass)
            try:
                async with asyncio.timeout(30):
                    async with session.get(url, headers={"Accept": "application/json"}) as response:
                        response.raise_for_status()
                        payload = await response.json(content_type=None)
                days = parse_calendar(payload, year)
                missing = missing_dates(days, year)
                if missing:
                    raise ValueError(f"Calendar is missing {len(missing)} dates")
            except (ClientError, TimeoutError, ValueError, TypeError) as err:
                if key in self.years:
                    _LOGGER.debug("Using cached liturgical calendar for %s: %s", year, err)
                    return {**self.years[key], "stale": True}
                raise UpdateFailed(f"Unable to retrieve calendar for {year}: {err}") from err
            data = {"days": days, "year": year, "fetched_at": dt_util.utcnow().isoformat(), "stale": False}
            self.years[key] = data
            self.years = retain_years(self.years, dt_util.now().year)
            await self.store.async_save({"years": self.years})
            return data

    async def async_calendar_view(self, data: dict) -> dict:
        """Allocate artwork once per fetched year, including preview years."""
        key = (data["year"], data.get("fetched_at"))
        async with self._view_lock:
            if key in self._views:
                return {**self._views[key], "stale": data.get("stale", False)}
            assignments = await self.hass.async_add_executor_job(
                allocate, data["days"], *self.artwork_catalog)
            alternates = await self.hass.async_add_executor_job(
                allocate_alternates, data["days"], assignments, *self.artwork_catalog)
            view = {**data, "artwork_assignments": assignments,
                    "alternate_assignments": alternates}
            self._views = {k: v for k, v in self._views.items() if k[0] != key[0]}
            self._views[key] = view
            while len(self._views) > 3:
                self._views.pop(next(iter(self._views)))
            return view

    async def async_with_readings(self, view: dict, day: str) -> dict:
        """Add US references when the calendar API leaves them empty."""
        event = view["days"].get(day)
        if (self.kind != "nation" or self.calendar_id.upper() != "US"
                or not event or all((event.get("readings") or {}).get(k)
                                    for k in ("first_reading", "gospel"))):
            return view
        key = (day, event.get("name", ""))
        if key not in self._reading_cache:
            refs = await async_readings(async_get_clientsession(self.hass), day, key[1])
            if refs:
                if len(self._reading_cache) >= 8:
                    self._reading_cache.pop(next(iter(self._reading_cache)))
                self._reading_cache[key] = refs
        refs = self._reading_cache.get(key)
        if not refs:
            return view
        # Keep the calendar API's own references when it supplies them.
        merged = {**(refs.get("readings") or {}), **(event.get("readings") or {})}
        return {**view, "days": {**view["days"], day: {
            **event, **refs, "readings": merged, "gospel": merged.get("gospel", event.get("gospel", ""))}}}

    async def async_day(self, day: str) -> dict | None:
        """Read a date without changing the active Today sensor."""
        from datetime import date
        from .day import day_attributes

        selected = date.fromisoformat(day)
        data = await self.async_get_year(selected.year)
        view = await self.async_calendar_view(data)
        view = await self.async_with_readings(view, day)
        return day_attributes(day, view, self.artwork_catalog, self.years)

    async def _async_update_data(self) -> dict:
        data = await self.async_get_year(dt_util.now().year, refresh=True)
        view = await self.async_calendar_view(data)
        return await self.async_with_readings(view, dt_util.now().date().isoformat())

    def today(self) -> dict | None:
        """Return today's celebration in the Home Assistant time zone."""
        if not self.data:
            return None
        return self.data["days"].get(dt_util.now().date().isoformat())
