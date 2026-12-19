"""Track BLE status bytes without opening a GATT connection."""

from datetime import timedelta

from homeassistant.components import bluetooth
from homeassistant.helpers.entity import Entity
from homeassistant.const import CONF_ADDRESS, EntityCategory
from homeassistant.core import callback
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.event import async_track_time_interval

from .protocol import COMPANY, DOMAIN, SERVICE, Frame, parse


class TrapEntity(Entity):
    """Provide the latest validated frame for a trap diagnostic."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_available = False

    def __init__(self, entry):
        self._receiver = entry.runtime_data if entry.data.get("receiver") else None
        self.address = entry.data.get(CONF_ADDRESS, "local_receiver")
        self._attr_unique_id = f"{self.address}_{self._attr_translation_key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            connections=set() if self._receiver else {(CONNECTION_BLUETOOTH, self.address)},
            manufacturer="Goodnature",
            model="Mouse Trap",
            name=entry.title,
        )
        self._last_time = float("-inf")
        self.frame: Frame | None = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if self._receiver:
            self.async_on_remove(self._receiver.async_add_listener(self._snapshot))
            self._snapshot()
            return
        self.async_on_remove(bluetooth.async_register_callback(
            self.hass, self._receive,
            bluetooth.BluetoothCallbackMatcher(
                address=self.address, service_uuid=SERVICE,
                manufacturer_id=COMPANY, connectable=False,
            ),
            bluetooth.BluetoothScanningMode.PASSIVE,
            replay=bluetooth.BluetoothCallbackReplay.DISABLED,
        ))
        self.async_on_remove(async_track_time_interval(
            self.hass, self._refresh, timedelta(seconds=30)
        ))
        self._refresh(None)

    @callback
    def _snapshot(self):
        if self._receiver.last_update_success:
            self._apply(self._receiver.data)
        elif self._attr_available:
            self._attr_available = False
            self.async_write_ha_state()

    @callback
    def _refresh(self, now):
        info = bluetooth.async_last_service_info(
            self.hass, self.address, connectable=False
        )
        if info is not None and bluetooth.async_address_present(
            self.hass, self.address, connectable=False
        ):
            self._receive(info, None)
        elif self._attr_available:
            self._attr_available = False
            self.async_write_ha_state()

    @callback
    def _receive(self, info, change):
        if info.address != self.address or info.time <= self._last_time:
            return
        frame = parse(info)
        if frame is None:
            return
        self._last_time = info.time
        self._apply(frame)

    @callback
    def _apply(self, frame):
        if self._attr_available and frame == self.frame:
            return
        self.frame = frame
        self._attr_available = True
        self.async_write_ha_state()
