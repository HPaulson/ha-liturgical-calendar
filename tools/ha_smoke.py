"""Isolated Home Assistant runtime smoke test using bundled fixture data."""
import asyncio, gzip, json, sys, tempfile
from pathlib import Path
from types import MappingProxyType, SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry, ConfigEntries
from homeassistant.helpers import entity_registry as er, device_registry as dr, frame
from custom_components.liturgical_calendar.sensor import LiturgicalDetailSensor, DETAILS
from custom_components.liturgical_calendar import async_setup
from custom_components.liturgical_calendar.coordinator import LiturgicalCoordinator
from custom_components.liturgical_calendar import coordinator as coordinator_module
from custom_components.liturgical_calendar.artwork_selection import load_artwork
from custom_components.liturgical_calendar.api import parse_calendar

async def main():
    temp = tempfile.TemporaryDirectory(prefix='litcal-ha-smoke-')
    hass = HomeAssistant(temp.name)
    hass.config_entries = ConfigEntries(hass, {})
    await hass.config_entries.async_initialize()
    # Ignored entries can be registered without starting a network-backed setup.
    entry = ConfigEntry(version=1, minor_version=1, domain='liturgical_calendar',
                        title='US', data={'kind':'nation','calendar_id':'US'},
                        options={}, source="ignore", unique_id='nation:US',
                        discovery_keys=MappingProxyType({}), subentries_data=None)
    await hass.config_entries.async_add(entry)
    # Keep the runtime smoke independent of network and zeroconf setup.
    coordinator_module.async_get_clientsession = lambda _hass: None
    async def fixture_readings(_session, _day, _name):
        return None
    coordinator_module.async_readings = fixture_readings
    coordinator = LiturgicalCoordinator(hass, entry)
    coordinator.artwork_catalog = load_artwork(ROOT/'custom_components/liturgical_calendar')
    with gzip.open(ROOT/'tests/fixtures/us-2028.json.gz','rt') as f:
        days = parse_calendar(json.load(f), 2028)
    data = {'year':2028,'days':days,'fetched_at':'fixture','stale':False}
    async def get_year(year, **kwargs):
        assert year == 2028
        return data
    coordinator.async_get_year = get_year
    coordinator.years = {'2028':data}
    hass.data['liturgical_calendar'] = {entry.entry_id:coordinator}
    frame.async_setup(hass)
    dr.async_setup(hass)
    await dr.async_load(hass)
    await er.async_load(hass)
    sensor = er.async_get(hass).async_get_or_create('sensor','liturgical_calendar',
        entry.entry_id+'_today', config_entry=entry, suggested_object_id='liturgical_calendar_us_today')
    await async_setup(hass,{})
    response = await hass.services.async_call('liturgical_calendar','get_day',
        {'entity_id':sensor.entity_id,'date':'2028-04-16'}, blocking=True, return_response=True)
    assert response['day']['date'] == '2028-04-16'
    assert response['day']['artwork']['url'].startswith('/liturgical_calendar_static/')
    assert response['day']['display_title']
    sample = response['day']
    for key, name, icon in DETAILS:
        detail = LiturgicalDetailSensor(SimpleNamespace(today=lambda: sample), entry, key, name, icon)
        assert detail.unique_id == entry.entry_id + '_' + key
        assert detail.native_value is None or isinstance(detail.native_value, str)
    upcoming = await hass.services.async_call('liturgical_calendar','get_upcoming',
        {'entity_id':sensor.entity_id,'start_date':'2028-04-16','days':7,'min_grade':4},
        blocking=True, return_response=True)
    assert upcoming['celebrations'] and upcoming['celebrations'][0]['date'] == '2028-04-16'
    assert all(item['grade'] >= 4 for item in upcoming['celebrations'])
    print('HA service smoke passed:', sensor.entity_id, response['day']['display_title'])
    try:
        await hass.services.async_call('liturgical_calendar','get_day',
            {'entity_id':'sensor.other','date':'2028-04-16'}, blocking=True, return_response=True)
    except Exception as err:
        print('Invalid sensor rejected:',type(err).__name__)
    else:
        raise AssertionError('Invalid sensor accepted')
    await hass.async_stop()
    temp.cleanup()

asyncio.run(main())
