<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/melocal/brand/dark_logo@2x.png">
  <img src="custom_components/melocal/brand/logo@2x.png" alt="MELocal" width="380">
</picture>

### Mitsubishi Electric units in Home Assistant, without the cloud

[![GitHub Release][releases-shield]][releases] [![License][license-shield]][license] [![hacs][hacs-shield]][hacs] [![Home Assistant][ha-shield]][ha]

[Installation](#installation) &nbsp; [Setup](#setup) &nbsp; [Entities](#entities) &nbsp; [Troubleshooting](#troubleshooting) &nbsp; [Changelog](CHANGELOG.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/house-dark.svg">
  <img src="docs/images/house-light.svg" alt="A house cut open: inside, Home Assistant talks to the air conditioner and to the Ecodan over the home network. MELCloud is outside and not needed." width="100%">
</picture>

MELocal reads and controls Ecodan heat pumps and air conditioners through the MELCloud Wi-Fi adapter they already have. Home Assistant talks to the adapter directly on your network: no MELCloud account, no internet connection. If you use the MELCloud app, it keeps working.

## Features

- **Local control**: Climate, hot water, switches and selects work entirely over your network
- **Finds your units**: Scans one or more networks and recognises heat pumps and air conditioners by itself, or takes an IP address
- **Follows address changes**: Units are known by MAC address; a new scan updates their IP
- **Ready for the Energy dashboard**: Energy counters are cumulative (`total_increasing`)
- **Watches the Ecodan clock**: Warns under Repairs when the controller's clock is off, for example after a missed daylight-saving change
- **Leaves the cloud setting alone**: MELocal never changes the adapter's connection to MELCloud
- **Six languages**: English, French, German, Italian, Portuguese and Spanish

## Supported units

| Unit | Reading | Control |
| --- | :---: | :---: |
| Ecodan air-to-water heat pump (FTC controller) | ✅ | ✅ |
| Air-to-air air conditioner | ✅ | ✅ |

| Wi-Fi adapter | Support |
| --- | --- |
| MAC-5xxIF-E family | ✅ Supported, except the MAC-597 |
| MAC-597IF-E, MAC-597IFB-E | ❌ Not supported. Owners report that it has no open TCP port, so there is no local API to talk to ([#5](https://github.com/itsjustdeepred/melocal/issues/5)) |

## Installation

You need Home Assistant 2025.2.0 or later. Home Assistant must reach the adapters on **TCP port 80**: if they are on a separate VLAN, allow that traffic in your firewall.

### With HACS

1. In HACS, open the three dots in the top right corner and choose **Custom repositories**
2. Add `https://github.com/itsjustdeepred/melocal` with the category **Integration**
3. Find **MELocal** in the list and click **Download**
4. Restart Home Assistant

### By hand

1. Copy the folder `custom_components/melocal` of this repository into the `custom_components` folder of Home Assistant
2. Restart Home Assistant

## Setup

[![Add MELocal to your Home Assistant.][add-integration-badge]][add-integration]

Or go to **Settings → Devices & services → Add integration** and search for **MELocal**. Then choose one:

- **Scan the network**: the networks Home Assistant is on are already filled in. Add others in CIDR form, separated by commas (for example `10.0.20.0/24`), up to 4096 addresses in total. Pick the unit to add now; the others wait under *Discovered*.
- **Enter an IP address**: type the adapter's address. If the unit is already configured, its stored address is updated instead.

The units are read every 30 seconds. To change it (10 seconds at least), open the MELocal entry and click **Configure**.

## Entities

### Ecodan heat pump

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/ecodan-dark.svg">
  <img src="docs/images/ecodan-light.svg" alt="The water circuit of an Ecodan with its readings: outside, flow, return and hot water tank temperatures, flow rate, compressor frequency, electrical and thermal power, and zone 1." width="100%">
</picture>

<p align="center"><sub>Example values.</sub></p>

| Platform | Entities |
| -------- | -------- |
| `water_heater` | Hot water: target temperature, Normal / Eco mode, holiday mode as away mode |
| `climate` | Zone 1: heat / cool, room or flow target temperature |
| `select` | Zone 1 control: room temperature, flow temperature, compensation curve |
| `switch` | Forced hot water, system power |
| `sensor` | Outside, flow, return, zone, hot water tank, boiler, mixing tank and refrigerant temperatures; targets; operation and zone modes; compressor frequency; flow rate; energy consumed (total); last-day consumed / delivered energy and COP / EER; **estimated electrical power**; **calculated thermal power**; fault code; controller clock and clock offset |
| `binary_sensor` | Power, compressor, defrost, booster and immersion heaters, water pumps, 3-way valves, thermostat inputs, forced hot water, holiday, prohibit flags, clock out of sync |

Zone 2 entities are created only when the controller's DIP switches report two zones.

**Estimated electrical power**: the Ecodan only reports a cumulative counter in 0.1 kWh steps, so electrical power is the average between steps (a moving average, not an instantaneous reading). **Thermal power** is calculated from flow rate × ΔT.

### Air conditioner

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/air-conditioner-dark.svg">
  <img src="docs/images/air-conditioner-light.svg" alt="An air conditioner with its readings: room and target temperature, mode, instantaneous power, compressor frequency and fan speed." width="100%">
</picture>

<p align="center"><sub>Example values.</sub></p>

| Platform | Entities |
| -------- | -------- |
| `climate` | Power, mode (auto / heat / cool / dry / fan), target temperature, fan speed, vertical and horizontal vanes |
| `sensor` | Room and target temperature, **instantaneous power (W)**, energy consumed (total), compressor frequency, operating hours, mode, fan, vanes, error code |
| `binary_sensor` | Power, operating, power saving, i-See sensor |

### How commands work

Every Ecodan command repeats the unit's current values and flags only the field being changed, so nothing else moves. After a command the entity updates immediately and the state is re-read a few seconds later.

Verified on real units: air conditioner power / mode / target temperature, Ecodan hot water target, Normal / Eco, forced hot water and zone 1 flow target. The remaining Ecodan commands (holiday, zone mode change, system power) follow the published protocol notes but have been tested less.

## Troubleshooting

### No adapter found

- Check that Home Assistant can reach the adapter on TCP port 80 (firewall / VLAN rules)
- Scan the network the adapter is on, not only the one Home Assistant is on
- Try adding the adapter by IP address
- Check the adapter model: the MAC-597 is [not supported](#supported-units)

### Entities unavailable

- The adapter's Wi-Fi signal may be weak; check the *Wi-Fi signal* diagnostic sensor
- Increase the polling interval in the options if the adapter is slow to answer

### Controller clock out of sync

The Ecodan controller clock cannot be set through the local API (no documented command exists). Set the date and time from the unit's main remote controller: Menu → Initial settings → Date/Time.

## Credits

MELocal stands on the reverse-engineering work of the open-source community. Thank you to:

- **[gekkekoe/esphome-ecodan-hp](https://github.com/gekkekoe/esphome-ecodan-hp)** (GPL-3.0): Ecodan CN105 decoding and set commands; the Ecodan decoder is a Python port of its logic
- **[F1p/Mitsubishi-CN105-Protocol-Decode](https://github.com/F1p/Mitsubishi-CN105-Protocol-Decode)** and **[F1p/Mitsubishi-Ecodan-Bridge-CN105](https://github.com/F1p/Mitsubishi-Ecodan-Bridge-CN105)** (GPL-3.0): the CN105 protocol documentation for Ecodan and MELCloud traffic
- **[pymitsubishi/pymitsubishi](https://github.com/pymitsubishi/pymitsubishi)** (MIT): the MELCloud adapter's local `/smart` API, its encryption, air conditioner decoding and command packets, and the verified Ecodan setpoint packet
- **[SwiCago/HeatPump](https://github.com/SwiCago/HeatPump)** (GPL-3.0): the original CN105 air conditioner protocol reverse engineering

Reverse engineering for interoperability is permitted by Art. 6 of Directive 2009/24/EC. MELCloud and Ecodan are trademarks of Mitsubishi Electric Corporation.

## Support

Questions, faults and ideas are welcome in the [issues](https://github.com/itsjustdeepred/melocal/issues). Translations too: copy `custom_components/melocal/translations/en.json`, translate the texts and open a pull request.

## License

[GNU General Public License v3.0](LICENSE). MELocal is an independent interoperability project, not affiliated with or endorsed by Mitsubishi Electric.

[releases-shield]: https://img.shields.io/github/release/itsjustdeepred/melocal.svg
[releases]: https://github.com/itsjustdeepred/melocal/releases
[license-shield]: https://img.shields.io/github/license/itsjustdeepred/melocal.svg?cacheSeconds=3600
[license]: https://github.com/itsjustdeepred/melocal/blob/main/LICENSE
[hacs-shield]: https://img.shields.io/badge/HACS-Custom-orange.svg
[hacs]: https://hacs.xyz
[add-integration-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
[add-integration]: https://my.home-assistant.io/redirect/config_flow_start/?domain=melocal
[ha-shield]: https://img.shields.io/badge/Home%20Assistant-2025.2%2B-41BDF5.svg
[ha]: https://www.home-assistant.io
