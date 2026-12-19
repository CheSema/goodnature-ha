# Optional host receiver for Linux

For a Home Assistant container without access to the local Bluetooth socket, one trap can be monitored by a host process. The default installation uses native Home Assistant Bluetooth. Choose one receiver per trap.

1. Install the integration from the release ZIP. On the host use BlueZ, systemd, Python 3, dbus-python and PyGObject. The sample unit assumes adapter hci0, a non-root account named goodnature with BlueZ discovery access, and /opt/homeassistant/config mounted at /config. Adapt paths and user to your installation.
2. Copy bluez.py to /usr/local/lib/goodnature-ble/bluez.py and goodnature-ble.service to /etc/systemd/system/. Keep both root-owned. Create /opt/homeassistant/config/.goodnature owned by the service user, mode 0700. Home Assistant must be able to read its files. The example uses a root container. The unit exposes the directory to the receiver as /run/goodnature-ble.
3. Put GOODNATURE_ID followed by an equals sign and eight hex digits in /etc/goodnature-ble.env (root, mode 0600). Use the first four manufacturer payload bytes following company ID 0x0059 for your own trap. Keep this value private.
4. Run `systemctl daemon-reload` and `systemctl enable --now goodnature-ble`. Check the status file for exactly ten hex digits. The service publishes changed values immediately and refreshes the snapshot on the first advertisement after 60 seconds. It never writes to the trap.
5. Add this to configuration.yaml and restart Home Assistant.

```yaml
goodnature:
  local_receiver: "Outdoor trap"
```

The integration imports one entry, polls the file every five seconds and marks data over three minutes old unavailable. BLE broadcasts are unauthenticated. The identifier filter reduces mix-ups but cannot establish sender authenticity. Activity alerts are advisory. Use the event field `receiver: local` for this entry. Host files are separate from the Home Assistant ZIP.

To remove, first remove the YAML section and related automations, restart HA and remove the imported entry. Disable and stop goodnature-ble before removing the unit, script, environment file and snapshot directory.
