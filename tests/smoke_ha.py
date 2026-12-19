"""Run in the Home Assistant image, with the project root on sys.path."""

from types import SimpleNamespace
from unittest.mock import Mock, patch, call

from homeassistant.components import bluetooth
from custom_components.goodnature.config_flow import GoodnatureConfigFlow
from custom_components.goodnature.sensor import ActivityCounter, TrapStatus
from custom_components.goodnature.binary_sensor import ChargerConnected
from custom_components.goodnature.protocol import SERVICE

address = "00:00:00:00:00:01"
entry = SimpleNamespace(data={"address": address}, title="Test")
entity = TrapStatus(entry)
entity.entity_id = "sensor.test"
entity.hass = Mock()
assert GoodnatureConfigFlow.VERSION == 1
assert bluetooth.BluetoothCallbackReplay.DISABLED
assert bluetooth.BluetoothCallbackMatcher(address=address)["address"] == address
with patch.object(TrapStatus, "async_write_ha_state"):
    for timestamp, suffix in [
        (1, "00340f0004"), (2, "00040f0004"), (3, "000c0f0003"),
        (4, "000c100003"), (5, "000c100003"), (2, "00040f0004"),
    ]:
        entity._receive(SimpleNamespace(
            address=address, time=timestamp, service_uuids=[SERVICE],
            manufacturer_data={89: bytes(4) + bytes.fromhex(suffix)},
        ), None)
    entity.hass.bus.async_fire.assert_not_called()
    assert entity.native_value == "00 0c 10 00 03"
    assert entity.async_write_ha_state.call_count == 4

charger = ChargerConnected(entry)
charger.hass = entity.hass
assert charger.unique_id != entity.unique_id
assert charger.is_on is None
with patch.object(ChargerConnected, "async_write_ha_state"):
    for timestamp, (suffix, expected) in enumerate([
        ("000c100003", False), ("003c100003", True),
        ("0034100004", True), ("0024100004", None),
    ]):
        charger._receive(SimpleNamespace(
            address=address, time=timestamp, service_uuids=[SERVICE],
            manufacturer_data={89: bytes(4) + bytes.fromhex(suffix)},
        ), None)
        assert charger.is_on is expected
    charger.hass.bus.async_fire.assert_not_called()

# Simulate loss of contact, recovery and an unrelated trap.
with (
    patch.object(ChargerConnected, "async_write_ha_state") as write,
    patch.object(bluetooth, "async_last_service_info", return_value=None),
):
    charger._refresh(None)
    assert not charger.available
    charger._refresh(None)
    assert write.call_count == 1
    charger._receive(SimpleNamespace(
        address=address, time=10, service_uuids=[SERVICE],
        manufacturer_data={89: bytes(4) + bytes.fromhex("0034100004")},
    ), None)
    assert charger.available and charger.is_on
    charger._receive(SimpleNamespace(
        address="00:00:00:00:00:02", time=11, service_uuids=[SERVICE],
        manufacturer_data={89: bytes(4) + bytes.fromhex("000c100003")},
    ), None)
    assert charger.is_on
    assert write.call_count == 2

counter = ActivityCounter(entry)
counter.hass = Mock()
counter.entity_id = "sensor.test_activity"
with patch.object(ActivityCounter, "async_write_ha_state"):
    for timestamp, suffix in enumerate([
        "00340f0004", "00040f0004", "000c0f0003", "000c100003",
        "003c100003", "0034100004", "0004100004", "000c110003",
        "000c110003", "003c110003", "0034110004",
    ]):
        counter._receive(SimpleNamespace(
            address=address, time=timestamp, service_uuids=[SERVICE],
            manufacturer_data={89: bytes(4) + bytes.fromhex(suffix)},
        ), None)
    assert counter.native_value == 17
    assert counter.hass.bus.async_fire.call_args_list == [
        call("goodnature_activity_increased", {
            "entity_id": counter.entity_id, "previous": value, "current": value + 1, "receiver": "bluetooth"
        }) for value in (15, 16)
    ]

from pathlib import Path
import tempfile
import os
from custom_components.goodnature.receiver import read_snapshot, UpdateFailed

host = SimpleNamespace(last_update_success=True)
local = ActivityCounter(SimpleNamespace(
    title="Trap", data={"receiver": True}, runtime_data=host,
))
local.hass = Mock()
local.entity_id = "sensor.local_test"
with tempfile.TemporaryDirectory() as directory, patch.object(ActivityCounter, "async_write_ha_state"):
    path = Path(directory) / "status"
    for suffix in ["0034100004", "0004100004", "000c110003", "003c110003", "0034110004"]:
        path.write_text(suffix + "\n")
        host.data = read_snapshot(path)
        local._snapshot()
    os.utime(path, (0, 0))
    try:
        read_snapshot(path)
    except UpdateFailed:
        pass
    else:
        raise AssertionError("Accepted stale status")
    host.last_update_success = False
    local._snapshot()
    assert not local.available
    host.last_update_success = True
    local._snapshot()
    assert local.available
    local.hass.bus.async_fire.assert_called_once_with(
        "goodnature_activity_increased",
        {"entity_id": local.entity_id, "previous": 16, "current": 17, "receiver": "local"},
    )
print("HA smoke test passed")
