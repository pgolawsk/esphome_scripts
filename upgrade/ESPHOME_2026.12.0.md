# ESPHome 2026.12.0 — Upgrade Impact for esphome_scripts

Covers changes from **2026.11.3** to **2026.12.2** (2026.12.0 plus patch releases 2026.12.1, 2026.12.2 of 2026-12-20).

> **Installed version:** 2026.12.2 in `.venv` on pMacM1e since 2026-12-23 (was 2026.8.2 there). The other Mac was not checked. **Flashed so far: esp12f-11, -15, -21, -25 (2026-12-23).**
> **Sources:** changelog source in `esphome/esphome-docs` (`src/content/docs/changelog/2026.12.0.mdx`), GitHub release notes for 12.1 and 12.2, and the descriptions of PRs #22127, #23400, #23444, #21892, #22994.
> **Verification level:** the "Breaking Changes" list was read in full and checked against the repo with grep, `esphome config` and `esphome compile`. "All changes" (about 1000 entries) was filtered by the components this repo uses, titles only. Nothing was tested on hardware at the time of the analysis.

---

## Read before the first flash

1. **ESP32: going back to 2026.11 or older resets small preferences** (#22127). Values up to 8 bytes (switch and select restore states, cover position, `globals` with `restore_value`) are rewritten in a new format as they change. Upgrading keeps them; a downgrade resets the converted ones to defaults. Wi-Fi credentials survive. This matters most for `esp32-06`, which fell back to the old image twice (brownout, KI-2); `esp32-39` showed the same signature on 2026.8.2.
2. **Home Assistant must be 2026.9.0 or newer** (#23400). With an older one, all entities of a flashed device are recreated and helpers built on them are deleted. House: Loki shows HA 2026.12.2 / 2026.12.3 in the last 7 days, fine. Flat: HA 2026.12.2 per the 2026-12-14 note in `ESPHOME_2026.11.0.md`, fine.
3. **ESP32 framework jump** (#22902): ESP-IDF 5.5.6 → **6.1.1**, Arduino 3.3.12 → **4.0.0** through `framework_version: recommended`. The largest risk of this release for ESP32; the rigs must gate it.

## Breaking Changes

| Change | Affects | Action |
|--------|---------|--------|
| Preferences format, downgrade resets (#22127) | all ESP32 | see above |
| Entity keys hashed from the raw name (#23400) | all devices, through HA | see above |
| ESP-IDF minimum 5.4.3 (#23520, #23529, #23545) | none, all use `recommended` | none |
| MQTT messages passed as `StringRef` (#23444) | `on_message` in `mqtt_with_rtttl.yaml`, `value_mqtt_subscribe.yaml`, `text_mqtt_subscribe.yaml` | none, YAML `x` stays `std::string`; compiles |
| `api` client triggers pass `StringRef` (#21892) | `on_client_connected` in `includes/api_services__water.yaml` (Pump, and the `0_DEV/esp32-30_water_totals_test.yaml` test) and `i2s/set_i2s_voice_assistant*.yaml` (`0_DEV/esp32s3_dev.yaml`); none reads the client info | none |
| WPA3 SAE-PK off by default (#22994) | ESP32 | none |
| Brainpool / secp256k1 TLS curves off (#22993) | none | none |
| `epaper_spi` Sticky models merged (#23693) | not our models (`weact-2.9in-3c`) | none |
| `cover: on_open`, `light: addressable_set` 0-255 lambdas, `hm3301` aqi, `combination` spelling, `remote_base` Toto and others | not used (grep) | none |

## Worth a look later

- `api: on_client_synced` (#21892): fires when HA is really ready. Better fit than `on_client_connected` for the Pump totals restore, once the Pump leaves 2026.5.3.
- `wifi_info` channel sensor (#22142): could replace the custom `sensors/wifi_channel.yaml`.
- `ota` prints a warning that `password` wastes flash and RAM and recommends `encryption` (already on 2026.11.3).
- Merge-key warnings (`Key '...' was dropped while processing a '<<' merge`) come from our override-by-order pattern: 56 across all configs, same count as on 2026.11.3. Harmless.

## Wi-Fi security, key rotation, waveshare_epaper (checked in the 2026.12.2 source, 2026-12-23)

- **WPA3 compatible mode is off since 2026.12.1** (#24421). ESP-IDF 6 turned it on in 2026.12.0, and such a build cannot join an OpenWrt AP that sends only an RSNE Override 2 element. Off restores the 2026.11 behaviour: WPA2, WPA3 and mixed networks work as before. Our generated `sdkconfig` has it off (checked on esp32-06, -07, -36). `min_auth_mode: WPA2` is the lowest accepted mode, so WPA3 stays allowed; no config change. **Do not flash an ESP32 with 2026.12.0.** ESP8266 is not affected (no WPA3). Not tested on hardware.
- **`esphome rotate-key` does not fit our setup.** It rotates the key of an `ota: encryption:` block; ours has `password:` only, and the command refuses a config without that block. The key planned for rotation is `api_key` (`api: encryption:`). ESPHome uses one key per device for both, so it is the same kind of key, but the command also refuses a secret shared with other configs, and all our devices share `api_key`. The rotation is therefore by hand: change the secret, flash each device, enter the new key in Home Assistant for each.
  - OTA still works across the change: the upload tries the new `api_key`, the device rejects it, and ESPHome retries in plaintext with `ota_password`. This fallback is removed in **2027.3.0**, so rotate before that, or add `ota: encryption:` with `old_key:` first. Read in the source, not tested.
  - Order: a device flashed before the rotation needs a second flash. Rotate before flashing the remaining devices, or do it as a separate pass after the rollout. Pawelo decides.
- **`waveshare_epaper` is removed in 2027.5.0.** PROD does not use it. Active users: `0_DEV/esp32_display_weact.yaml` and `0_DEV/esp32_display_ttgo.yml` (not compiled); `esp32_dev_display.yaml` moved to `deprecated/` (BACKLOG #91). `examples/esp32c3_dev__no_mqtt.yaml` only sets its log level. The rest are comments.
- **Other 12.1 / 12.2 notes:** `esp32_camera_web_server` stops other sites from reading the stream (#24431, breaking; only `0_DEV/esp32_cam.yaml`); `remote_transmitter` timing fix on ESP8266 (#24500); BLE memory on Arduino 4 (#24451, not used). Nothing for the PROD devices to change.

## Positive Fixes

- ESP8266 and MQTT: each queued message needs one allocation instead of 3-4, and a burst is capped at 31 messages (#23444). Helps Office.
- `sht3xd` waits for the soft reset before measuring (#23298); `esp8266` `delay()` waits the full time (#23382); several Wi-Fi reconnect fixes (#23698-#23701).

## Checks done on 2026-12-23

- `esphome config`: 37 of 38 device files pass. The Pump does not: `esphome-overrides/` is not populated on pMacM1e, and the device stays on 2026.5.3 anyway.
- `esphome compile`: 2026.12.2, all 11 PROD configs except the Pump pass, before and after the move to `includes/set_diagnostics*.yaml`; so do `0_DEV/esp12f_dev.yaml` and `0_DEV/esp32_dev.yaml`. Sizes are in `MEMORY_LOG.md`. On hardware so far: esp12f-11, -15, -21, -25 (2026-12-23).
- `esphome-overrides/refresh.sh` **not run**: only the pinned Pump and `tests/test_nvm_fram_i2c.yaml` use the override, and the script expects Python 3.14 while this `.venv` has 3.13.

## Devices to Reflash

Rigs first, simple before complex. Every flash needs Pawelo's OK.

**ESP8266 pace (Pawelo, 2026-12-23): one device at a time, then at least one day of watching `/metrics` in Prometheus before the next.** Office (-10) goes last: it has the most sensors and controls the light. The upgrade itself was planned with unchanged entities (essentials set; -15 already runs the full one). -10 stays on essentials and gains only WiFi Channel: expect 2 more rows in `scrape_samples_scraped` than the baseline. The full diagnostics set is a separate, later step per device, again with a day of watching (exception by Pawelo: -11, -21 and -25 got both at once, the same evening). Before each flash check that `secrets.yaml` on the build Mac is current (`mqtt_ip` is `mqtt`): it is not in git, and an old one still compiles, but the device loses MQTT. Note the baseline; afterwards compare over the day:

- `up{instance=~"<device>.*"}`: no new failed scrapes
- `scrape_samples_scraped{instance=~"<device>.*"}`: constant; a lower number means the response was cut off
- `esphome_sensor_value{id=~"<device>_heap_.*"}`: heap free and max block, including the short dips

| Priority | Device | Platform | Reason / what to verify |
|----------|--------|----------|--------------------------|
| 0 | ESP8266 rig | ESP8266 | `esp12f-29` is `esp12f-26f` for now (flat): a free rig is needed, or a documented skip |
| 0 | esp32-30 rig | ESP32 | First boot on ESP-IDF 6.1.1 |
| 1 | esp12f-15 Upstairs | ESP8266 | **Flashed 2026-12-23 19:24**, no ESP8266 rig before it (documented skip). Watch until at least 2026-12-24 19:30 |
| 2 | esp12f-21, esp12f-25 | ESP8266 | **Flashed 2026-12-23** (19:30 and 19:41) together with the full diagnostics set, both the same evening at Pawelo's request. 10 minutes each: 40 of 40 `/metrics` responses complete. Watch until at least 2026-12-24 20:00 (`scrape_samples_scraped` 27 and 32), before esp12f-10. WiFi Channel comes with their next flash (also -15): bump `version:` then |
| 2 | esp12f-11 | ESP8266 | **Flashed 2026-12-23 20:11** with the full diagnostics set incl. WiFi Channel, at Pawelo's request. 10 minutes with the web UI open: 40 of 40 `/metrics` responses complete. Watch until at least 2026-12-24 20:30 (`scrape_samples_scraped` 35). Doorbell and gate still to be checked on site |
| 3 | esp12f-10 Office | ESP8266 | Last of the ESP8266, after a clean day on the other four: heap, complete `/metrics`, light control |
| 4 | esp32-07 Sewage | ESP32-C3 | RS485 decoding |
| 5 | esp32-36 Garage_Gate | ESP32-C3 (Arduino 4.0.0) | Gate relay, on site |
| 6 | esp32-14 Salon | ESP32-S3 | IR remotes and audio, on site |
| 7 | esp32-05, esp32-06 | ESP32 | Last. -06 has the brownout fallback history (KI-2): a fallback now also means the preferences reset |
| — | esp32-39 Attic | ESP32 | On the bench, needs repair first |
| — | esp32-35 Pump_Garage | ESP32 | **Stay on 2026.5.3** |
