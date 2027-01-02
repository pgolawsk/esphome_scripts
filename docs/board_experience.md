# Board / chip experience — what we measured or saw

Our own findings on ESP chips and boards, written when measured, next to the YAML and the commits.
Datasheet and changelog facts belong elsewhere (PKA chip guide); this file holds what happened on **our** boards.

Do not duplicate here:
- ESPHome-version bugs and workarounds → `upgrade/KNOWN_ISSUES.md`
- RAM / flash / heap per device and release → `upgrade/MEMORY_LOG.md`

## How to read and write entries

Every line carries one tag, so spec and experience can be told apart at a glance:

- `[OURS YYYY-MM-DD · ESPHome <ver> · <source>]` — measured or seen on our board. Valid only for that board, ESPHome version, AP and placement; it may go stale.
- `[SRC YYYY-MM-DD · ESPHome <ver> · <file>]` — read in the ESPHome source of that version (not measured).
- `[DOCS YYYY-MM-DD · <page>]` — read in docs, not checked in source or on a board.

`<source>` is a commit hash, a device log, or the agent/person who saw it (e.g. `GATE`, `Pawelo`).
A newer measurement that differs: strike the old line (`~~...~~ superseded YYYY-MM-DD, see below`) and add the new one under it. Never delete old lines silently.
No secrets, IPs or MACs; SSID and AP names are fine.

---

## ESP32-C5

### ESP32-C5 N4 super mini v1.0 — esp32-45f (`0_DEV/esp32c5_dev.yaml`, flat, IPEX external antenna)

**Wi-Fi bands**

- 2.4 GHz −53/−54 dBm vs 5 GHz −58…−60 dBm from the same AP (flint3, wlan06 BSSID confirmed by GATE), same antenna and placement → 5 GHz ~5–6 dB weaker here. `[OURS 2026-12-14 · ESPHome 2026.11.3 · 5219fd0, FLUX + GATE]`
- First 5 GHz connect (`band_mode: 5GHZ`): ch 48, joined ~11.6 s after boot; two "Unknown connection status 0" + adapter restart at boot, then OK. `[OURS 2026-12-14 · ESPHome 2026.11.3 · 5219fd0]`
- After `5GHZ` → `AUTO` (fast_connect still off, so a fresh scan) it joined 5 GHz again: ch 48, −57/−58 dBm, at 13.5 s, no connection-status errors. Note: 2.4 GHz had read a few dB stronger earlier, so AUTO did **not** obviously pick the strongest RSSI here — not explained yet. `[OURS 2026-12-14 · ESPHome 2026.11.3 · d21f8b0]`
- With `fast_connect: true` the board goes back to the remembered AP/channel (it had been on 2.4 GHz); moving it to 5 GHz was done with `fast_connect: false`. `[OURS 2026-12-14 · ESPHome 2026.11.3 · 5219fd0]`
- SENSORS on 5 GHz exists only at the flat: flint3 `iot5g`, channel 48 pinned (flint3 5 GHz allows ch 36–48 only, no DFS). With `band_mode: 5GHZ` and no 5 GHz SENSORS in range the board joins nothing (Recovery AP, revert over USB). `[OURS 2026-12-14 · AP config · GATE]`

**Wi-Fi band_mode — source facts (context for the lines above)**

- `band_mode` (`AUTO` / `2.4GHZ` / `5GHZ`) validates only on ESP32-C5; default when unset is `AUTO`; it is passed straight to `esp_wifi_set_band_mode()`. `[SRC 2026-12-15 · ESPHome 2026.11.3 · components/wifi/__init__.py, wifi_component.h, wifi_component_esp_idf.cpp]`
- In this version a saved fast_connect channel that the forced band does not allow (e.g. ch < 36 with `5GHZ`) is ignored with a warning, so `fast_connect: true` + a forced band should not pin the old band. Not tested on the board; with `AUTO` there is no such check. `[SRC 2026-12-15 · ESPHome 2026.11.3 · wifi_component.cpp]`
- How `AUTO` chooses between bands (by RSSI, no 5 GHz preference) is the ESP-IDF behaviour as read in the docs on 2026-12-14; not checked in IDF source. `[DOCS 2026-12-14 · esphome.io wifi + ESP-IDF Wi-Fi guide]`

**Board I/O**

- Blue on-board LED on GPIO23 is active low (`inverted: true`): it was lit with the light OFF before the fix. `[OURS 2026-12-15 · ESPHome 2026.11.3 · c15f182, Pawelo]`
- BOOT button on GPIO28 (strapping pin: read only after boot, do not hold at power-on). `[OURS 2026-12-14 · ESPHome 2026.11.3 · Pawelo]`

**Flash driver**

- Boot log asked for `flash_chip: generic`; with it the GD + BOYA vendor drivers drop out: IRAM −1 178 B, HP SRAM −1 457 B, no warning after OTA. `[OURS 2026-12-15 · ESPHome 2026.11.3 · f321528]`

## ESP32-C3

### ESP32-C3 super mini plus — esp32-07 (`2_PROD/esp32-07_Sewage.yaml`, sewage plant, mounted 2026-12-21)

- WS2812 RGB LED on GPIO8 (`esp32_rmt_led_strip`, `rmt_symbols: 48`) works and is controllable from the web UI. `[OURS 2026-12-15 · ESPHome 2026.11.3 · 5434955, Pawelo]`
- No separate blue user LED found on this board (Pawelo, by eye). Web sources disagree on the Plus revisions (blue LED sharing GPIO8 with the WS2812 data line vs none), so this holds for this board only. `[OURS 2026-12-15 · ESPHome 2026.11.3 · Pawelo]`
- Boot log asked for `flash_chip: generic` (same as the C5); with it RAM −2 321 B, flash −2 313 B, warning gone. `[OURS 2026-12-15 · ESPHome 2026.11.3 · 1396809]`
- Every boot on 2026-12-15 (3 USB flashes): the first Wi-Fi attempt to SENSORS fails ("Authentication Failed" once, "Connecting to network failed" on the others), the retry ~4 s later connects. Not investigated. `[OURS 2026-12-15 · ESPHome 2026.11.3 · device serial log]`
- At the final place: 20.5 h after the OTA without a reboot or a missed scrape, −56…−61 dBm on channel 6, free heap flat at about 165 kB. `[OURS 2026-12-22 · ESPHome 2026.11.3 · Prometheus + Loki]`
- Haba status frames come about every 6.15 s (9.76/min) with 0 CRC errors over a non-twisted 2-core cable; ~61 s is only how often their content changes. `[OURS 2026-12-22 · ESPHome 2026.11.3 · Prometheus]`
- Both SHT30 sit in the plant's automation cabinet (insulated, acoustic foam, looks sealed). Medians over 20 h: garden 6.6 °C / 96 %, cabinet (0x44) 12.9 °C / 56 %, ESP enclosure (0x45) 15.2 °C / 47 %; the cabinet warms ~2.5 °C in each blower-off block. `[OURS 2026-12-22 · ESPHome 2026.11.3 · Prometheus, placement from Pawelo]`
- Dew point inside (~3.5 °C) was below the garden's (~6.7 °C): either the foam buffers moisture or the one-point RH offsets are off; not proven. Pawelo decided not to check further: read RH here as a trend, not an exact value. `[OURS 2026-12-22 · ESPHome 2026.11.3 · Prometheus, Pawelo]`

### ESP32-C3 super mini plus — esp32-39f (`1_UAT/esp32-39f_Test39.yaml`, flat desk, IPEX external antenna)

**Switching to the IPEX antenna** (photo: `pinouts/esp32-c3-super-mini-plus-ipex-antenna-bridge.jpg`)

- As delivered only the ceramic antenna is connected; the IPEX signal pin ends at a free pad (X). There is no 0 ohm resistor to move: bridge X to the feed pad of the ceramic antenna (2) with solder. `[OURS 2027-01-02 · ESPHome 2026.12.3 · photos, Pawelo]`
- Pad G right next to the bridge is ground: do not touch it with solder. A is an empty pad on the antenna line, B is a series part of that line; leave both. `[OURS 2027-01-02 · ESPHome 2026.12.3 · continuity test, Pawelo]`
- Continuity before soldering, USB unplugged: X to IPEX centre pin yes, A to 2 yes, G to GND yes, X to GND no, X to 2 no. After soldering: X to 2 yes, X to GND must stay open. `[OURS 2027-01-02 · ESPHome 2026.12.3 · before: measured by Pawelo; after: expected values, his result not recorded]`
- RSSI on channel 11, same desk, about 1 min per step: `[OURS 2027-01-02 · ESPHome 2026.12.3 · /metrics]`

| State | RSSI |
|---|---|
| As delivered, ceramic only | −65 dBm |
| X bridged to 2, nothing in the IPEX | −61…−62 dBm |
| X bridged to 2, antenna in the IPEX, ceramic still on the board | −49…−51 dBm |

- So the external antenna gives 10–12 dB over the bridged board without it, and the ceramic one can stay. Removing the ceramic antenna was not tried. The 3–4 dB between the first two rows may be placement only. `[OURS 2027-01-02 · ESPHome 2026.12.3 · /metrics]`
- WS2812 RGB LED on GPIO8 works, as on esp32-07 (blue checked). `[OURS 2027-01-02 · ESPHome 2026.12.3 · 3931c3d, Pawelo]`

### ESP32-C3 — esp32-36 (`2_PROD/esp32-36_Garage_Gate.yaml`, garage)

- Same Toyota trip: −72.5 dBm before, −79.9 without the car, −75.0 after it came back. Not explained (the car may reflect the signal); all levels are fine for this device. `[OURS 2026-12-21 · ESPHome 2026.11.3 · Prometheus]`

## ESP32-S3

### ESP32-S3 N16R8 MINI Nano — esp32-41 (`0_DEV/esp32s3mininano_dev.yaml`, flat, ceramic antenna as delivered)

- Read from the chip: ESP32-S3 QFN56 rev v0.2, embedded PSRAM 8 MB (AP_3v3), flash 16 MB (manufacturer b3, device 4018). Boots with `flash_size: 16MB` + `psram: octal`; free PSRAM 7.38 MB. `[OURS 2026-12-28 · ESPHome 2026.12.2 · esptool, /metrics]`
- First flash: the factory firmware shows up as USB `303a:4001` and esptool cannot reset it into the bootloader. Hold BOOT, short press RST, release BOOT; the port name changes. `[OURS 2026-12-28 · ESPHome 2026.12.2 · esptool]`
- After that flash the board stays in the bootloader (`waiting for download`) in spite of the RTS reset: one short press of RST starts the firmware. `[OURS 2026-12-28 · ESPHome 2026.12.2 · device serial log]`
- First Wi-Fi attempt to SENSORS fails ("Authentication Failed"), the retry connects ~4 s later, as on esp32-07. RSSI −49 dBm on channel 11 at the desk. `[OURS 2026-12-28 · ESPHome 2026.12.2 · device serial log, /metrics]`
- WS2812 RGB LED on GPIO48 works, red shows as red (`channel_colors: GRB`, `rmt_symbols: 48`). `[OURS 2026-12-28 · ESPHome 2026.12.2 · Pawelo]`
- Boot log asked for `flash_chip: generic`; with it static RAM −4 908 B, flash −5 024 B, free heap +4.5 kB, warning gone. `[OURS 2026-12-28 · ESPHome 2026.12.2 · compile output, /metrics, Loki]`
- OTA works. Do not open the USB serial port in the first minute after an OTA: opening it reset the board (`USB_UART_CHIP_RESET`) before the boot was marked successful, and it rolled back to the old firmware. The second OTA, with USB left alone, stayed. `[OURS 2026-12-28 · ESPHome 2026.12.2 · device serial log, Loki]`

## ESP32

### ESP32 — esp32-35 (`2_PROD/esp32-35_Pump_Garage.yaml`, built-in antenna, in the garage, AP puli)

- Normal level at this spot is −82…−84 dBm even with no car in the garage: it works, but with no margin. `[OURS 2026-12-21 · ESPHome 2026.5.3 · Prometheus]`
- The **Skoda** in the garage costs about 5 dB: hourly average −85…−90 dBm from 2026-12-17 ~10:00 to 12-18 ~17:00, with about 2200 MQTT reconnects on 12-17/18; −84 dBm from ~18:00 on 12-18, once it had left, and no reconnect loop after 19:40. `[OURS 2026-12-18 · ESPHome 2026.5.3 · Prometheus + Loki, car from Pawelo]`
- The **Toyota** makes no measurable difference: −84.2 dBm before it left, −83.8 without it, −83.5 after it came back (one trip of ~18 min, times taken from the garage light). `[OURS 2026-12-21 · ESPHome 2026.5.3 · Prometheus, car from Pawelo]`
- AP cf-ew72 does not hold this board: it joined twice during the Skoda outage and dropped after 7 min and after 50 s. `[OURS 2026-12-18 · ESPHome 2026.5.3 · AP syslog]`

### ESP32 — esp32-05 (`2_PROD/esp32-05_Shades_WinterGardenUpp.yaml`, shades)

- I2C bus_a (GPIO21/22: BME680, LTR390) stalls now and then and recovers without a restart: `i2c.master: I2C hardware timeout detected` about 25 times a minute, LTR390 returns no data, BME680 values freeze. bus_b (SHT41) kept working during the last one. Seen 2026-11-16 09:12-17:39 (no log lines 12:21-12:31), 2026-12-21 14:12-14:20 and 2026-12-28 20:18-20:31, so on both sides of the 2026.12.2 flash. BME680, LTR390 and BH1750 (bus_b) also reported `Communication failed` on 2026-09-20 (`upgrade/ESPHOME_2026.8.2.md`); whether that is the same fault is not known. Cause not known. `[OURS 2026-12-29 · ESPHome 2026.8.2 / 2026.11.3 / 2026.12.2 · Loki + Prometheus, FLUX]`

### ESP32-WROOM-32 (rev 1.1, bare module on a solder board) — esp32-39 (`2_PROD/esp32-39_Attic.yaml`, external antenna, taken down 2026-12-21)

- 3V3 at the board read 0 V while the converter gave 3.32 V; after the wires were moved the board got 3.2 V, and touching the wires caused two "power-on event" resets. A bad contact on 3V3, GND or EN is likely, not proven. `[OURS 2026-12-21 · ESPHome 2026.8.2 → 2026.11.3 · Pawelo + device log]`
- When it was not booting, 3V3 cycled about once a second (3.06–3.16 V) even with all sensors removed; with EN disconnected it was a steady 3.29 V. The swing is the ESP32 trying to start. `[OURS 2026-12-21 · ESPHome 2026.8.2 · Pawelo, multimeter]`
- Safe mode joins Wi-Fi with only the OTA port (3232) open, 80 and 6053 closed: a board that pings but refuses HTTP may be in safe mode, and it takes a new image over OTA. `[OURS 2026-12-21 · ESPHome 2026.8.2 · FLUX, port check]`
- RSSI −42…−44 dBm on TAP200, −61…−63 dBm on puli, same spot. `[OURS 2026-12-21 · ESPHome 2026.11.3 · /metrics]`
