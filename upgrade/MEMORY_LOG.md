# Memory Log — RAM / flash / heap per device and ESPHome version

Purpose: one place to compare memory use across ESPHome releases and build parameters (savings or regressions), per device. Especially watch **esp12f-10 Office** (ESP8266, many sensors, Prometheus `/metrics`, heap-starved).

**Convention (every upgrade / flash, Pawelo 2026-11-21):** after a compile and after a flash, append rows here with the ESPHome version, the build parameters that matter (flags, buffer sizes, framework), static RAM/flash from the build output, and runtime heap (free + max block). Never overwrite old rows; add new ones. Static numbers come from the compile summary (`RAM: ... used N bytes`, `Flash: ... used N bytes`). Static RAM is `.data` + `.bss` only; the free heap at runtime is what is left, minus stack and runtime allocations, so **static delta ≈ heap delta** for a fixed config, but only a heap measurement proves it.

How to measure runtime heap: `esphome logs <yaml> --device <host>` (the `debug` platform prints `Heap Free` / `Heap Max Block` every update), or Prometheus for long uptime. State the sample time, because heap settles after boot and an attached API client costs memory.

## Static build size (compile output)

ESP8266 total RAM 81 920 B, flash 1 044 464 B.

| Date | ESPHome | Device (config) | Build parameters | RAM used | Flash used | Notes |
|------|---------|-----------------|------------------|----------|------------|-------|
| 2026-11-21 | 2026.10.2 | esp12f-10 Office (`2_PROD/esp12f-10_Office.yaml`) | current repo (MMU flag off), native toolchain | 39 748 B (48.5%) | 554 264 B (53.1%) | baseline, compiled in a separate venv |
| 2026-11-21 | **2026.11.0** | esp12f-10 Office | same | **37 300 B (45.5%)** | 556 660 B (53.3%) | RAM −2 448 B (−6.2%), flash +2 396 B vs 10.2. Compile only, not flashed (deferred) |
| 2026-11-21 | 2026.11.0 | esp12f-10 Office + boot log buffer 2 kB (`boot_log_level: INFO`, replay in `mqtt on_connect`) | + `logger: boot_log_buffer_size: 2kB` | 39 344 B | 558 016 B | RAM +2 044 B vs 11.0 plain: eats the whole 11.0 saving (−404 B vs 10.2). Simulation, compile only |
| 2026-11-21 | 2026.11.0 | esp12f-10 Office, boot buffer permanent in shared includes (2 kB) | repo state after the change, compile only, **not flashed** (flash at the Nieporęt site, start with `boot_buffer: "1kB"`) | 39 356 B (48.0%) | 558 092 B (53.4%) | RAM +2 056 B vs plain 11.0 (37 300 B); −392 B vs 10.2 (39 748 B) |
| 2026-11-21 | 2026.11.0 | esp12f-15 Upstairs, boot buffer 2 kB | same | 38 480 B (47.0%) | 515 476 B (49.4%) | RAM +2 056 B, flash +1 432 B vs plain 11.0 |
| 2026-11-21 | 2026.11.0 | esp32-39 Attic, boot buffer 2 kB | same | 54 400 B (30.1%) | 1 071 035 B (58.4%) | RAM +2 040 B, flash +1 252 B vs plain 11.0 |
| 2026-11-21 | 2026.11.0 | esp32-14 Salon, boot buffer 2 kB | same | 132 643 B (38.8%) | 1 320 343 B (33.6%) | RAM +2 040 B, flash +1 228 B vs plain 11.0 |
| 2026-11-21 | 2026.11.0 | esp32-36 Garage_Gate, boot buffer 2 kB | same | 114 996 B (35.8%) | 1 227 674 B (66.9%) | RAM +2 040 B, flash +1 462 B vs plain 11.0 |
| 2026-11-07 | 2026.10.2 | esp12f-29 rig (`0_DEV/esp12f_dev.yaml`, with BH1750) | MMU flag on/off gave same RAM | 41 704 B (50.9%) | 581 964 B (55.7%) | from `ESPHOME_2026.10.0.md` |
| 2026-11-21 | **2026.11.0** | esp12f-29 rig | current repo | **39 300 B (48.0%)** | 584 288 B (55.9%) | RAM −2 404 B, flash +2 324 B vs 10.2. Flashed |
| 2026-11-21 | 2026.11.0 | esp12f-29 rig + boot log buffer 2 kB (INFO), no delay on replay | experiment | 41 312 B (50.4%) | 585 228 B (56.0%) | replay without `delay` did not reach Loki |
| 2026-11-21 | 2026.11.0 | esp12f-29 rig + boot log buffer 2 kB (INFO), `delay: 3s` before replay | experiment, flashed (rig currently runs this) | 41 344 B (50.5%) | 585 612 B (56.1%) | replay reached Loki |
| 2026-11-21 | 2026.11.0 | esp12f-29 rig + boot log buffer 2 kB (INFO), `delay: 3s`, `uptime_ms` marker line before replay | experiment, flashed (rig currently runs this) | 41 356 B (50.5%) | 585 704 B (56.1%) | +12 B RAM, +92 B flash vs the build without marker |
| 2026-11-07 | 2026.10.2 | esp12f-15 Upstairs | — | 46.5% | 48.8% | % only, from `ESPHOME_2026.10.0.md` |
| 2026-11-21 | **2026.11.0** | esp12f-15 Upstairs | — | 36 424 B (44.5%) | 514 044 B (49.2%) | compile only |
| 2026-11-07 | 2026.10.2 | esp12f-25 AquariumWindow | — | 46.7% | 52.2% | % only |
| 2026-11-21 | **2026.11.0** | esp12f-25 AquariumWindow | — | 35 988 B (43.9%) | 548 008 B (52.5%) | compile only |
| 2026-11-07 | 2026.10.2 | esp12f-21 Underfloor | — | 46.9% | 52.4% | % only |
| 2026-11-21 | **2026.11.0** | esp12f-21 Underfloor | — | 35 932 B (43.9%) | 549 372 B (52.6%) | compile only |
| 2026-11-21 | 2026.10.2 | esp12f-21 Underfloor (before flash, Prometheus) | long uptime | 31 632 B | 27 024 B | baseline right before the 11.0 flash; device carried an old stored Soft WDT crash dump (RTC, WiFi stack), no reboot loop; metrics complete |
| 2026-11-21 | **2026.11.0** | esp12f-21 Underfloor, boot buffer 2 kB, **flashed (PROD)** | ~1.5 min after boot (Prometheus) | 32 536 B | 25 264 B | +904 B free, −1 760 B max block vs 10.2 sample (max block is fragmentation-sensitive, recheck after ≥ 2 h). Static 37 988 B (46.4%) / 550 788 B. Replay in Loki OK (714 B, 0 dropped), stale crash dump gone |
| 2026-11-07 | 2026.10.2 | esp12f-11 Entrance_Entry | — | 47.2% | 52.6% | % only |
| 2026-11-21 | **2026.11.0** | esp12f-11 Entrance_Entry | — | 36 428 B (44.5%) | 552 124 B (52.9%) | compile only |
| 2026-12-13 | **2026.11.3** | esp12f-15 Upstairs, boot buffer 2 kB, `fast_connect: false`, **flashed (PROD)** | — | 38 480 B (47.0%) | 515 164 B (49.3%) | RAM = 11.0; flash −312 B vs 11.0 (fast_connect code dropped) |
| 2026-12-13 | 2026.11.3 | esp12f-25 AquariumWindow, boot buffer 2 kB, `fast_connect: false`, **flashed (PROD)** | — | 38 044 B (46.4%) | 549 128 B (52.6%) | first flash with the boot buffer (was 10.2) |
| 2026-12-13 | 2026.11.3 | esp12f-21 Underfloor, boot buffer 2 kB, **flashed (PROD)** | — | 37 988 B (46.4%) | 551 596 B (52.8%) | RAM = 11.0, flash +808 B vs 11.0 |
| 2026-12-13 | 2026.11.3 | esp12f-11 Entrance_Entry, boot buffer 2 kB, **flashed (PROD)** | — | 38 484 B (47.0%) | 554 204 B (53.1%) | first flash with the boot buffer (was 10.2) |
| 2026-12-13 | 2026.11.3 | esp12f-10 Office, **boot buffer 1 kB**, `fast_connect: false`, **flashed (PROD)** | logger override `vars: {boot_buffer: "1kB"}` | 38 348 B (46.8%) | 557 780 B (53.4%) | −1 008 B RAM vs the 2 kB build (39 356 B); was 8.2 |
| 2026-12-13 | 2026.11.3 | esp12f-21 Underfloor, `fast_connect: false`, **flashed (PROD)** 10:51 | — | 37 988 B (46.4%) | 550 652 B (52.7%) | flash −944 B vs the 10:34 build (fast_connect code dropped) |
| 2026-12-13 | 2026.11.3 | esp12f-11 Entrance_Entry, `fast_connect: false`, **flashed (PROD)** 10:51 | — | 38 484 B (47.0%) | 553 276 B (53.0%) | flash −928 B vs the 10:37 build |
| 2026-12-13 | 2026.11.3 | esp32-14 Salon, boot buffer 2 kB, `fast_connect: false`, **flashed (PROD)** 11:31 | — | 132 635 B (38.8%) | 1 318 431 B (33.5%) | was 10.2; −8 B RAM / −1 912 B flash vs the 11.0 2 kB compile (fast_connect code dropped) |
| 2026-12-13 | 2026.11.3 | esp32-36 Garage_Gate, boot buffer 2 kB, `fast_connect: false`, **flashed (PROD)** 11:34 | — | 114 996 B (35.8%) | 1 226 414 B (66.8%) | was 10.2; RAM = / −1 260 B flash vs the 11.0 2 kB compile (fast_connect code dropped) |
| 2026-12-13 | 2026.11.3 | esp12f-25 AquariumWindow + `text_wifi_info` (SSID/BSSID visible) + `debug_fragmentation`, **flashed (PROD)** 11:43 | — | 38 908 B (47.5%) | 552 352 B (52.9%) | +864 B RAM, +3 224 B flash vs the 10:32 build; `/metrics` 3 942 B / 30 series, complete (was 3 224 B / 24); fragmentation 3.0% ~1 min after boot |
| 2026-12-14 | 2026.11.3 | esp12f-26f Bedroom flat (`0_DEV/esp12f_TH_S.yaml`) | boot buffer 2 kB (shared includes), config unchanged (hash 0x92976d33) | 39 220 B (47.9% of 81 920) | 559 636 B (53.6% of 1 044 464) | **flashed OTA 20:27**; was 2026.11.0 |
| 2026-12-14 | 2026.11.3 | esp12f-26f Bedroom flat + `sensors/wifi_channel.yaml` (hash 0xcd2c48a4) | as above | 39 332 B (48.0%) | 560 124 B (53.6%) | **flashed OTA 23:17**; RAM +112 B, flash +488 B for the channel sensor |
| 2026-12-21 | 2026.11.3 | esp32-39 Attic | temporary build, not in the repo: `output_power: 10dB`, `fast_connect: false`; boot buffer 2 kB | 54 432 B (30.1%) | 1 069 935 B (58.3%) | Flashed over OTA from safe mode. Runtime right after boot, sensors disconnected: heap free 228 512 B, max block 110 592 B |
| 2026-12-23 | **2026.12.2** | esp12f-10 Office | config as in the repo | 37 856 B (46.2%) | 547 680 B (52.4%) | compile only, **not flashed** |
| 2026-12-23 | 2026.12.2 | esp12f-10 Office | essentials set + `wifi_channel.yaml` | 37 968 B (46.3%) | 548 184 B (52.5%) | +112 B RAM vs the row above; compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp12f-11 Entrance_Entry | config as in the repo | 37 988 B (46.4%) | 543 084 B (52.0%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp12f-15 Upstairs | config as in the repo | 38 124 B (46.5%) | 508 244 B (48.7%) | **flashed OTA (PROD)** 19:24 |
| 2026-12-23 | **2026.12.2** | esp12f-21 Underfloor | config as in the repo | 37 484 B (45.8%) | 540 732 B (51.8%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp12f-25 AquariumWindow | config as in the repo | 38 388 B (46.9%) | 542 700 B (52.0%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | `0_DEV/esp12f_dev.yaml` | config as in the repo | 40 820 B (49.8%) | 575 144 B (55.1%) | compile only, **not flashed** |
| 2026-12-23 | 2026.12.2 | esp12f-10 Office | + full `set_diagnostics.yaml` (trial, not in the repo config) | 39 244 B (47.9%) | 558 988 B (53.5%) | +1 388 B RAM vs the row above for this device; compile only, **not flashed** |
| 2026-12-23 | 2026.12.2 | esp12f-11 Entrance_Entry | + full `set_diagnostics.yaml` (trial without WiFi Channel; the flashed build has it, see Runtime heap) | 40 012 B (48.8%) | 557 148 B (53.3%) | +2 024 B RAM vs the row above for this device; compile only, **not flashed** |
| 2026-12-23 | 2026.12.2 | esp12f-21 Underfloor | + full `set_diagnostics.yaml` | 39 496 B (48.2%) | 554 848 B (53.1%) | +2 012 B RAM vs the row above for this device; **flashed OTA (PROD)** 19:30 |
| 2026-12-23 | 2026.12.2 | esp12f-25 AquariumWindow | + full `set_diagnostics.yaml` | 39 752 B (48.5%) | 554 640 B (53.1%) | +1 364 B RAM vs the row above for this device; **flashed OTA (PROD)** 19:41 |
| 2026-12-28 | 2026.12.2 | esp12f-15 Upstairs | + `wifi_channel.yaml` (now in the full set), rotated `api_key` | 38 236 B (46.7%) | 508 748 B (48.7%) | +112 B RAM vs 2026-12-23; **flashed OTA (PROD)** 17:34 |
| 2026-12-28 | 2026.12.2 | esp12f-10 Office | essentials set + `wifi_channel.yaml`, rotated `api_key` | 37 968 B (46.3%) | 548 184 B (52.5%) | −380 B RAM vs 2026.11.3 (38 348 B); **flashed OTA (PROD)** 17:37 |

**Full diagnostics on ESP8266 (2026-12-23, decision input).** Live readings on 2026.11.3 (Prometheus, 9 days to 2026-12-23), before the change:

| Device | Heap free now | Max block now | Lowest max block in 9 d | `/metrics` now |
|---|---|---|---|---|
| esp12f-10 | 32 064 B | 26 824 B | 17 816 B | 3 798 B |
| esp12f-11 | 32 080 B | 26 888 B | 7 152 B | 3 816 B |
| esp12f-15 (already on the full set) | 33 096 B | 23 736 B | 8 808 B | 2 919 B |
| esp12f-21 | 32 976 B | 29 552 B | 24 944 B | 3 385 B |
| esp12f-25 | 31 528 B | 18 088 B | 6 880 B | 3 941 B |

`/metrics` grows by about 250 B (only WiFi Strength is not internal), to about 4.2 kB at most. Later the same evening `wifi_channel.yaml` joined the full set: another ~220 B on `/metrics` and 112 B of static RAM; -11 has it, -15/-21/-25 get it at their next flash. ESPAsyncWebServer holds the whole response in one buffer and cuts it off silently if it cannot grow. By this estimate about 30 kB of heap stays free. **Decision (Pawelo, 2026-12-23): -11, -21 and -25 get the full set with the flash to 2026.12.2 and are watched for a day; -10 stays on `set_diagnostics_essentials.yaml` for now and goes last.** -25 needs the closest look: smallest margin before the flash (short dips left a 7–10 kB block), and `wifi_strength` was disabled there on 2025-01-15 because `/metrics` was cut off. If that comes back, return it to essentials and list `text_wifi_info.yaml` (`ssid_internal: "false"`) and `uptime.yaml` in the device file again.

ESP8266 pattern on 11.0: static RAM drops about 2–3 percentage points (≈ 1.6–2.4 kB) on every device; flash is flat to +0.3 pt. Consistent with the changelog's ESP8266 RAM reduction.

### ESP32 family (compile sweep on 2026.11.0, 2026-11-21)

No 2026.10.2 static baselines exist for ESP32 except Salon (% only, from `ESPHOME_2026.10.0.md`); the 2026.10.0 notes recorded heap for the rest. `esphome config` on Salon passed (new RMT fit check OK).

| Date | ESPHome | Device | Build parameters | RAM used | Flash used | Notes |
|------|---------|--------|------------------|----------|------------|-------|
| 2026-11-21 | 2026.11.0 | esp32-39 Attic | ESP-IDF, recommended | 52 360 B (29.0% of 180 736) | 1 069 783 B (58.3% of 1 835 008) | compile only |
| 2026-11-21 | 2026.11.0 | esp32-05 Shades_WinterGardenUpp | ESP-IDF, recommended | 64 584 B (35.7%) | 1 340 179 B (73.0%) | compile only; highest flash use of the set |
| 2026-11-21 | 2026.11.0 | esp32-06 Garden_Gateway | ESP-IDF, recommended | 53 580 B (29.6%) | 1 124 451 B (61.3%) | compile only; still on 2026.8.2 on the device (KI-2) |
| 2026-11-21 | 2026.11.0 | esp32-36 Garage_Gate (ESP32-C3) | Arduino, recommended | 112 956 B (35.2% of 321 296) | 1 226 212 B (66.8%) | compile only |
| 2026-11-07 | 2026.10.2 | esp32-14 Salon (ESP32-S3) | — | 39.6% | 33.7% | % only |
| 2026-11-21 | 2026.11.0 | esp32-14 Salon | — | 130 603 B (38.2% of 341 760) | 1 319 115 B (33.5% of 3 932 160) | compile only; RAM −1.4 pt vs 10.2 |
| 2026-11-21 | **2026.11.0** | esp32-30 rig (`0_DEV/esp32_dev.yaml`) | ESP-IDF, plain build, no boot buffer | 51 896 B (28.7% of 180 736) | 1 093 339 B (59.6% of 1 835 008) | flashed OTA, boot OK (safe_mode counter reset ~25 s after boot) |
| 2026-11-21 | 2026.11.0 | esp32-30 rig + boot log buffer 2 kB (INFO), `delay: 3s`, `uptime_ms` marker | experiment, flashed (rig currently runs this) | 53 944 B (29.8%) | 1 094 515 B (59.6%) | RAM +2 048 B, flash +1 176 B vs plain 11.0 |
| 2026-11-21 | 2026.11.0 | esp32-30 rig + boot buffer 2 kB + `flash_chip: generic` (temp copy of board_esp32.yaml) | experiment, flashed (rig currently runs this) | 53 385 B (29.5%) | 1 092 472 B (59.5%) | vs boot-buffer build without it: RAM −559 B, flash −2 043 B; IRAM 78 659 B (45.7%); `[W][app:188] Set flash_chip` warning gone |
| — | 2026.5.3 | esp32-35 Pump_Garage | pinned, FRAM override farm | not compiled | not compiled | stays on 5.3 |
| 2026-12-12 | 2026.5.3 | esp32-35 Pump_Garage | pinned env, Arduino; water-total guard files synced from main (version 20261008 config) | 70 852 B (21.6% of 327 680) | 1 449 747 B (79.0% of 1 835 008) | compile only (baseline before the Wi-Fi change) |
| 2026-12-12 | 2026.5.3 | esp32-35 Pump_Garage | + `mqtt: idf_send_async: true`, `wifi: power_save_mode: none`, SSID/BSSID text sensors not internal | 71 108 B (21.7%) | 1 451 183 B (79.1%) | **flashed OTA 19:10** (upload 8 s); RAM +256 B, flash +1 436 B vs baseline |
| 2026-12-13 | 2026.11.3 | esp32-05 Shades_WinterGardenUpp | ESP-IDF, recommended, stock board (`sram1_as_iram: true`) | 66 624 B (36.9%) | 1 341 131 B (73.1%) | compile only (phase 1) |
| 2026-12-13 | 2026.11.3 | esp32-05 Shades_WinterGardenUpp | + `sram1_as_iram: false` (KI-2), min_version pin dropped | 66 624 B (36.9%) | 1 341 211 B (73.1%) | **flashed OTA 12:47 (PROD)**; booted 11.3 (was 8.2); static RAM identical, flash +80 B |
| 2026-12-13 | 2026.11.3 | esp32-05 Shades_WinterGardenUpp | + ePaper fallback window 05:00–22:30 when BH1750 `luxU` has no value | 66 624 B (36.9%) | 1 341 347 B (73.1%) | **flashed OTA ~12:56 (PROD)**; flash +136 B |
| 2026-12-13 | 2026.11.3 | esp32-06 Garden_Gateway | `sram1_as_iram: false`, `output_power: 10dB` | 55 620 B (30.8%) | 1 125 767 B (61.3%) | **flashed OTA 13:05 (PROD)**; was 8.2 |
| 2026-12-14 | 2026.11.3 | esp32-36f Salon flat (`0_DEV/esp32c6_dev.yaml`, ESP32-C6) | ESP-IDF, boot buffer 2 kB, AHT21 −3.3 / `hum_offset` 8.5 (hash 0x8a9822cb) | 163 848 B (36.2% of 452 112) | 1 259 242 B (68.6% of 1 835 008) | **flashed OTA 20:28 (with 12.5) and 20:54 (8.5)**; was 2026.8.2 |
| 2026-12-14 | 2026.11.3 | esp32-45f Test32c5 flat (`0_DEV/esp32c5_dev.yaml`, ESP32-C5 N4) | ESP-IDF, board `esp32-c5-devkitc1-n4`, boot buffer 2 kB, + WiFi Channel sensor (hash 0x9d82dfbc) | n/a (ESPHome skips the RAM summary on C5: no DRAM region in esp_idf_size.json) | 1 217 536 B (66.4% of 1 835 008) | first flash over USB by Pawelo ~23:00; OTA 23:10 with the channel sensor |
| 2026-12-15 | 2026.11.3 | esp32-45f Test32c5 flat | as above + LED GPIO23, BOOT button, debug sensors via includes (hash 0x2e0daa6c); GD + BOYA flash drivers linked | 147 884 B HP SRAM (46.1% of 320 928; IRAM `.text` 87 828, `.data` 15 184, `.bss` 44 776; from esp_idf_size.json) | 1 258 942 B (68.6%) | compile only (baseline) |
| 2026-12-15 | 2026.11.3 | esp32-45f Test32c5 flat | + `flash_chip: generic` (inline package, hash 0x8a94dc2a); no vendor flash driver linked | 146 427 B HP SRAM (45.6%; IRAM `.text` 86 650, `.data` 14 905, `.bss` 44 776) | 1 257 379 B (68.5%) | vs baseline: IRAM −1 178 B, `.data` −279 B, HP SRAM −1 457 B, flash −1 563 B |
| 2026-12-15 | 2026.11.3 | esp32-07 Septic (`1_UAT/esp32-07_Septic.yaml`, ESP32-C3) | ESP-IDF, recommended, boot buffer 2 kB; Haba RS485 package + SHT30 (hash 0xa539608f) | 112 750 B (35.1% of 321 296) | 1 134 768 B (61.8% of 1 835 008) | compile only (before the first USB flash) |
| 2026-12-15 | 2026.11.3 | esp32-07 Septic UAT | + `mqtt_location: test` (hash 0xa0a8d6bb) | 112 750 B (35.1%) | 1 134 736 B (61.8%) | **first flash over USB 18:35**; boots, Wi-Fi + MQTT up in ~7 s; SHT30 marked FAILED (I2C err=2 at 0x44), no Haba frames (bus not connected); `Set flash_chip: generic` warning also on this C3 |
| 2026-12-15 | 2026.11.3 | esp32-07 Septic UAT | + RGB LED (esp32_rmt_led_strip, GPIO8, 48 symbols), factory reset + shutdown buttons (hash 0xf7754536) | 118 642 B (36.9%) | 1 196 700 B (65.2%) | **flashed over USB 18:43**; RAM +5 892 B, flash +61 964 B vs 18:35 build; Wi-Fi (1 retry) + MQTT up in ~4 s |
| 2026-12-15 | 2026.11.3 | esp32-07 Septic UAT | + `flash_chip: generic` (inline package), MDI icons on Haba entities (hash 0x61b5af82) | 116 321 B (36.2%) | 1 194 387 B (65.1%) | **flashed over USB 18:50**; vs 18:43 build: RAM −2 321 B, flash −2 313 B; `Set flash_chip` warning gone; first Wi-Fi attempt 'Authentication Failed', connected on the retry ~4 s later |
| 2026-12-15 | 2026.11.3 | esp32-07 Septic UAT | + Haba decoder: haba_new novelty lines only (queue 16), Holiday Mode sensor, Controller Alive 5 min window (hash 0x8af8d658) | 116 345 B (36.2%) | 1 195 809 B (65.2%) | **flashed over USB 19:08**; static RAM +24 B; Alive = 0 with no bus connected |
| 2026-12-15 | 2026.11.3 | esp32-07 Sewage UAT (`1_UAT/esp32-07_Sewage.yaml`, renamed from Septic) | + SHT30 in the box (0x45), RCWL-1670 level (ultrasonic GPIO5/6, median 6) + level % template | 117 267 B (36.5%) | 1 201 189 B (65.5%) | **flashed OTA 23:36** (esp32-07.nam); SHT30 0x44/0x45 FAILED (heater mode, nothing wired), RCWL-1670 "Measurement start timed out" (not wired), Level showed 100 % on NaN distance; vs 19:08 build: RAM +922 B, flash +5 380 B |
| 2026-12-15 | 2026.11.3 | esp32-07 Sewage UAT | `percentage_distance.yaml`: NaN distance gives NaN level | 117 267 B (36.5%) | 1 201 219 B (65.5%) | **flashed OTA 23:39**; flash +30 B; Level now `nan %` with no distance |
| 2026-12-19 | 2026.11.3 | esp32-07 Sewage UAT | stage 1: RCWL-1670 + level % commented out (sensor not delivered); both SHT30 in the outdoor box | 116 577 B (36.3%) | 1 196 543 B (65.2%) | **flashed OTA 13:44** (esp32-07.nam); heap free 166 072 B; box SHT30 alone on the bus with AD (ADDR) unconnected answers at 0x44 (23.85 °C / 69.7 % on the bench), 0x45 FAILED; after AD to 3.3V + power cycle: answers at 0x45 as Sewage TemperatureBox (24.6 °C / 68.7 %), 0x44 FAILED (second SHT30 unplugged); vs 15.12 build: RAM −690 B, flash −4 676 B |
| 2026-12-19 | 2026.11.3 | esp32-07 Sewage UAT | SHT30 offsets vs PT02 (`temp_hum_sht3x.yaml` gets optional temp_offset/hum_offset, default 0): 0x44 T +0.7 RH −10.5, 0x45 T +0.8 RH −25.6 | 116 641 B (36.3%) | 1 196 815 B (65.2%) | **flashed OTA 14:38**; both read 24.7 °C / 44.8–44.9 % vs PT02 24.7 °C / 44.6 %; RAM +64 B, flash +272 B |
| 2026-12-21 | 2026.11.3 | esp32-07 Sewage UAT | Haba Blower Minutes 32-bit (2002 high word, 2003 low word); mounted at the final place (hash 0x1c03d0a2) | 116 641 B (36.3%) | 1 196 821 B (65.2%) | **flashed OTA 2026-12-21**; heap free 165 240 B; Blower Minutes 1 907 573; RAM +0 B, flash +6 B |
| 2026-12-22 | 2026.11.3 | esp32-07 Sewage **PROD** (`2_PROD/esp32-07_Sewage.yaml`) | promoted from UAT: `mqtt_location: outside` (hash 0x1872edd6) | 116 641 B (36.3%) | 1 196 869 B (65.2%) | **flashed OTA 09:28**; heap free 165 148 B, max block 114 688 B ~1 min after boot; RAM +0 B, flash +48 B; RSSI −58 dBm |
| 2026-12-14 | 2026.11.3 | esp32-36f Salon flat + `sensors/wifi_channel.yaml` (hash 0x2855c5d1) | as above | 163 968 B (36.3%) | 1 259 776 B (68.7%) | **flashed OTA 23:18**; RAM +120 B, flash +534 B |
| 2026-12-23 | **2026.12.2** | esp32-05 Shades_WinterGardenUpp | config as in the repo | 67 872 B (37.6%) | 1 326 523 B (72.3%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp32-05 Shades_WinterGardenUpp | 10 unused `mqtt_subscribe` sensors commented out (BACKLOG #23) | 66 816 B (37.0%) | 1 324 775 B (72.2%) | compile only, **not flashed**; −1 056 B RAM, −1 748 B flash vs the row above |
| 2026-12-23 | **2026.12.2** | esp32-06 Garden_Gateway | config as in the repo | 58 060 B (32.1%) | 1 115 243 B (60.8%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp32-07 Sewage | config as in the repo | 116 270 B (36.2%) | 1 174 988 B (64.0%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp32-14 Salon | config as in the repo | 137 595 B (40.3%) | 1 304 695 B (33.2%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp32-36 Garage_Gate | config as in the repo | 115 914 B (36.1%) | 1 200 990 B (65.4%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | esp32-39 Attic | config as in the repo | 56 881 B (31.5%) | 1 067 932 B (58.2%) | compile only, **not flashed** |
| 2026-12-23 | **2026.12.2** | `0_DEV/esp32_dev.yaml` | config as in the repo | 56 425 B (31.2%) | 1 084 976 B (59.1%) | compile only, **not flashed** |
| 2026-12-29 | **2026.12.2** | esp32-39f Test39 (`1_UAT/esp32-39f_Test39.yaml`, ESP32-C3 super mini plus, sensors of esp32-39 Attic) | ESP-IDF, full diagnostics package, `fast_connect: false`, default TX power, no `flash_chip` (hash 0xf27de866) | 116 162 B (36.2% of 321 296) | 1 132 212 B (61.7% of 1 835 008) | compile only, **not flashed** |
| 2027-01-02 | **2026.12.3** | esp32-39f Test39 | as above, I2C moved to GPIO3/4, 1-Wire to GPIO10 (hash 0x07cc8c7e) | 116 162 B (36.2%) | 1 132 236 B (61.7%) | **flashed over USB**; free heap 176 024 B, max block 114 688 B, sensors not connected |
| 2027-01-02 | **2026.12.3** | esp32-39f Test39 | as above + RGB LED (`lights/led_rgb.yaml`, hash 0x3a537927) | 119 024 B (37.0%) | 1 179 112 B (64.3%) | **flashed over USB**; free heap 171 540 B, max block 114 688 B with all sensors connected |

## Runtime heap (flashed devices)

| Date | ESPHome | Device | Sample time | Heap free | Max block | Notes |
|------|---------|--------|-------------|-----------|-----------|-------|
| 2026-11-07 | 2026.10.2 | esp12f-29 rig | idle +60–180 s | 30 632 B | 26 688 B | MMU flag test, same either way |
| 2026-11-07 | 2026.10.2 | esp12f-29 rig | ~30 s after boot | 29 984 B | 22 664 B | rollout sample |
| 2026-11-21 | **2026.11.0** | esp12f-29 rig | ~25 s after boot, API client attached | 31 544 B | 25 600 B | one sample, plain build |
| 2026-11-21 | 2026.11.0 | esp12f-29 rig + boot buffer 2 kB | ~1 s / ~16 s after API attach | 27 944 B / 29 504 B | 25 816 B | −2 040 B vs plain at comparable time, equals the buffer; max block unchanged |
| 2026-11-07 | 2026.10.2 | esp12f-15 Upstairs | ~30 s after boot | 34 080 B | 29 808 B | from `ESPHOME_2026.10.0.md` |
| 2026-11-21 | 2026.10.2 | esp12f-15 Upstairs (before flash) | ~12–27 s after API attach | 32 648 B / 32 632 B | 28 712 B | baseline taken right before the 11.0 flash |
| 2026-11-21 | **2026.11.0** | esp12f-15 Upstairs, boot buffer 2 kB, **flashed (PROD)** | ~14–44 s after boot, API client attached | 32 808 B / 32 784 B | 28 952 B | +152 B heap, +240 B max block vs 10.2: 11.0's RAM saving (~2.4 kB) cancels the 2 kB buffer. Replay in Loki (`logs.lan`) OK: 714 B used, 0 dropped, `level=info`, corrected times. Static 38 480 B / 515 476 B |
| 2026-11-07 | 2026.10.2 | esp12f-25 AquariumWindow | ~30 s | 32 448 B | 25 240 B | same source |
| 2026-11-07 | 2026.10.2 | esp12f-21 Underfloor | ~30 s | 32 968 B | 29 144 B | same source |
| 2026-11-07 | 2026.10.2 | esp12f-11 Entrance_Entry | ~30 s | 32 392 B | 28 632 B | same source |
| 2026-11-07 | 2026.10.2 | esp32-30 rig | — | ~219 kB | 110 592 B | ESP-IDF |
| 2026-11-21 | **2026.11.0** | esp32-30 rig | ~5–40 s after boot, API client attached | 218 484 B | 110 592 B | vs ~219 kB / 110 592 B on 10.2: flat |
| 2026-11-21 | 2026.11.0 | esp32-30 rig + boot buffer 2 kB | ~30–35 s after boot, API client attached | 216 376 B / 216 364 B | 110 592 B | −2 108 B vs plain, equals the buffer; max block unchanged; 0.1% of ESP32 heap |
| 2026-11-21 | 2026.11.0 | esp32-30 rig + boot buffer 2 kB + `flash_chip: generic` | ~5–20 s after boot | 218 248 B / 218 244 B | 110 592 B | +1 868 B vs boot-buffer build without `flash_chip` (216 376 B); ≈ plain 11.0 (218 484 B) |
| 2026-11-07 | 2026.10.2 | esp32-36 Garage_Gate | — | 169 444 B | 114 688 B | |
| 2026-11-07 | 2026.10.2 | esp32-14 Salon | — | 151 444 B | 139 264 B | RAM 39.6% / flash 33.7% |
| 2026-12-12 | 2026.5.3 | esp32-35 Pump_Garage, `idf_send_async` + `power_save_mode: none`, **flashed OTA** | ~70 s after boot (Prometheus 19:11:24) | 181 940 B | 110 592 B | HAL's 48 h minimum before the change: 104 KiB free / 44 KiB max block; water totals unchanged across the OTA (6494.77 / 10.56 L) |
| 2026-12-13 | 2026.11.0 | esp12f-15 Upstairs (before flash) | long uptime | 32 872 B | 25 488 B | RSSI −77 dBm |
| 2026-12-13 | **2026.11.3** | esp12f-15 Upstairs, `fast_connect: false`, **flashed (PROD)** | ~30 s after boot | 36 344 B | 36 192 B | early sample, not comparable yet; RSSI −77 → −61…−63 dBm (new AP); replay 714 B, 0 dropped |
| 2026-12-13 | 2026.10.2 | esp12f-25 AquariumWindow (before flash) | long uptime | 32 320 B | 25 144 B | RSSI −80…−82 dBm |
| 2026-12-13 | **2026.11.3** | esp12f-25 AquariumWindow, `fast_connect: false`, **flashed (PROD)** | ~20 s after boot | 36 936 B | 36 704 B | early sample; RSSI −79 dBm (no gain); replay 714 B, 0 dropped |
| 2026-12-13 | 2026.11.0 | esp12f-21 Underfloor (before flash) | long uptime | 32 784 B | 25 480 B | |
| 2026-12-13 | **2026.11.3** | esp12f-21 Underfloor, **flashed (PROD)** | ~1 min after boot | 33 904 B | 29 576 B | SHT3x + both DS18B20 report; replay 714 B, 0 dropped |
| 2026-12-13 | 2026.10.2 | esp12f-11 Entrance_Entry (before flash) | long uptime | 32 160 B | 27 832 B | RSSI −86 dBm |
| 2026-12-13 | **2026.11.3** | esp12f-11 Entrance_Entry, **flashed (PROD)** | ~1 min after boot | 34 960 B | 34 096 B | fast_connect still on, but the OTA invalidated the saved BSSID: RSSI −86 → −43 dBm; replay 714 B, 0 dropped |
| 2026-12-13 | 2026.8.2 | esp12f-10 Office (before flash) | long uptime | 28 328 B | 23 704 B | `/metrics` 3 598 B, complete |
| 2026-12-13 | **2026.11.3** | esp12f-10 Office, boot buffer 1 kB, `fast_connect: false`, **flashed (PROD)** | ~1 min after boot | 32 968 B | 29 056 B | +4.6 kB heap vs 8.2; `/metrics` 3 841 B, complete; replay **789 B of 1 000, 0 dropped**; RSSI −65 dBm (unchanged) |
| 2026-12-13 | 2026.11.3 | esp12f-21 Underfloor, `fast_connect: false`, **flashed (PROD)** 10:51 | ~1 min after boot | 33 416 B | 29 072 B | RSSI −50…−53 dBm; sensors report; replay 714 B, 0 dropped |
| 2026-12-13 | 2026.11.3 | esp12f-11 Entrance_Entry, `fast_connect: false`, **flashed (PROD)** 10:51 | ~1 min after boot | 31 456 B | 29 344 B | RSSI −42…−43 dBm; sensors report; replay 714 B, 0 dropped |
| 2026-12-13 | 2026.10.2 | esp32-14 Salon (before flash) | long uptime | 151 204 B | 139 264 B | PSRAM free 812 060 B; RSSI −71 dBm |
| 2026-12-13 | **2026.11.3** | esp32-14 Salon, `fast_connect: false`, **flashed (PROD)** | ~1 min after boot | 164 948 B | 155 648 B | +13.7 kB heap, +16 kB max block vs 10.2; PSRAM 816 772 B; RSSI −71 → −55 dBm; replay 936 B of 2 kB, 0 dropped |
| 2026-12-13 | 2026.10.2 | esp32-36 Garage_Gate (before flash) | long uptime | 169 412 B | 114 688 B | RSSI −72 dBm |
| 2026-12-13 | **2026.11.3** | esp32-36 Garage_Gate, `fast_connect: false`, **flashed (PROD)** | ~1 min after boot | 171 284 B | 114 688 B | +1.9 kB heap, max block unchanged; RSSI −73 dBm (no better AP); replay 872 B of 2 kB, 0 dropped |
| 2026-12-13 | 2026.8.2 | esp32-05 Shades_WinterGardenUpp (before flash) | ~11 h uptime (last reset: task watchdog, 01:03) | 186 868 B | 110 592 B | RSSI −54 dBm |
| 2026-12-13 | **2026.11.3** | esp32-05 Shades_WinterGardenUpp, `sram1_as_iram: false`, **flashed (PROD)** 12:47 | ~2 min after boot | 197 504 B | 110 592 B | +10.6 kB heap, max block unchanged vs 8.2; RSSI −55 dBm; replay 1 388 B of 2 kB, 0 dropped |
| 2026-12-13 | 2026.8.2 | esp32-06 Garden_Gateway (before flash) | long uptime | 209 660 B | 110 592 B | RSSI −67 dBm |
| 2026-12-13 | **2026.11.3** | esp32-06 Garden_Gateway, TX 10 dB, **flashed (PROD)** 13:05 | ~1 min after boot | 213 496 B | 110 592 B | +3.8 kB heap; RSSI −66 dBm; replay 995 B, 0 dropped |
| 2026-12-13 | 2026.11.3 | esp12f-10 Office, **recheck 13:48** | ~3 h (boot 10:45) | 31 592 B | 23 416 B | −1.4 kB / max block −5.6 kB vs right after flash; `/metrics` 3 841 B / 32 series, complete; RSSI −61 |
| 2026-12-13 | 2026.11.3 | esp12f-11 Entrance_Entry, **recheck 13:48** | ~3 h (boot 10:52) | 31 632 B | 23 704 B | heap ≈ flat, max block −5.6 kB; RSSI −42 |
| 2026-12-13 | 2026.11.3 | esp12f-15 Upstairs, **recheck 13:48** | ~3.3 h (boot 10:31) | 32 368 B | 25 952 B | −4.0 kB / max block −10.2 kB vs ~30 s sample; RSSI −63 |
| 2026-12-13 | 2026.11.3 | esp12f-21 Underfloor, **recheck 13:48** | ~3 h (boot 10:52) | 32 592 B | 25 816 B | −0.8 kB / max block −3.3 kB; RSSI −53 |
| 2026-12-13 | 2026.11.3 | esp12f-25 AquariumWindow, **recheck 13:48** | ~2 h (boot 11:44) | 31 280 B | 23 160 B | fragmentation **16 %** (3 % ~1 min after boot); RSSI −84 (weakest) |
| 2026-12-13 | 2026.11.3 | esp32-14 Salon, **recheck 13:48** | ~2.3 h (boot 11:32) | 164 868 B | 155 648 B | flat |
| 2026-12-13 | 2026.11.3 | esp32-36 Garage_Gate, **recheck 13:48** | ~2.2 h (boot 11:35) | 171 044 B | 114 688 B | flat |
| 2026-12-13 | 2026.11.3 | esp32-05 Shades_WinterGardenUpp, **recheck 13:48** | ~53 min (boot 12:55, 2nd flash) | 196 812 B | 110 592 B | flat; only failed sensor BH1750 luxU |
| 2026-12-13 | 2026.11.3 | esp32-06 Garden_Gateway, **recheck 13:48** | ~43 min (boot 13:05) | 213 456 B | 110 592 B | flat; no brownout since 13:05; RSSI −67 at TX 10 dB |
| 2026-12-14 | 2026.11.0 | esp12f-26f Bedroom flat (before flash) | ~9.3 d uptime (last reset: Exception 28) | 31 720 B | 26 896 B | RSSI −66 dBm |
| 2026-12-14 | **2026.11.3** | esp12f-26f Bedroom flat, **flashed** 20:27 | ~30 s after boot | 32 048 B | 27 872 B | +0.3 kB heap, +1.0 kB max block; RSSI −66 dBm; SHT30 reports |
| 2026-12-14 | 2026.8.2 | esp32-36f Salon flat (before flash) | long uptime (last reset: power-on) | 254 268 B | 233 472 B | RSSI −63 dBm |
| 2026-12-14 | **2026.11.3** | esp32-36f Salon flat, **flashed** 20:54 (2nd OTA) | ~1.5 min after boot | 257 972 B | 237 568 B | +3.7 kB heap, +4 kB max block vs 8.2; RSSI −65 dBm; replay 1 106 B of 2 kB, 0 dropped; ENS160 reports after 3-min warm-up |
| 2026-12-14 | 2026.11.3 | esp12f-26f Bedroom flat, **recheck 22:56** | ~2.5 h (boot 20:27) | 31 312 B | 26 624 B | −0.7 kB / max block −1.2 kB vs ~30 s sample, still above 11.0 (31 720 B); no reset since flash; RSSI −69 |
| 2026-12-14 | 2026.11.3 | esp32-36f Salon flat, **recheck 22:56** | ~2 h (boot 20:54) | 257 984 B | 237 568 B | flat; no reset since flash; RSSI −62 |
| 2026-12-14 | 2026.11.3 | esp32-45f Test32c5 flat (ESP32-C5), first boot | ~10 min (23:0x, before OTA) | 150 472 B | 126 976 B | min free 128 916 B, fragmentation 11.6 %, CPU 240 MHz, loop 17 ms; SSID SENSORS, channel 11 (2.4 GHz), RSSI −73 dBm on the PCB antenna |
| 2026-12-15 | 2026.11.3 | esp32-45f Test32c5 flat + `flash_chip: generic`, **flashed OTA** 18:29 | ~20–30 s after boot | 148 720 B | 126 976 B | min free 119 824 B, fragmentation 10.7–14.7 %; `Set flash_chip` warning gone, no [W]/[E] in the first 30 s; no heap reading of the baseline build on this config, so the runtime gain is not measured (static −1 457 B) |
| 2026-12-14 | 2026.11.3 | esp12f-26f Bedroom flat + WiFi Channel, **flashed** 23:17 | ~20 s after boot | 34 768 B | 34 552 B | channel 11; RSSI −68; SHT30 reports |
| 2026-12-14 | 2026.11.3 | esp32-36f Salon flat + WiFi Channel, **flashed** 23:18 | ~50 s after boot | 257 836 B | 237 568 B | channel 11; RSSI −65; RH 40.08 → 40.12 (calibration unchanged) |
| 2026-12-23 | 2026.11.3 | esp12f-15 Upstairs (before flash) | ~1 d | 33 096 B | 23 736 B | `/metrics` 2 919 B / 22 series; RSSI −68 |
| 2026-12-23 | **2026.12.2** | esp12f-15 Upstairs, **flashed OTA (PROD)** 19:24 (hash 0x0e581b49) | ~1 min after boot | 33 832 B | 27 016 B | early sample; `/metrics` 2 919 B, same 22 series; MQTT up 13 s after boot; RSSI −69. The first OTA at 19:13 had no MQTT: outdated `secrets.yaml` on the build Mac |
| 2026-12-23 | 2026.11.3 | esp12f-21 Underfloor (before flash) | since 2026-12-13 firmware | 33 384 B | 28 016 B | `/metrics` 3 385 B / 25 series; RSSI −50 |
| 2026-12-23 | **2026.12.2** | esp12f-21 Underfloor, full diagnostics, **flashed OTA (PROD)** 19:30 | 1–11 min, 40 samples | 32 544–32 744 B | 28 536 B | `/metrics` 3 687 B / 27 series, always complete; no [W]/[E]; RSSI −51…−54 |
| 2026-12-23 | 2026.11.3 | esp12f-25 AquariumWindow (before flash) | since 2026-12-13 firmware | 31 936 B | 18 088 B | fragmentation 32 %; `/metrics` 3 941 B / 30 series; RSSI −79 |
| 2026-12-23 | **2026.12.2** | esp12f-25 AquariumWindow, full diagnostics, **flashed OTA (PROD)** 19:41 | 1–11 min, 40 samples | 29 168–32 328 B | 26 936–28 472 B | fragmentation 3 %; `/metrics` 4 193 B / 32 series, always complete (31 until the first light reading: in full darkness TCS3472 gives NaN, which the filter drops); RSSI −77 |
| 2026-12-23 | 2026.11.3 | esp12f-11 Entrance_Entry (before flash) | since 2026-12-13 firmware | 32 488 B | 26 888 B | `/metrics` 3 816 B / 31 series; RSSI −43 |
| 2026-12-23 | **2026.12.2** | esp12f-11 Entrance_Entry, full diagnostics + WiFi Channel, **flashed OTA (PROD)** 20:11 | 1–11 min, 40 samples, web UI open from ~20:14 | 28 432–31 864 B | 23 528–27 952 B | `/metrics` 4 355 B / 35 series, always complete; static RAM 40 128 B (49.0%), flash 557 648 B (53.4%); no [W]/[E]; RSSI −44 |
| 2026-12-25 | 2026.12.2 | esp12f-15 Upstairs, **day check** | 35.8 h since flash, min–max | 30 824–34 464 B | 23 944–27 016 B | see `ESPHOME_2026.12.0.md`, ESP8266 day check |
| 2026-12-25 | 2026.12.2 | esp12f-21 Underfloor, **day check** | 35.7 h since flash, min–max | 29 136–32 712 B | 25 008–28 536 B | see `ESPHOME_2026.12.0.md`, ESP8266 day check |
| 2026-12-25 | 2026.12.2 | esp12f-25 AquariumWindow, **day check** | 35.5 h since flash, min–max | 26 752–32 288 B | 12 504–28 472 B | see `ESPHOME_2026.12.0.md`, ESP8266 day check |
| 2026-12-25 | 2026.12.2 | esp12f-11 Entrance_Entry, **day check** | 35.0 h since flash, min–max | 28 080–31 776 B | 23 528–27 952 B | see `ESPHOME_2026.12.0.md`, ESP8266 day check |
| 2026-12-28 | 2026.12.2 | esp12f-15 Upstairs, **flashed OTA (PROD)** 17:34 (hash 0x510a1603) | ~1.5 min after boot | 35 792 B | 31 944 B | early sample; `/metrics` 3 163 B / 24 series, complete; RSSI −63, channel 11 |
| 2026-12-28 | 2026.12.2 | esp12f-10 Office, **flashed OTA (PROD)** 17:37 (hash 0x585cc00e) | 1–11 min after boot, min–max | 30 856–33 976 B | 28 784–28 784 B | early samples; before the flash (3 days, 2026.11.3) min / median 29 472 / 32 440 B and 25 288 / 26 824 B; `/metrics` 4 078 B / 34 series, 40 of 40 complete; replay 789 B, 0 dropped; RSSI −63, channel 11 |
| 2026-12-28 | 2026.11.0 | esp32-30 rig (before flash) | ~3 min after power-on | 219 688 B | 110 592 B | |
| 2026-12-28 | **2026.12.2** | esp32-30 rig + full diagnostics package, **flashed OTA** 18:21 (hash 0x9e7cd96b; first 12.2 OTA 18:16) | ~10 s after boot | 217 192 B | 110 592 B | static RAM 56 537 B (31.3%), flash 1 085 540 B (59.2%); `/metrics` 4 551 B; replay 869 B, 0 dropped |
| 2026-12-28 | 2026.11.3 | esp32-36f Salon flat (before flash) | since 2026-12-14 | 255 328 B | 233 472 B | `/metrics` 6 356 B; RSSI −59 |
| 2026-12-28 | **2026.12.2** | esp32-36f Salon flat (ESP32-C6), **flashed OTA** 18:22 (hash 0x5242359f) | ~1 min after boot | 262 348 B | 237 568 B | HA not connected at that moment (old `api_key`), so not comparable yet; static RAM 164 329 B (36.3%), flash 1 263 847 B (68.9%); replay 1 164 B, 0 dropped; RSSI −60 |
| 2026-12-28 | 2026.11.3 | esp12f-26f Bedroom flat (before flash) | since 2026-12-14 | 30 368 B | 23 032 B | `/metrics` 3 462 B; RSSI −66 |
| 2026-12-28 | **2026.12.2** | esp12f-26f Bedroom flat, **flashed OTA** 18:24 (hash 0xa5457495) | ~1 min after boot | 33 496 B | 28 768 B | HA not connected at that moment (old `api_key`); static RAM 38 808 B (47.4%), flash 549 256 B (52.6%); `/metrics` 3 462 B; replay 714 B, 0 dropped; RSSI −66 |
| 2026-12-28 | 2026.10.2 | esp32-32 rig, flat (before flash) | since power-on the same evening | 164 464 B | not noted | `/metrics` 7 213 B; RSSI −48 |
| 2026-12-28 | **2026.12.2** | esp32-32 rig, flat (ESP32-C3) + full diagnostics package, **flashed OTA** 18:32 (hash 0xba2190b0; first 12.2 OTA 18:30) | ~1 min after boot | 167 696 B | 114 688 B | static RAM 118 884 B (37.0%), flash 1 201 310 B (65.5%); `/metrics` 7 758 B; replay 1 472 B, 0 dropped |
| 2026-12-28 | 2026.11.3 | esp32-14 Salon (before flash) | since 2026-12-15 | 164 480 B | 155 648 B | PSRAM free 816 776 B; `/metrics` 8 639 B; RSSI −57 |
| 2026-12-28 | **2026.12.2** | esp32-14 Salon (ESP32-S3), **flashed OTA (PROD)** 18:35 (hash 0xabc5a8dc) | ~1 min after boot | 173 856 B | 163 840 B | HA not connected at that moment (old `api_key`), so not comparable yet; PSRAM free 817 168 B; static RAM 137 707 B (40.3%), flash 1 305 363 B (33.2%); `/metrics` 8 969 B; replay 1 181 B, 0 dropped; RSSI −57, channel 11 |
| 2026-12-28 | 2026.11.3 | esp32-07 Sewage (before flash) | 6.4 d; median of 3 days | 165 244 B | 114 688 B | `/metrics` 8 903 B; RSSI −56 |
| 2026-12-28 | **2026.12.2** | esp32-07 Sewage (ESP32-C3), **flashed OTA (PROD)** 18:39 (hash 0x68ec4e6a) | ~1 min after boot | 169 544 B | 114 688 B | static RAM 116 270 B (36.2%), flash 1 175 018 B (64.0%); `/metrics` 8 899 B, same series; replay 1 124 B, 0 dropped; RSSI −54, channel 6 |
| 2026-12-28 | 2026.11.3 | esp32-05 Shades_WinterGardenUpp (before flash) | since 2026-12-13 | 195 548 B | 110 592 B | RSSI −75 |
| 2026-12-28 | **2026.12.2** | esp32-05 Shades_WinterGardenUpp, **flashed OTA (PROD)** 18:41 (hash 0xc7727d85) | ~1 min after boot | 198 572 B | 110 592 B | static RAM 66 816 B (37.0%), flash 1 324 775 B (72.2%); `/metrics` 10 198 B; replay 1 633 B, 0 dropped; RSSI −75, channel 11 |
| 2026-12-28 | **2026.12.2** | esp32-32 rig, flat, Arduino 4.0.0 build (test before esp32-36), **flashed OTA** 18:49 (hash 0x7ea55802) | ~1 min after boot | 166 684 B | 114 688 B | −1.0 kB heap vs the ESP-IDF build of 18:32; static RAM 119 000 B (37.0%), flash 1 226 478 B (66.8%) |
| 2026-12-28 | 2026.11.3 | esp32-36 Garage_Gate (before flash) | ~4.3 d (last reset: task watchdog) | 171 048 B | 114 688 B | `/metrics` 5 880 B; RSSI −75 |
| 2026-12-28 | **2026.12.2** | esp32-36 Garage_Gate (ESP32-C3, Arduino 4.0.0), **flashed OTA (PROD)** 18:51 (hash 0xfd730dbf) | ~1 min after boot | 172 204 B | 114 688 B | static RAM 116 026 B (36.1%), flash 1 201 776 B (65.5%); `/metrics` 6 220 B; replay 1 117 B, 0 dropped; RSSI −75, channel 11 |
| 2026-12-28 | 2026.11.3 | esp32-06 Garden_Gateway (before flash) | ~9.3 d | 212 768 B | 110 592 B | `/metrics` 6 072 B; RSSI −69 |
| 2026-12-28 | **2026.12.2** | esp32-06 Garden_Gateway, TX 10 dB, **flashed OTA (PROD)** 18:53 (hash 0x1e231080) | ~1 min after boot | 213 300 B | 110 592 B | static RAM 58 172 B (32.2%), flash 1 115 627 B (60.8%); `/metrics` 6 409 B; replay 1 240 B, 0 dropped; RSSI −68, channel 6 |
| 2026-12-28 | **2026.12.2** | esp32-41 Test32s3nano, flat (ESP32-S3 N16R8 MINI Nano, `0_DEV/esp32s3mininano_dev.yaml`, hash 0xad82c83b), **first flash over USB** | ~1 min after boot | 198 820 B | 180 224 B | PSRAM free 7 377 520 B; static RAM 123 773 B (36.2%), flash 1 063 277 B (13.1% of 8 126 464); RSSI −49, channel 11 |
| 2026-12-28 | **2026.12.2** | esp32-41 Test32s3nano, + `flash_chip: generic`, **flashed OTA** (hash 0x25b1972d) | ~1.5 min after boot | 203 304 B | 188 416 B | static RAM 118 865 B (34.8%), flash 1 058 253 B (13.0%): −4 908 B RAM, −5 024 B flash, heap +4.5 kB vs the row above; PSRAM free 7 377 600 B; `/metrics` 5 212 B; replay 728 B, 0 dropped; RSSI −49, channel 11 |
| 2026-12-28 | **2026.12.2** | esp32-07 Sewage (ESP32-C3), + Haba Pump Minutes, Blower Time, Pump Time, **flashed OTA (PROD)** 20:00 (hash 0xebf571a7) | ~1 min after boot | 169 364 B | 114 688 B | static RAM 116 486 B (36.3%), flash 1 175 592 B (64.1%): +216 B RAM, +574 B flash vs the 18:39 build; `/metrics` 8 911 B; replay 879 B, 0 dropped; RSSI −55 |
| 2026-12-28 | **2026.12.2** | esp32-07 Sewage, Reg 2002 internal, **flashed OTA (PROD)** 20:06 (hash 0xc9a885fe) | ~1 min after boot | 169 452 B | 114 688 B | static RAM 116 486 B (36.3%), flash 1 175 560 B (64.1%); `/metrics` 8 639 B; replay 879 B, 0 dropped; RSSI −55 |
| 2026-12-28 | **2026.12.2** | esp32-41 Test32s3nano (ESP32-S3 N16R8 MINI Nano), same build as the OTA row above (hash 0x25b1972d), no flash | 3 h 15 min of uptime (22:59, no restart since the OTA boot at 19:44) | 203 704 B | 188 416 B | heap +400 B vs ~1.5 min after boot, max block unchanged; with one web client attached (75 s) 203 208–203 264 B / 184 320 B; PSRAM free 7 377 600 B, `/metrics` 5 212 B, loop time 17–20 ms, chip 37.8–38.8 °C, RSSI −47…−51, channel 11; Loki: no warnings or reconnects since that boot. Not scraped by Prometheus (target name `esp32-41f.nam` does not resolve), so no continuous heap trend |
| 2026-12-29 | 2026.12.2 | esp12f-10 Office, **day check** | 23.2 h since flash, min–max | 31 328–33 976 B | 25 048–28 784 B | `/metrics` 4 079 B; medians and baseline: `ESPHOME_2026.12.0.md`, day check of the 2026-12-28 flashes |
| 2026-12-29 | 2026.12.2 | esp32-14 Salon, **day check** | 22.2 h since flash, min–max | 173 280–174 656 B | 163 840 B | `/metrics` 8 969 B; medians and baseline: `ESPHOME_2026.12.0.md`, day check of the 2026-12-28 flashes |
| 2026-12-29 | 2026.12.2 | esp32-06 Garden_Gateway, **day check** | 21.9 h since flash, min–max | 205 056–214 236 B | 110 592 B | `/metrics` 6 409 B; medians and baseline: `ESPHOME_2026.12.0.md`, day check of the 2026-12-28 flashes |
| 2026-12-29 | 2026.12.2 | esp32-07 Sewage, **day check** | 20.7 h since flash, min–max | 160 384–170 432 B | 114 688 B | `/metrics` 8 643 B; medians and baseline: `ESPHOME_2026.12.0.md`, day check of the 2026-12-28 flashes |
| 2026-12-29 | 2026.12.2 | esp32-05 Shades_WinterGardenUpp, **day check** | 22.1 h since flash, min–max | 191 040–202 004 B | 110 592 B | `/metrics` 10 358 B; medians and baseline: `ESPHOME_2026.12.0.md`, day check of the 2026-12-28 flashes |
| 2026-12-29 | 2026.12.2 | esp32-36 Garage_Gate, **day check** | 22.0 h since flash, min–max | 136 768–173 464 B | 114 688 B | `/metrics` 6 220 B; medians and baseline: `ESPHOME_2026.12.0.md`, day check of the 2026-12-28 flashes |

**2026-12-28: esp12f-10 and -15 reflashed on 2026.12.2 (rows above). Readings after ≥ 2 h of uptime: esp12f-10, esp32-05, -06, -07, -14 and -36 done 2026-12-29 (rows above); still open for esp12f-15, esp32-30, -32, -36f and esp12f-26f.** Earlier: esp12f-10 Office: flashed 2026-12-13 on 2026.11.3 (rows above). **Open: record heap and `/metrics` again after ≥ 2 h of uptime** (also for -15/-25/-21/-11, whose first samples were taken right after boot). The `loop_time` of ~7.9 s on -11/-21 is the first sample after boot (it includes setup and the Wi-Fi connect); later samples are back to 18–24 ms. -21 and -11 were reflashed at 10:51 with `fast_connect: false` (rows above).

## Experiment: boot log buffer (2026-11-21, esp12f-29)

`logger: boot_log_buffer_size: 2kB`, `boot_log_level: INFO`, and `logger.replay_boot_logs:` in `mqtt: on_connect:` (temporary copies of the includes, removed afterwards).

- Replay called directly in `on_connect` publishes nothing: the MQTT log callback publishes only when the client is `is_connected()`, which is not yet true inside the backend `on_connect` callback. With `- delay: 3s` before the action it works.
- Result in Loki (`logs.nam`, `{mqtt_node="esp12f-29"}`): "Replaying boot logs (666 bytes used, 0 lines dropped)" followed by 12 lines stamped `@<ms>` from `Log initialized @8742ms` to `wifi Connected @12638ms`. Pre-network lines of the current boot, as intended.
- Cost: +2 044 B static RAM (the 2 kB buffer plus bookkeeping), +1 324 B flash. Free heap −2 040 B, max block unchanged. On Office this cancels the whole 11.0 RAM saving.
- Decision pending: consider 1 kB, or `boot_log_level: WARN` (default), or rollout to ESP32 only. 666 B used by INFO capture on the rig suggests 1 kB is enough for INFO on a small config; Office has more setup lines.
- Pipeline follow-up (2026-11-21): Larry's `mqtt_logger` change on `ppi41` verified in Loki: replayed lines have `level=info` and corrected timestamps (boot start = marker time − `uptime_ms`). Buffer use on the rig after the marker: 719 B of 2 kB, 0 lines dropped, which supports trying 1 kB for INFO on small configs (Office not measured).
- esp32-30 (2026-11-21): same buffer/delay/marker recipe works on ESP-IDF. Replay in Loki: 12 lines `@141ms`..`@4051ms` with `level=info` (a `warning` line keeps `level=warning`), corrected timestamps (boot ≈ 20:34:27.84, `@141ms` stamped 20:34:27.983), `Replaying boot logs (869 bytes used, 0 lines dropped)`. 869 B used on ESP32 (more setup lines than the ESP8266 rig's 719 B), so 1 kB is tight there; on ESP32 the 2 kB cost is negligible, so ESP32 rollout is cheap and ESP8266 is the open question.
