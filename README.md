<img src="custom_components/goodnature/brand/icon.png" width="88" alt="Mouse with a radio signal">

# Goodnature Mouse Trap for Home Assistant

[![Tests](https://github.com/CheSema/goodnature-ha/actions/workflows/check.yml/badge.svg)](https://github.com/CheSema/goodnature-ha/actions/workflows/check.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[Русская инструкция](docs/ru.md) · [Releases](https://github.com/CheSema/goodnature-ha/releases) · [BLE observations](docs/protocol.md)

Get a local reminder to check your rechargeable Goodnature Mouse Trap, even when your phone is away. This unofficial integration listens to Bluetooth advertisements. It needs no cloud credentials or pairing and sends no commands to the trap.

> **Experimental.** Two test fires each increased the activity counter by one. A real catch has yet to be verified. Treat an alert as a reminder to inspect the trap. Keep the official app and regular checks in place. A24 / Chirp devices are outside the scope of this project.

## What you get

| Entity | What it shows |
|---|---|
| Activity counter | A raw value from 0 to 255. Test fires also count. |
| Charger connected | The likely cable state. Unrecognized values show as unknown. |
| BLE status bytes | Five diagnostic bytes you can compare with the app. |

Battery percentage, lure status and catch classification are still open questions.

## Install

Use Home Assistant Core 2026.12 or later. You need the Bluetooth integration and a local adapter or ESPHome Bluetooth proxy in range. For a container without Bluetooth access, follow the [optional Linux receiver guide](receiver/README.md).

### HACS custom repository

1. Open HACS → ⋮ → Custom repositories.
2. Add `https://github.com/CheSema/goodnature-ha` as an **Integration**.
3. Search for **Goodnature Mouse Trap**. Enable pre-release versions in the download dialog if necessary. Download the integration and restart Home Assistant.

### Manual installation

Download **goodnature.zip** from [Releases](https://github.com/CheSema/goodnature-ha/releases). Extract it into `/config/custom_components/goodnature/` so that `manifest.json` is directly inside that folder. Restart Home Assistant.

### Connect your trap

Open **Settings → Devices & services** and confirm the discovered trap, or select **Add integration → Goodnature Mouse Trap**. Check the three diagnostic entities on its device page. If you have multiple traps, use their Bluetooth addresses to tell them apart.

## Get notified

Copy this into the YAML editor for a new automation. Replace the sample entity ID with the actual activity counter entity ID. For phone delivery, replace the persistent notification action with your own mobile app notification action.

```yaml
alias: Check the mouse trap
triggers:
  - trigger: event
    event_type: goodnature_activity_increased
    event_data:
      entity_id: sensor.example_activity_counter
actions:
  - action: persistent_notification.create
    data:
      title: Check the mouse trap
      message: >-
        Activity changed from {{ trigger.event.data.previous }}
        to {{ trigger.event.data.current }}. Test fires also count.
```

The counter entity must be enabled. The first reading after each restart sets a baseline. Each observed increase emits one event with `entity_id`, `previous`, `current` and `receiver` (bluetooth or local). Repeated packets and decreases are silent. Events during downtime or a counter rollover can be missed. Changes may take over a minute to appear.

## Troubleshooting

- **No discovery** — Check Home Assistant's Bluetooth advertisement monitor for GN and service 0x600D. Close the phone app temporarily and move the receiver closer.
- **Unavailable** — Check Bluetooth coverage. For the host receiver check the snapshot age and service status.
- **No alert** — Listen for `goodnature_activity_increased` in Developer Tools → Events. Compare the entity ID with the automation and review its trace.
- **Remove** — Delete your automation and config entry, uninstall the component and restart. For the optional receiver remove its YAML section first.

[Report an issue](https://github.com/CheSema/goodnature-ha/issues/new/choose) · [Contribute](CONTRIBUTING.md) · [MIT license](LICENSE)
