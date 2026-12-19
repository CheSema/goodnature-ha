"""Expose the diagnostic BLE payload."""

from homeassistant.components.sensor import SensorEntity

from homeassistant.core import callback

from .entity import TrapEntity
from .protocol import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([TrapStatus(entry), ActivityCounter(entry)])


class TrapStatus(TrapEntity, SensorEntity):
    """Report only the anonymous five-byte suffix."""

    _attr_translation_key = "status_bytes"
    _attr_icon = "mdi:bluetooth"

    @property
    def native_value(self) -> str | None:
        return self.frame.payload.hex(" ") if self.frame else None


class ActivityCounter(TrapEntity, SensorEntity):
    """Report a possible mechanical cycle, including user-initiated tests."""

    _attr_translation_key = "activity_counter"
    _attr_icon = "mdi:counter"

    @property
    def native_value(self) -> int | None:
        return self.frame.activity_counter if self.frame else None

    @callback
    def _apply(self, frame):
        previous = self.native_value
        super()._apply(frame)
        current = self.native_value
        if previous is not None and current is not None and current > previous:
            self.hass.bus.async_fire(
                f"{DOMAIN}_activity_increased",
                {
                    "entity_id": self.entity_id,
                    "previous": previous,
                    "current": current,
                    "receiver": "local" if self._receiver else "bluetooth",
                },
            )
