# Changelog

## 1.0.8

### Added
- German, Portuguese and Spanish translations: setup, entity names and states, and the controller clock warning.

## 1.0.7

### Added
- French translation: setup, entity names and states, and the controller clock warning. Contributed by @bignooz (#7).

## 1.0.6

### Added
- Ecodan: each new fault is written once to the Home Assistant log, with the raw frame, the decoded code and MELCloud's own code, so that a real fault can be reported exactly. Nothing is logged without a fault. Contributed by @bignooz (#4).

### Fixed
- Ecodan: fault codes ending in zero are shown with the digit (`E0`, `J0`), not with the letter O. Reported by @bignooz (#3).

## 1.0.5

### Fixed
- Air conditioner temperatures below 0 °C are read correctly.
- A requested value stays on screen while the unit works on the command, and every command is checked and sent again if the unit did not apply it. A newer command replaces an older one.
- Short dropouts of the Wi-Fi adapter no longer make the entities unavailable.
- Air conditioners: AUTO mode is sent as the unit expects it.
- Ecodan: the fault code is shown as on the controller, heat source 4 is read as the boiler, and the heating eco, dry-up and cooling curve modes are known.
- The network scan goes on when a host answers in another encoding, and a discovered unit can be added by hand.
- Entities are created only once the unit's data has arrived.

## 1.0.0

First public release.

### Features
- **Local API**: reads and controls Mitsubishi Electric units through the MELCloud Wi-Fi adapter's local `/smart` endpoint, without the cloud.
- **Setup**: network scan (CIDR) or manual IP; units are detected automatically (Ecodan air-to-water or air-to-air) and identified by MAC, so IP changes are picked up on re-scan. Extra units found by a scan appear under *Discovered*.
- **Ecodan**: hot water `water_heater`, zone 1 `climate` and control-type `select`, forced hot water and system power switches, and sensors for temperatures, modes, pumps, valves, heaters, energy, COP / EER, estimated electrical power and calculated thermal power.
- **Air conditioner**: `climate` entity (mode, target, fan, vanes) and sensors including instantaneous power in W.
- **Cloud friendly**: polling never changes the adapter's MELCloud setting, so the MELCloud app keeps working alongside.
- **Clock watchdog**: controller clock offset sensor, a problem sensor and a Repairs warning when the Ecodan clock differs from Home Assistant's time by 10 minutes or more (e.g. a manual summer-time setting after a daylight-saving change). The warning clears itself once the clock is right.
- **Estimated electrical power** for the Ecodan averaged over the counter steps of the last 10 minutes, so it stays steady with 30 s polling.
- English and Italian translations.
