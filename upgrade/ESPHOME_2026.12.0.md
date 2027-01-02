# ESPHome 2026.12.0 — Upgrade Impact for esphome_scripts

Covers changes from **2026.11.3** to **2026.12.2** (2026.12.0 plus patch releases 2026.12.1, 2026.12.2 of 2026-12-20; 2026.12.3 of 2026-12-29, see the note below).

> **2026.12.3 (added 2027-01-02):** installed in `.venv` on pMacM5 only; flashed so far only to esp32-39f. Fixes, no breaking change in the release notes. Relevant here: ESP8266 crash when the fallback AP is turned off (#24860), ESP8266 UART TX idle level at boot (#24643), roaming compares with the stronger reading (#24709). In `esphome-overrides/` both `.upstream` snapshots differ from the installed headers; `refresh.sh` was not run (Pump stays on its own 2026.5.3 checkout).

> **Installed version:** 2026.12.2 in `.venv` on pMacM1e since 2026-12-23 (was 2026.8.2 there). pMacM5 has it too (checked 2026-12-28). **Flashed so far: esp12f-11, -15, -21, -25 (2026-12-23), esp12f-10 (2026-12-28); esp32-05, -06, -07, -14, -36 and the flat devices esp32-30, -32, -36f, esp12f-26f (2026-12-28).**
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
  - OTA still works across the change: the upload tries the new `api_key`, the device rejects it, and ESPHome retries in plaintext with `ota_password`. This fallback is removed in **2027.3.0**, so rotate before that, or add `ota: encryption:` with `old_key:` first. Confirmed on hardware 2026-12-28 (esp12f-15, -10).
  - Order: a device flashed before the rotation needs a second flash. Decided 2026-12-28: rotation started, see "api_key rotation, started 2026-12-28" below. -11, -21 and -25 were flashed before it and need a second flash.
- **`waveshare_epaper` is removed in 2027.5.0.** PROD does not use it. Active users: `0_DEV/esp32_display_weact.yaml` and `0_DEV/esp32_display_ttgo.yml` (not compiled); `esp32_dev_display.yaml` moved to `deprecated/` (BACKLOG #91). `examples/esp32c3_dev__no_mqtt.yaml` only sets its log level. The rest are comments.
- **Other 12.1 / 12.2 notes:** `esp32_camera_web_server` stops other sites from reading the stream (#24431, breaking; only `0_DEV/esp32_cam.yaml`); `remote_transmitter` timing fix on ESP8266 (#24500); BLE memory on Arduino 4 (#24451, not used). Nothing for the PROD devices to change.

## Positive Fixes

- ESP8266 and MQTT: each queued message needs one allocation instead of 3-4, and a burst is capped at 31 messages (#23444). Helps Office.
- `sht3xd` waits for the soft reset before measuring (#23298); `esp8266` `delay()` waits the full time (#23382); several Wi-Fi reconnect fixes (#23698-#23701).

## Checks done on 2026-12-23

- `esphome config`: 37 of 38 device files pass. The Pump does not: `esphome-overrides/` is not populated on pMacM1e, and the device stays on 2026.5.3 anyway.
- `esphome compile`: 2026.12.2, all 11 PROD configs except the Pump pass, before and after the move to `includes/set_diagnostics*.yaml`; so do `0_DEV/esp12f_dev.yaml` and `0_DEV/esp32_dev.yaml`. Sizes are in `MEMORY_LOG.md`. On hardware: see "Flashed so far" at the top.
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
| 0 | esp32-30 rig | ESP32 | **Flashed 2026-12-28 18:16**, again 18:21 with the full diagnostics package. First boot on ESP-IDF 6.1.1 is clean; covers the classic ESP32 only. C3 was tried on esp32-32 (below) |
| 0 | esp32-36f Salon, esp12f-26f Bedroom (flat) | ESP32-C6, ESP8266 | **Flashed 2026-12-28 18:22 and 18:24**, one after the other at Pawelo's request. Details below |
| 1 | esp12f-15 Upstairs | ESP8266 | **Flashed 2026-12-23 19:24**, no ESP8266 rig before it (documented skip). Watch until at least 2026-12-24 19:30. **Day check 2026-12-25: clean.** Reflashed 2026-12-28 17:34 with the rotated `api_key` and WiFi Channel (24 series) |
| 2 | esp12f-21, esp12f-25 | ESP8266 | **Flashed 2026-12-23** (19:30 and 19:41) together with the full diagnostics set, both the same evening at Pawelo's request. 10 minutes each: 40 of 40 `/metrics` responses complete. Watch until at least 2026-12-24 20:00 (`scrape_samples_scraped` 27 and 32), before esp12f-10. **Day check 2026-12-25: -21 clean; -25 clean against its own baseline, see below**. WiFi Channel comes with their next flash: bump `version:` then |
| 2 | esp12f-11 | ESP8266 | **Flashed 2026-12-23 20:11** with the full diagnostics set incl. WiFi Channel, at Pawelo's request. 10 minutes with the web UI open: 40 of 40 `/metrics` responses complete. Watch until at least 2026-12-24 20:30 (`scrape_samples_scraped` 35). **Day check 2026-12-25: clean.** Doorbell and gate still to be checked on site |
| 3 | esp12f-10 Office | ESP8266 | **Flashed 2026-12-28 17:37** (essentials set + WiFi Channel, rotated `api_key`). 10 minutes: 40 of 40 `/metrics` responses complete, 34 series. LED control from HA works. **Day check 2026-12-29: clean**, see below; lamp and wall switch not confirmed yet |
| 4 | esp32-07 Sewage | ESP32-C3 | **Flashed 2026-12-28 18:39.** Clean boot; Haba frames decoded, 0 CRC errors, controller alive, same series as before. Reflashed 20:00 (hash 0xebf571a7): Haba Pump Minutes replaces Haba Float 2005; and 20:06 (hash 0xc9a885fe): Reg 2002 off `/metrics`. **Day check 2026-12-29: clean**, see below, on the 20:06 build |
| 5 | esp32-36 Garage_Gate | ESP32-C3 (Arduino 4.0.0) | **Flashed 2026-12-28 18:51**, remotely at Pawelo's request, after the same framework booted on esp32-32 (18:49). Clean boot. The door stayed closed across the flash: HA recorder shows `binary_sensor.garage_main_door` off since 18:04:34 (read by Larry at 18:57). Do not judge it from the device: the web page shows `Garage open` as OFF also when HA has sent no value, and `Garage Door` stays at open (1) without a close command, because the cover has only an open endstop (same on 2026.11.3; Pawelo, 2026-12-28: leave it, Home Assistant has a separate closed sensor and shows the state correctly). Next visit: switch from Arduino to ESP-IDF like the other devices (Pawelo, 2026-12-28; not before). Gate relay to be tested on site; watch for further task-watchdog restarts; **day check 2026-12-29: watch**, see below |
| 6 | esp32-14 Salon | ESP32-S3 | **Flashed 2026-12-28 18:35**, first ESP32 PROD device and first S3 on this release (Pawelo's choice: nothing important depends on it). Clean boot; all sensors as before, WiFi Channel added (+1 value). HA connected with the new `api_key`. IR remotes and audio still to be checked on site; **day check 2026-12-29: clean**, see below |
| 7 | esp32-05 Shades | ESP32 | **Flashed 2026-12-28 18:41.** Clean boot; external sensors as before, WiFi Channel added. The internal chip temperature had no value for at least the first 4 minutes and was back (50.56 °C) by 18:54. ESPHome drops the raw reading 128, which equals 53.33 °C, as invalid; the warm chip probably sat at that value. BH1750 luxU was already failed before. ePaper to be checked on site; **day check 2026-12-29: watch**, see below |
| 8 | esp32-06 Gateway | ESP32 | **Flashed 2026-12-28 18:53**, remotely at Pawelo's request, TX power 10 dB as before (KI-2). Booted the new image at the first attempt, no brownout; gate stayed closed. Gate relay to be tested; **day check 2026-12-29: clean**, see below. A fallback to 2026.11 would reset the preferences |
| — | esp32-39 Attic | ESP32 | On the bench, needs repair first |
| — | esp32-35 Pump_Garage | ESP32 | **Stay on 2026.5.3** |

### ESP8266 day check (2026-12-25 07:15)

Prometheus raw samples (30 s scrape) from 3 minutes after each flash until 2026-12-25 07:15. Baseline: the same length ending 20 minutes before the flash.

| Device | Period | Failed scrapes after (before) | `scrape_samples_scraped` after | Heap free min / median after (before) | Max block min / median after (before) | Verdict |
|--------|--------|------|------|------|------|------|
| esp12f-15 | 35.8 h | 0 of 4295 (6 of 4296) | 22, constant | 30 824 / 33 944 B (15 448 / 33 096) | 23 944 / 27 016 B (8 808 / 23 736) | clean |
| esp12f-21 | 35.7 h | 0 of 4283 (0 of 4284) | 27, constant | 29 136 / 32 256 B (29 856 / 33 224) | 25 008 / 28 080 B (24 944 / 29 552) | clean |
| esp12f-25 | 35.5 h | 4 of 4261 (16 of 4262) | 32 in every answered scrape | 26 752 / 31 736 B (21 744 / 31 776) | 12 504 / 26 936 B (9 016 / 18 088) | clean against its baseline |
| esp12f-11 | 35.0 h | 0 of 4202 (0 of 4202) | 35, constant | 28 080 / 31 680 B (29 672 / 32 328) | 23 528 / 27 952 B (24 320 / 26 888) | clean |

- **-25:** all 4 failures are around 00:30 (3 on 12-24, 1 on 12-25): two hit the 10 s timeout, two failed after 8.6 s and 6.0 s. It failed 2–7 scrapes between 00:25 and 00:45 every night from 12-14 to 12-23, so this is not new; the cause is unknown. Outside that window: 0 failures since the flash, against 2–69 per day before. One difference: on 12-24 the max block stayed at 12 504 B from 00:31 to 01:02 (62 samples) and then went back to 26 936 B. Before the flash there were at most 7 samples below 15 kB in a day. It did not happen on 12-25.
- **Reboots:** no sign of any after the flashes. The reset reason stayed `Software/System restart` (a watchdog, exception or power-on reset would change it; another software restart would not). No `loop_time` spike (maximum 40 ms; a boot usually shows ~7 s, but the -25 flash itself was missed). No boot or MQTT reconnect lines in Loki; its newest ESP line is from 12-24 18:26, so the hours after that rest on Prometheus only. Uptime itself is not exported to Prometheus.
- **Baseline limits:** -15 was also reflashed on 12-22 18:18 (2026.11.3), inside its baseline. Lower heap on -21 and -11 includes the full diagnostics set, added in the same flash.
- **Warnings:** the `Socket operation failed` / `Remote closed at read magic` pairs on 12-24 14:08–14:25 also appear on -10, still on 2026.11.3, so they are not from this release.
- **esp12f-10:** the condition "a clean day on the other four" is met. Its own 35.8 h to 12-25 07:15 on 2026.11.3: 0 of 4295 failed, 32 samples constant (expect 34 after the flash), heap free min 27 792 B, max block min 23 752 B. Flashed 2026-12-28 17:37.

### esp12f-10 baseline before the flash (2026-12-28 17:12)

Measured on 2026.11.3, before the flash of 17:37. Prometheus, last 3 days (30 s scrape):

- `/metrics`: 0 of 8640 scrapes failed, `scrape_samples_scraped` 32, constant (expect 34 after the flash)
- Heap free min / median 29 472 / 32 440 B, max block min / median 25 288 / 26 824 B
- RSSI median −63 dBm, worst −70 dBm; reset reason `Power On`
- `office_light_top` off, `office_switch_top` 1
- 2026.12.2 build: RAM 37 968 B, flash 548 184 B (same as on 2026-12-23), image 552 336 B. The OTA area ends at 0x3FB000, so the running and the new image fit side by side with about 3 MB to spare.
- Way back: the 2026.11.3 build from commit `339a657` was rebuilt with the same RAM and flash figures as the flashed one (38 348 B / 557 780 B).

### api_key rotation, started 2026-12-28

`api_key` in `secrets.yaml` was replaced on the build Mac. Rotated on the device so far: **esp12f-15** (flashed 17:34; 24 series in `/metrics`, was 22, because WiFi Channel came along) and **esp12f-10** (flashed 17:37). HA is connected to both with the new key (`HA Connected` is on). Later the same evening: **esp32-05, -06, -07, -14, -36, -30, -32, -36f and esp12f-26f**. `HA Connected` is on for all of them except the rigs -30 and -32, which are not in HA. All other devices still run the old key until their next flash.

- The OTA fallback works on hardware: the device rejected the new key, the uploader retried in plaintext with `ota_password`, and the upload succeeded.
- Home Assistant is rejected until the new key is entered for that device.
- The other Mac needs the new `secrets.yaml` before it flashes anything, or it brings the old key back.

### Flat devices and ESP32 state before the PROD flashes (2026-12-28 18:12-18:36)

- **esp32-30** (rig, 2026.11.0 before), **esp32-36f** and **esp12f-26f** (2026.11.3 before) run 2026.12.2 over OTA. Each: Wi-Fi and MQTT up on the first attempt, `Boot seems successful`, no fallback. Watched for a few minutes only. All three have the rotated `api_key`; HA at the flat was rejected by the last two until the new key was entered there; both are connected since (the rig is not in HA).
- **esp32-32** (ESP32-C3 supermini plus, 2026.10.2 before) flashed 18:30, again 18:32 with the full diagnostics package: first C3 on 2026.12.2, clean boot both times. It runs the same Haba package as esp32-07, but no bus is connected, so RS485 decoding was not tested there. Since 18:49 it runs an Arduino 4.0.0 build of the same file (`-s framework_type arduino`), as a test before esp32-36. The 18:32 OTA used the new `api_key` directly, without the plaintext fallback.
- `0_DEV/esp32_dev.yaml`, `0_DEV/esp32c3_dev.yaml` and `0_DEV/esp32c3plus_dev.yaml` use `includes/set_diagnostics.yaml` now.
- **Compile:** esp32-05, -06, -07, -14, -36, -39 pass on 2026.12.2. Free space in the OTA partition: 28, 39, 36, 67, 34, 42 %.
- **Baseline on 2026.11.3, 3 days to 18:14** (failed of 8640 scrapes / heap free min): -05 0 / 190 628 B, -06 0 / 209 960 B, -07 0 / 162 084 B, -14 0 / 164 076 B, -36 49 / 133 912 B.
- **esp32-36 restarts on its own on 2026.11.3:** boots without a flash on 12-22 09:13 (two), 12-22 14:21 and 12-24 10:40; reset reason `task watchdog`, also seen from 12-15. Pattern (2026-12-28): before three of the four restarts looked at (12-15, 12-22 14:21, 12-24) `/metrics` took 2-10 s for minutes, and on 12-22 09:13 it timed out; usually it takes 0.14 s. RSSI was −79 to −88 dBm, free heap normal. So a weak Wi-Fi link is the likely trigger, not proven.

### Day check of the 2026-12-28 flashes (2026-12-29 16:50)

Read-only. Prometheus (30 s scrape) from 2 minutes after each flash until 2026-12-29 16:50, against the 3 days before the flash; Loki warnings and errors against the 7 days before, longer for the I2C and BME680 messages. Heap figures are from raw samples. **All windows are shorter than 24 h.** esp32-07 is counted from its last flash (20:06); its heap baseline ends before the 18:39 flash, its scrape and RSSI baseline runs to 19:56 and so includes the first 2026.12.2 build.

| Device | Period | Failed scrapes after (3 days before) | Heap free min / median after (before) | Max block median after (before) | RSSI median / worst after (before) | Verdict |
|--------|--------|------|------|------|------|------|
| esp12f-10 | 23.2 h | 0 of 2783 (0 of 8641) | 31 328 / 33 336 B (29 472 / 32 440) | 28 168 B (26 824) | −63 / −68 (−63 / −70) | clean |
| esp32-14 | 22.2 h | 0 of 2667 (0 of 8641) | 173 280 / 174 076 B (164 076 / 164 524) | 163 840 B (155 648) | −56 / −62 (−57 / −61) | clean |
| esp32-06 | 21.9 h | 0 of 2631 (0 of 8641) | 205 056 / 213 672 B (209 960 / 213 328) | 110 592 B (same) | −67 / −73 (−69 / −76) | clean |
| esp32-07 | 20.7 h | 0 of 2485 (1 of 8641, the 18:39 flash) | 160 384 / 169 772 B (162 084 / 165 244) | 114 688 B (same) | −57 / −68 (−56 / −61) | clean |
| esp32-05 | 22.1 h | 1 of 2655 (0 of 8641) | 191 040 / 199 376 B (190 628 / 195 548) | 110 592 B (same) | −76 / −81 (−75 / −79) | watch (I2C, not new) |
| esp32-36 | 22.0 h | 42 of 2635 = 1.6 % (44 of 8641 = 0.5 %) | 136 768 / 172 760 B (133 912 / 171 552) | 114 688 B (same) | −75 / −79 (−77 / −81) | watch (link) |

- **Version and reboots:** all six run 2026.12.2 with the config hash of their last flash, so no fallback (esp32-06 included). No boot lines in Loki after the flashes, reset reason unchanged. No downward heap trend on any device.
- **esp32-36:** scrapes fail in bursts, on 12-29 mostly 09:00-11:00 and 14:28-15:00, with `/metrics` at 4-10 s. MQTT reconnected at 15:13:20; `uptime_ms` 73 321 941 puts the boot at 18:51:21 on 12-28, so this was a reconnect, not a restart. The heap minimum (136 768 B at 15:13:10, one sample) falls on that reconnect; the one before the flash (133 912 B, 12-25 21:18:10) also falls on a reconnect. Onset is before this release: 0-1 failures a day until 12-18, then 3-24 on 12-19 to 12-21, 141 on 12-22, 23-67 on 12-23 to 12-25, 2-12 on 12-26 to 12-28. This is the pattern seen before earlier task-watchdog restarts; none since the flash, but those came days apart, so 22 h proves nothing. RSSI was about −76 dBm during the bursts, against −74…−75 in the failure-free night.
- **esp32-05, I2C bus_a:** 321 `I2C hardware timeout detected` errors between 2026-12-28 20:18:04 and 20:31:06, with LTR390 returning no data and BME680 values frozen for 14 minutes; SHT41 on bus_b kept updating. It recovered without a restart. Not new: same on 2026-11-16 and 2026-12-21, see `docs/board_experience.md`. BH1750 luxU is still failed, as before the flash. `Heater unstable` (BME680) 5 times between 21:35 and 23:00, none after; it also came 12 times on 12-17.
- **Warning not seen before on five of the six:** one `Closing stuck stream after ~20 s` each, 2026-12-29 00:01-00:09 (esp32-07 logged a similar `Closing stuck EventSource connection` 3 times on 2026.11.3). One web UI client that stopped reading would explain all six; which one is not known. No restart or lasting heap loss followed.
- **After the flash only:** API handshake errors until Home Assistant had the new `api_key`; none later.
- **Not checked:** gate relays, IR, audio, ePaper, lamp and wall switch (on site). Uptime is not exported to Prometheus.

### Five-day view of the other ESP8266 (2026-12-28 17:20)

Since each flash of 2026-12-23, about 118 h. Every answered scrape was complete on all four; no sign of a reboot.

| Device | Failed scrapes | Lowest max block | Note |
|--------|------|------|------|
| esp12f-21 | 0 of 14 135 | 25 008 B | clean |
| esp12f-11 | 1 of 14 053 | 23 528 B | clean |
| esp12f-15 | 11 of 14 147 | 10 216 B (12-27) | 10 of 11 failures between 00:00 and 01:00 on 12-26, 12-27 and 12-28; median max block fell from 27 016 to 21 032 B on 12-27. Reflashed 12-28, so the fragmentation starts from zero |
| esp12f-25 | 31 of 14 113 | 8 192 B (12-28) | 19 failures on 12-28 between 10:00 and 17:00; the rest mostly around 00:30. Within its range before the flash, but the improvement did not last |

Both weaker devices have the lowest RSSI (−71 and −77 dBm) and reconnected to MQTT around 00:32 on 12-27 (-15) and 12-28 (-25). A network event at that hour is a guess, not confirmed.
