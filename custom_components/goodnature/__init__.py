"""Local, receive-only Goodnature Mouse Trap integration."""

import voluptuous as vol

from homeassistant.config_entries import SOURCE_IMPORT
from homeassistant.const import CONF_NAME, Platform
from homeassistant.helpers import config_validation as cv

from .protocol import DOMAIN
from .receiver import coordinator

CONFIG_SCHEMA = vol.Schema({
    DOMAIN: vol.Schema({vol.Required("local_receiver"): cv.string})
}, extra=vol.ALLOW_EXTRA)

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup(hass, config):
    if DOMAIN in config:
        hass.async_create_task(hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_IMPORT},
            data={CONF_NAME: config[DOMAIN]["local_receiver"]},
        ))
    return True


async def async_setup_entry(hass, entry):
    if entry.data.get("receiver"):
        entry.runtime_data = coordinator(hass, entry)
        await entry.runtime_data.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
