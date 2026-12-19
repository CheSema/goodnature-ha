"""Experimental charger connection diagnostic."""

from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import TrapEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ChargerConnected(entry)])


class ChargerConnected(TrapEntity, BinarySensorEntity):
    """Report observed cable states without inferring charge percentage."""

    _attr_translation_key = "charger_connected"
    _attr_icon = "mdi:power-plug"

    @property
    def is_on(self) -> bool | None:
        return self.frame.charger_connected if self.frame else None
