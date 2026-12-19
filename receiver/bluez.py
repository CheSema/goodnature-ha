"""Receive a single GMT on BlueZ and atomically publish its status suffix."""

import os
from pathlib import Path
import time

import dbus
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

SERVICE = "0000600d-0000-1000-8000-00805f9b34fb"
IDENTIFIER = bytes.fromhex(os.environ["GOODNATURE_ID"])
if len(IDENTIFIER) != 4:
    raise ValueError("Expected a four-byte identifier")
OUTPUT = Path(os.environ["GOODNATURE_DIR"]) / "status"
DEVICE = "org.bluez.Device1"
known = set()
previous = None
published = 0


def receive(path, fields):
    global previous, published
    if SERVICE in fields.get("UUIDs", []):
        known.add(path)
    data = bytes(fields.get("ManufacturerData", {}).get(89, []))
    if path not in known or len(data) != 9 or data[:4] != IDENTIFIER:
        return
    now = time.monotonic()
    if data == previous and now - published < 60:
        return
    try:
        temporary = OUTPUT.with_suffix(".tmp")
        temporary.write_text(data[4:].hex() + "\n", encoding="ascii")
        temporary.replace(OUTPUT)
    except OSError:
        loop.quit()
        return
    if data != previous:
        print("Updated trap status", data[4:].hex(), flush=True)
    previous, published = data, now


def changed(interface, fields, invalid, path=None):
    if interface == DEVICE:
        receive(path, fields)


def added(path, interfaces):
    receive(path, interfaces.get(DEVICE, {}))


def removed(path, interfaces):
    if DEVICE in interfaces:
        known.discard(path)


DBusGMainLoop(set_as_default=True)
loop = GLib.MainLoop()
bus = dbus.SystemBus()
adapter = dbus.Interface(bus.get_object("org.bluez", "/org/bluez/hci0"), "org.bluez.Adapter1")
manager = dbus.Interface(bus.get_object("org.bluez", "/"), "org.freedesktop.DBus.ObjectManager")
bus.add_signal_receiver(changed, "PropertiesChanged", "org.freedesktop.DBus.Properties",
                        bus_name="org.bluez", path_keyword="path")
for handler, signal in ((added, "InterfacesAdded"), (removed, "InterfacesRemoved")):
    bus.add_signal_receiver(handler, signal, "org.freedesktop.DBus.ObjectManager", bus_name="org.bluez")
for path, fields in manager.GetManagedObjects().items():
    if SERVICE in fields.get(DEVICE, {}).get("UUIDs", []):
        known.add(path)
bus.watch_name_owner("org.bluez", lambda owner: None if owner else loop.quit())
adapter.SetDiscoveryFilter(dbus.Dictionary({
    "Transport": "le", "DuplicateData": dbus.Boolean(True),
    "UUIDs": dbus.Array([SERVICE], signature="s"),
}, signature="sv"))
adapter.StartDiscovery()
try:
    loop.run()
finally:
    adapter.StopDiscovery()
