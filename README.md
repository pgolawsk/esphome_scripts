# esphome_scripts

My configuration scripts for esp and similar devices within my home network, including multiple sensors, switches.

This repository contains YAML scripts for configuration of ESP devices (includes esp8266, esp32, bk7231n).

For inventory of components and particular configurations see [Inventory.md](Inventory.md).

Author: Pawel Golawski, <pawel.golawski@2com.pl>

## Features

- This is modular repository, which means that sensors, manipulators, ... are embedded into particular device script via `!include <file>` statements. Usually those are single line includes.
- Those includes may define or override variables, which make particular configuration. For example for `i2c.yaml` variables given define GPIO pins (SDA, SCL) which are serve as I2C interface.
- Always available components:
  - Wifi
  - OTA (Over The Air) updates
  - MQTT publish sensor values, like `esp-xx/temperature`
  - Additional MQTT topic for sensors with friendly structure, like `home/office/temperature`
  - Logger via MQTT
  - Prometheus, exposing `/metrics` web interface endpoint
  - HomeAssistant API
  - Web server
  - Time (via SNTP)
  - Logger with `I` (`INFO`) level via API, web, MQTT
  - No USB logs output by default (as most devices are not connected to any USB)
- Optional components:
  - Sun (to provide elevation, azimuth and sunrise sunset times)
  - RTTTL - to play RTTTL melody via passive buzzer; melody can be received via MQTT (`esp-xx/play_rtttl` topic)
  - Logger LEVEL + USB output
  - Other WiFi networks credentials
  - API services

## Script names

Script filenames reflect what sensors, switches and manipulators are included in particular one. The naming convention is `board_MMmm_SSss__PP.yaml`, where:

- `board` is the type of ESP board/device, like `esp12f` or `esp32c3`, ...
- `MM` are the MEASURES provided, like temperature, humidity, ...
- `mm` are the manipulators used, like diode, rtttl, ...
- `SS` are the SENSORS used, like SHT30, BH1750, ...
- `ss` are the switches used, like buzzer, AVT5713 board, ...
- `PP` is PURPOSE of the device, like fan or gate;

> Info: Scripts which ends `_dev` do contain many sensors/includes - if you need any other configuration you can see there how to build it with `!include <file>` statements.

For example: `esp12f_THIb_STr.yaml` script is for:

- board:
  - `esp12f` - ESP12-F board
- measures:
  - `T` - Temperature
  - `H` - Humidity
  - `I` - Illuminance
- manipulators:
  - `b` - buzzer
- sensors:
  - `S` - SHT30 - temperature and humidity
  - `T` - TCS3472 - illuminance and temperature color
- switches:
  - `r` - RTTTL

## All available configurations for scrips

### Measures (`MM`)

All available measures

- `T` - Temperature
- `H` - Humidity
- `P` - Pressure
- `G` - Gas Resistance
- `I` - Illuminance
- `U` - UV
- `C` - CO2 (Carbon Dioxide)
- `E` - eCO2 (Equivalent Carbon Dioxide)
- `D` - Distance
- `O` - TVOC (Total Volatile Organic Compounds)
- `W` - Water Meter
- `P` - Presence (human)
- `R` - Current (DC)
- `V` - Voltage (DC)
- `W` - Power (DC)
- `M` - Motion
- `A` - Gestures
- `B` - RGB Color

### Manipulators (`mm`)

All available manipulators

- `1r` - Single Switch/Relay
- `2l` - Double Light Switch
- `b` - Buzzer
- `d` - Diode
- `i` - IR Transmitter
- `s` - Switch

### Sensors (`SS`)

All available sensors

- `A` - **APDS9660** - Illuminance, Color(s), Gesture and Motion
- `B` - **BH1750** - Illuminance
- `C` - **SCD40** - CO2, Temperature, Humidity
- `D` - **DS18B20** (Dallas) - Temperature
- `E` - **INA226** - DC Current, Power, Voltage
- `F` - **INA3221** - 3-channel DC Current, Power, Voltage
- `G` - **BME680** - Temperature, Humidity, Pressure, Gas Resistance
- `H` - **AHTx21** - Temperature and Humidity
- `I` - (generic) IR Receiver
- `L` - **LD2410** - Radar sensor 24GHz
- `M` - **INMP441** - I2S microphone
- `N` - **ENS160** - TVOC and eCO2
- `O` - **SGP30** - TVOC and eCO2
- `P` - **BME280** - Temperature, Humidity, Pressure
- `S` - **SHTx30** - Temperature and Humidity
- `T` - **TCS3472** - Illuminance and Color(s)
- `U` - **LTR390** - UV and Illuminance
- `V` - **VL53L0x** - Distance (laser)
- `W` - **HC-SR04** - Distance (acoustic)
- `Y` - **YF-B10 G1** - Water Pulse sensor

### Switches (`ss`)

All available switches boards

- `a` - **AVT5713** - Double Light Switch Board
- `x` - Single Relay Board (generic from Aliexpress)
- `b` - **9032A/9025A** - Active Buzzer 9mm diameter x 3.2/2.5mm height
- `r` - **9032/9025** - Passive Buzzer 9mm diameter x 3.2/2.5mm height
- `i` - IR Transmitter (Open-Smart)
- `m` - **Max98357** - I2S mono amplifier

### Purpose (`PP`)

All available purposes. Those are changing the names of the manipulators to reflect their particular purpose.

- `F` - Fan
- `G` - Gate

## Usage

### Requirements

You need to have

- `python3` installed, in minimum version `3.10`
- `esphome` command installed, in minimum version `2023.02`.

### Installation

Short instruction:

- To install please use following: `pip3 install esphome`
- To install upgrade use following: `pip3 install -U esphome`
- Full upgrade procedure (impact analysis, compile sweep, reflash order): see `upgrade/SOP_upgrade.md`
- Font files (TTF) need to be downloaded separately (see below)

To see full installation procedure please follow `esp_setup.sh` file and run specific commands. DO NOT RUN this script at once. The file includes:

- MQTT configuration, especially ACL
- Prometheus configuration
  - Example Grafana dashboard to display data from Prometheus is in `Home Sensors-Grafana4Prometheus_dashboard.json` file
- `esphome` commands to flash specific configurations

### Font files

TTF font files are not stored in the repository (excluded via `.gitignore` due to licensing). After cloning the repository, download them using:

```bash
./install_fonts.sh
```

This script reads `fonts/requirements.txt` and downloads all required fonts:

- `Roboto-Medium.ttf` - Roboto Medium
- `Roboto-Light.ttf` - Roboto Light
- `materialdesignicons-webfont.ttf` - Material Design Icons

To check which fonts are missing:

```bash
./install_fonts.sh --check
```

### Example ESP device flashing command

Before running it please:

- Copy `secrets_example.yaml` script into `secrets.yaml` and modify values for secret variables, like WiFi password
- Review the script actions. See `0_DEV/esp12_dev.yaml` as example as it contains almost all available configurations with `!include <file>` files parameters. For full list of include file parameters please see inside specific include file.

#### Sample command

```bash
esphome run 2_PROD/esp12f-10_Office.yaml
```

Each PROD device YAML declares its own substitution defaults (`devicename`, `room`, `mqtt_room`, etc.), so no `-s` flags are needed for the common case. Directory-scoped aliases in `.dir_aliases` (loaded automatically by zsh when you enter the repo) make this even shorter — `esp10` is equivalent to the command above. See `AGENTS.md` → "Device Aliases" for the full alias table.

To trigger an OTA update on a specific IP rather than the hostname `<devicename>.lan`, append `--device 192.168.x.x` at the end.

##### Ad-hoc substitution overrides

Use `-s key value` only when you need to deviate from the device file's defaults for one run (e.g. faster sensor cadence for debugging):

```bash
esphome -s updates 5s run 2_PROD/esp12f-10_Office.yaml
```

Available substitution keys (see device YAML for the actual default values):

- `devicename` - the device hostname (matches `<devicename>.lan`)
- `updates` - sensor update interval
- `room` - friendly room name
- `mqtt_location` - MQTT location prefix
- `mqtt_room` - MQTT room name

Dual-room devices additionally expose `room2`, `mqtt_location2`, `mqtt_room2` for the secondary area.

### Substitution or `vars:`?

Includes read both with the same `${name}` syntax; what differs is where the value is set:

- **Substitution** (device file, `substitutions:`) - one value for the whole device, read by many includes or changed with `-s`: `devicename`, `room`, `mqtt_room`, `updates`, `framework_type`, `fast_connect`
- **`vars:`** (on the `!include`) - a value for that one instance: `ix`, `gpio`, `bus_id`, `address`, `inverted`, `restore`
- Optional in either case: give it a default in the include, `${name | default(...)}`, so callers can leave it out. Pass booleans unquoted (`restore: false`)

### I2C addresses used in this repo

| Address | Device | Include |
| --- | --- | --- |
| `0x20` | PCF857x expander | `interfaces/i2c_pcf857x.yaml` |
| `0x23` | BH1750 | `sensors/lux_bh1750.yaml` |
| `0x27` | PCF8574 LCD | inline in `0_DEV/esp32_display_pcf8574.yaml` |
| `0x29` | TCS3472, VL53L0X | `sensors/lux_color_tcs3472.yaml`, `sensors/lux_tcs3472.yaml`, `sensors/distance_vl53l0x.yaml` |
| `0x38` | AHT2x | `sensors/temp_hum_aht2x.yaml` |
| `0x39` | APDS9960 | `interfaces/i2c_apds9960.yaml` |
| `0x40` | INA226, INA3221 | `sensors/current_power_voltage_ina226.yaml`, `sensors/current_power_voltage_ina3221.yaml` |
| `0x44` (`0x45`) | SHT3x | `sensors/temp_hum_sht3x.yaml` |
| `0x44` | SHT4x | `sensors/temp_hum_sht4x.yaml` |
| `0x50` | FRAM MB85RC256 | `interfaces/nvm_fram_i2c__water_pump.yaml` |
| `0x53` | LTR390, ENS160 | `sensors/lux_uv_ltr390.yaml`, `sensors/tvoc_eco2_ens160.yaml` |
| `0x58` | SGP30 | `sensors/tvoc_eco2_sgp30.yaml` |
| `0x62` | SCD40 | `sensors/temp_hum_co2_scd40.yaml` |
| `0x76` (`0x77`) | BME280 | `sensors/temp_hum_press_bme280.yaml` |
| `0x77` | BME680 / BME68x | `sensors/temp_hum_press_gas_bme680.yaml`, `interfaces/i2c_bme68x_bsec2.yaml` |

Devices sharing an address cannot sit on the same bus unless one of them can be moved to another address.

## Repo description

For the operational map (per-file update triggers, ECHO satellite relationships, full directory inventory) see [STRUCTURE.md](STRUCTURE.md). The summary below covers the directory layout only.

### Device script folders

Those are primary folders to look for full device configurations.

- `0_DEV` - folder contain development scripts (`esp*.yaml`) which are working but there is no physical device using them
- `1_UAT` - folder contain scripts for devices not yet deployed on production
- `2_PROD` - folder contain scripts for devices which are deployed on production

### Folders

Remaining folder contain partial YAML configurations for single elements or sets which are used by above **Device script folders**.

- `buttons` - list of buttons intended to include them under `button:` section;
  - folder contains also `set_of_...` files which contain multiple buttons (like for IR remote controls), but those should be included in `packages:` section
- `covers` - cover component YAML blocks, loaded via `!include` under `cover:` section
- `custom_components` - local experimental modifications to ESPHome components without upstream PRs; not used in PROD
- `deprecated` - retired configs that are **no longer functional** and superseded by modular scripts; kept for historical reference only
- `docs` - component and feature documentation for components Pawelo submits PRs for
- `examples` - example configurations, how to use set of scripts
- `fans` - list of switches intended to include them under `fan:` section
- `fonts` - list of fonts to draw on displays intended to include them under `font:` section
- `i2s` - scripts for i2s sound devices (mic, speaker, ...)
- `includes` - basic scripts for ESP boards, wifi, mqtt, ota, ...
  - `board_...` scripts may contain wiring instructions - please READ those
  - `set_diagnostics.yaml` - diagnostic sensors and restart buttons, the full and default set, used by most `2_PROD` devices, included once under `packages:`; `set_diagnostics_essentials.yaml` is the smaller set for boards short of RAM, used by esp12f-10 (no uptime, boot time, Wi-Fi details, Wi-Fi strength, Wi-Fi channel)
- `interfaces` - interface configs (`i2c`, `uart`, `dallas`, display pages), loaded via `!include`
- `lights` - list of switches intended to include them under `light:` section
- `outputs` - list of outputs intended to include them under `output:` section
- `pinouts` - pinout images, wiring schematics, connection diagrams, and board photos - reference material for hardware assembly and troubleshooting
- `scripts` - ESPHome automation scripts as YAML, loaded via `!include`
- `selects` - select component YAML blocks, loaded via `!include` under `select:` section
- `sensors` - list of sensors intended to include them under:
  - `binary_senor:` section, those with filenames starting as `binary_`
  - `text_senor:` section, those with filenames starting as `text_`
  - `sensor:` section, all remaining files
- `switches` - list of switches intended to include them under `switch:` section
- `temp` - temporary working files (gitignored)
- `tests` - active test configs for Pawelo's own ESPHome PRs
