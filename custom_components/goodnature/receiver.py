"""Consume the optional host receiver's atomic, identifier-free snapshot."""

from datetime import timedelta
import logging
from os import fstat
from pathlib import Path
import time

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .protocol import DOMAIN, Frame


def read_snapshot(path: Path) -> Frame:
    try:
        with path.open("rb") as stream:
            age = time.time() - fstat(stream.fileno()).st_mtime
            data = bytes.fromhex(stream.read(12).decode("ascii").strip())
        if len(data) != 5 or not -5 <= age <= 180:
            raise UpdateFailed("Stale or invalid Goodnature snapshot")
        return Frame(data)
    except (OSError, ValueError) as error:
        raise UpdateFailed("Goodnature snapshot unavailable") from error


def coordinator(hass, entry):
    path = Path(hass.config.path(".goodnature", "status"))

    async def update():
        return await hass.async_add_executor_job(read_snapshot, path)

    return DataUpdateCoordinator(
        hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry,
        update_method=update, update_interval=timedelta(seconds=5), always_update=False,
    )
