# What the Bluetooth packets tell us

The rechargeable Goodnature Mouse Trap advertises service `0000600d-0000-1000-8000-00805f9b34fb` and manufacturer ID `0x0059`. The parser accepts exactly nine bytes of manufacturer data after the company ID. It discards the first four identifying bytes. Byte numbers below start at 1 in the remaining five-byte suffix.

| Observation | Suffix in hex | Activity | USB |
|---|---|---:|---|
| Charging | `00 34 0F 00 04` | 15 | Connected |
| Cable removed | `00 04 0F 00 04` | 15 | Disconnected |
| Settled | `00 0C 0F 00 03` | 15 | Disconnected |
| After first test | `00 0C 10 00 03` | 16 | Disconnected |
| Cable connected | `00 3C 10 00 03` | 16 | Connected |
| Charging | `00 34 10 00 04` | 16 | Connected |
| Cable removed | `00 04 10 00 04` | 16 | Disconnected |
| After second test | `00 0C 11 00 03` | 17 | Disconnected |
| Cable connected | `00 3C 11 00 03` | 17 | Connected |
| Charging | `00 34 11 00 04` | 17 | Connected |

Observations come from one trap. The app logged a Test fire separately from Mouse. After the first test, the app's Strikes count stayed at four. The BLE change took over a minute to appear. Byte 3 stayed at 16 while the displayed battery level rose from 16% to 64%. Byte 5 changed when the cable was removed. Neither byte should be used as the app's Strikes count.

## Open questions

- How does a real catch affect the suffix? Can a catch be distinguished from a test?
- Does byte 3 wrap at 255 or form part of a larger field?
- What does the trap advertise when fully charged?

If a catch occurs during normal use, a report with the before and after suffix, app event type, firmware version and approximate delay would be useful. Never post raw captures, addresses or device identifiers.

[Manufacturer guidance](https://help.goodnature.co.nz/article/749-how-to-check-the-the-goodnature-mouse-trap) · [Community observations](https://community.home-assistant.io/t/custom-firmware-that-reads-information-from-a-ble-device-and-creates-entities-of-it/823915/8)
