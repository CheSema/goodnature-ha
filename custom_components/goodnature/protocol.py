"""Read-only parser for observed Goodnature BLE advertisements."""

from dataclasses import dataclass

DOMAIN = "goodnature"
SERVICE = "0000600d-0000-1000-8000-00805f9b34fb"
COMPANY = 89


@dataclass(frozen=True, slots=True)
class Frame:
    """Five trailing bytes. The device identifier is intentionally omitted."""

    payload: bytes

    @property
    def activity_counter(self) -> int:
        """Third byte observed to increment after each of two test fires."""
        return self.payload[2]

    @property
    def charger_connected(self) -> bool | None:
        """Only classify status values observed in the USB cable test."""
        status = self.payload[1]
        if status in (0x34, 0x3C):
            return True
        if status in (0x04, 0x0C):
            return False
        return None


def parse(info) -> Frame | None:
    """Reject other services and unknown packet layouts."""
    if SERVICE not in info.service_uuids:
        return None
    data = info.manufacturer_data.get(COMPANY, b"")
    if len(data) != 9:
        return None
    return Frame(bytes(data[4:]))
