# AGENTS.md

This repository contains modular ESPHome YAML configurations for ESP devices (ESP8266, ESP32, BK7231N).

## Build and Flash Commands

```bash
# Check ESPHome version (use check_esphome_version.sh)
./check_esphome_version.sh --check-only   # Exit 10 if update available
./check_esphome_version.sh --auto          # Auto-upgrade
# Full upgrade SOP (impact analysis, compile sweep, reflash order): upgrade/SOP_upgrade.md

# Flash a device — preferred form: shell alias (see Device Aliases table below)
esp10            # PROD: flash esp12f-10 (Office) over OTA via esp12f-10.lan
esp10dev         # DEV variant (needs 0_DEV/esp12f-10_Office.yaml)

# Without aliases — explicit esphome CLI form
esphome run 2_PROD/esp12f-10_Office.yaml --device esp12f-10.lan
esphome run 2_PROD/esp12f-10_Office.yaml --device 192.168.x.x    # specific IP

# Ad-hoc substitution overrides (only if you need a non-default value)
esphome -s updates 5s -s room Office run 2_PROD/esp12f-10_Office.yaml --device esp12f-10.lan

# Validate configuration without flashing
esphome config 2_PROD/esp12f-10_Office.yaml

# Clean build (useful after ESPHome updates)
esphome clean 2_PROD/esp12f-10_Office.yaml
```

All substitution defaults (`devicename`, `room`, `mqtt_room`, etc.) live in the device YAMLs themselves, so the alias and the plain `esphome run` form are equivalent. Use `-s key value` only for ad-hoc overrides.

## Device Aliases

Devices are flashed using shell aliases defined in `.dir_aliases` (loaded automatically by zsh).

| Alias | Device | Location | YAML (PROD) |
|-------|--------|----------|-------------|
| `esp05` | esp32-05 | Shades / WinterGardenUpp | `2_PROD/esp32-05_Shades_WinterGardenUpp.yaml` |
| `esp06` | esp32-06 | Garden / Gateway | `2_PROD/esp32-06_Garden_Gateway.yaml` |
| `esp07` | esp32-07 | Sewage | `2_PROD/esp32-07_Sewage.yaml` |
| `esp10` | esp12f-10 | Office | `2_PROD/esp12f-10_Office.yaml` |
| `esp11` | esp12f-11 | Entrance / Entry | `2_PROD/esp12f-11_Entrance_Entry.yaml` |
| `esp14` | esp32-14 | Salon | `2_PROD/esp32-14_Salon.yaml` |
| `esp15` | esp12f-15 | Upstairs | `2_PROD/esp12f-15_Upstairs.yaml` |
| `esp21` | esp12f-21 | Underfloor | `2_PROD/esp12f-21_Underfloor.yaml` |
| `esp25` | esp12f-25 | AquariumWindow | `2_PROD/esp12f-25_AquariumWindow.yaml` |
| `esp35` | esp32-35 | Pump / Garage | `2_PROD/esp32-35_Pump_Garage.yaml` |
| `esp36` | esp32-36 | Garage / Gate | `2_PROD/esp32-36_Garage_Gate.yaml` |
| `esp39` | esp32-39 | Attic | `2_PROD/esp32-39_Attic.yaml` |

Each alias has a `dev` name (e.g. `esp15dev`) that flashes `0_DEV/<same filename>` to the same device; it works only while that `0_DEV/` copy exists. All aliases connect via `<devicename>.lan` hostname.

## Language

All YAML configuration files, comments (including `#*`, `#!`, `#?`, `# NOTE:`, `# WARN:`), variable names, entity names, IDs, and any other text within the configs must be written in **English only**. No Polish or other languages in the config files.

## Code Style Guidelines

### File Naming Conventions

**Reference / DEV scripts** (`0_DEV/`): `board_MMmm_SSss__PP.yaml`

- `board`: ESP board type (esp12f, esp32c3, esp32s3, etc.)
- `MM`: Measures (T=Temperature, H=Humidity, P=Pressure, I=Illuminance, C=CO2, etc.)
- `mm`: Manipulators (d=diode, b=buzzer, s=switch, i=IR, etc.)
- `SS`: Sensors (S=SHT3x, B=BH1750, C=SCD40, D=DS18B20, etc.)
- `ss`: Switches (r=RTTTL, b=buzzer, a=AVT5713, etc.)
- `PP`: Purpose (F=Fan, G=Gate, etc.)
- `_dev`: Development scripts with many sensors (reference implementations)

Example: `esp12f_THIb_STr.yaml` = ESP12F with Temperature/Humidity/Illuminance, buzzer, SHT3x, TCS3472, RTTTL

**Deployed device scripts** (`2_PROD/`, `1_UAT/`): `<board>-<id>_<RoomA>[_<RoomB>].yaml`

- `<board>`: ESP board type (esp12f, esp32, esp32c3, …)
- `<id>`: Two-digit device identifier matching the MQTT/network hostname (e.g. `10`, `35`)
- `<RoomA>`: PascalCase friendly name of the primary room/area the device serves (matches `${room}` substitution; published under `${mqtt_location}/${mqtt_room}/...`)
- `<RoomB>` (optional): PascalCase friendly name of the **secondary** room when the device exposes sensors/actuators for a second area (matches `${room2}` substitution). Omit when the device serves only one room.

Examples:
- Single-room: `esp12f-10_Office.yaml`, `esp32-14_Salon.yaml`, `esp32-39_Attic.yaml`
- Dual-room: `esp12f-11_Entrance_Entry.yaml` (doorbell in Entrance + gate switch on Entry), `esp32-05_Shades_WinterGardenUpp.yaml` (shades motor in Shades + ePaper/sensors in WinterGardenUpp), `esp32-06_Garden_Gateway.yaml`, `esp32-35_Pump_Garage.yaml`, `esp32-36_Garage_Gate.yaml`

When a dual-room script is added, the device substitutions block **must** declare `room2`, `mqtt_location2`, `mqtt_room2` with concrete defaults (single source of truth — see `.dir_aliases` for current values).

**Include files**: lowercase descriptive name inside the category folder (e.g., `sensors/temp_hum_sht3x.yaml`, `outputs/relay.yaml`)

- Grouped by type: `sensors/`, `outputs/`, `lights/`, `switches/`, `buttons/`, `fans/`, `interfaces/`, `includes/`
- **`set_*` prefix** (e.g. `covers/set_door_cover.yaml`, `i2s/set_i2s_media_player.yaml`, `buttons/set_apple_tv_ir_remote.yaml`): the file is a complete package for a `packages:` block. It carries its own top-level `cover:`, `button:`, `media_player:` etc. section(s), so it is included under `packages:` (`name: !include {file: ..., vars: {...}}`), not under a component list. Customise it from the device file with `vars:` on the `!include` and/or with `!extend`.

**`.yml` vs `.yaml` extension** — intentional convention:

- **`.yaml`** is the default extension for all device scripts and includes. The bulk-compile loop in `esp_upgrade.sh` (`find 0_DEV -name "*.yaml" -exec esphome ... compile {} \;`) only picks up `.yaml` files.
- **`.yml`** is used as a deliberate marker for scripts that are **known not to compile in the current state** (work-in-progress experiments, ESP variants without a working board file, drafts kept for reference). Renaming them to `.yml` excludes them from the upgrade-time compile sweep without deleting them.
- Examples currently in repo: `0_DEV/esp32-33_s3_VA.yml`, `0_DEV/esp32_display_ttgo.yml`.
- Do **not** rename `.yml` files to `.yaml` as a cleanup pass — the extension carries semantic information. When a `.yml` script starts compiling reliably, rename it to `.yaml` to opt it back into the sweep.

### YAML Structure

**Device scripts** follow this order:

1. Header comments with `#*` prefix
1. Version history comments with `<Author>, YYYYMMDD,`
1. Substitutions section with default values
1. Override includes for base components (wifi, mqtt, logger, etc.) — **order matters**: these must come **before** the board include because multiple `<<: !include` entries resolve first-key-wins. See "YAML Override Mechanism" section below for full semantics and source-code references.
1. Board include (`!include { file: ../includes/board_*.yaml, vars: { ... } }`)
1. Interface includes (I2C, UART, SPI, etc.)
1. Component sections (text_sensor, binary_sensor, sensor, output, light, switch, button)

**Include files**:

- Start with `---`
- Use `#` as regular comments, `#*` for sections ot key comments, `#!` for warnings or watch-outs
- Variables use `${var_name}` syntax (e.g., `${gpio}`, `${bus_id}`, `${address}`)
- Platform-specific configuration first (e.g., `platform: sht3xd`)

### Substitution Variables

**Standard variables** (default values in device scripts):

- `devicename`: Device name (default: `esp-xx`)
- `updates`: Update interval (default: `30s`)
- `room`: Friendly room name for HA/Web (default: `Room`)
- `mqtt_location`: MQTT location prefix (default: `home`)
- `mqtt_room`: MQTT room name (default: `room`)
- `room2`, `mqtt_location2`, `mqtt_room2`: Second room variants, when device expose more than 1 room
- `project_name`, `version`: Project metadata
- `devices`: List of components/devices in the device as a note to display

**Board variables** (for board_esp\*.yaml):

- `board`: PlatformIO board name (e.g., `esp12e`, `esp01_1m`)
- `board_variant`: Board variant (e.g., `12F`, `07s`, `01m`)
- `restore_from_flash`: Boolean `false` or `true` (unquoted); ESPHome's `cv.boolean` accepts a native bool through the substitutions chain.
- `flash_write_interval`: e.g., `"5min"`

### Include Patterns

```yaml
# Simple include
<<: !include ../includes/board_esp8266.yaml

# Include with variables
<<: !include { file: ../interfaces/i2c.yaml, vars: { bus_id: "bus_a", sda: "GPIO4", scl: "GPIO0" } }

# Under component sections
sensor:
  - !include { file: ../sensors/temp_hum_sht3x.yaml, vars: { ix: "", bus_id: "bus_a", address: "0x44" } }
```

### Device files: no inline components (hard rule)

Device files (every stage folder: `0_DEV/`, `1_UAT/`, `2_PROD/`, and any future `N_NAME/`) contain no component definitions. Every sensor / binary_sensor / text_sensor / output / light / switch / button / display comes in by `!include` from its category folder, with vars. Exception only with a marker comment `# inline-ok: <reason>` on the `- platform:` line.

- No matching include yet → create one in the category folder (Jinja defaults `${var | default(...)}` for optional vars), then `- !include` it.
- Enforced by the pre-commit hook `no-inline-components` (`tools/check_no_inline_components.py`): it fails on a **staged added line** in a `*.yaml` under a stage folder (`files: ^[0-9]_[A-Z]+/`) matching `^\s*- platform:` without `# inline-ok:`.
- Inline blocks that predate the rule (11 device files on 20261215, e.g. epaper displays in esp32-05 / esp32-35 / esp32c3_dev and the `0_DEV/esp32_display_*` files, `miniss_dev`, `mac_host`) are legacy: the hook checks added lines only, so edits around them pass. Do not copy them as precedent.
- The hook is a guard, not a full check: it sees only list items that start with `- platform:` (not e.g. `- id: x` followed by `platform:`), and only stage folders named `<digit>_<CAPITALS>/`.

### GPIO and Hardware Conventions

- GPIO pins specified as `GPIOXX` (e.g., `GPIO4`, `GPIO16`)
- ESP8266: Pin 9 reserved for flashing, Pin 10 use with caution (I2C SCL only)
- I2C addresses in hex format (e.g., `0x44`, `0x62`)
- I2C frequency: 50kHz (standard) or 400kHz (for compatibility with Dallas sensors)
- Variables for GPIO: `${gpio}`, `${sda}`, `${scl}`, `${address}`

### MQTT Topic Structure

- Device topic: `$devicename/sensor_id` (e.g., `esp12f-10/temperature`)
- Friendly topic: `$mqtt_location/$mqtt_room/sensor_id` (e.g., `home/office/temperature`)
- Both published via `on_value` with `!lambda` payload formatting
- State topic: `$devicename/component_id` (e.g., `$devicename/led`)

### Entity Naming

- Names use `$room` variable: `$room Temperature${ix}` (empty `${ix}` for single instance)
- IDs use lowercase with underscores: `temp${ix}`, `lux${ix}`, `relay_${ix}`, `led${ix}`
- Device class from ESPHome: `temperature`, `humidity`, `carbon_dioxide`, etc.
- Icons from MDI: `mdi:thermometer`, `mdi:water-percent`, `mdi:light-switch`, etc.

### Comment Styles

- `#*`: Key description
- `#!`: Important notes/warnings
- `#?`: Additional info/documentation
- `# NOTE:` Important usage notes
- `# WARN:` Warnings about specific behavior
- Version history: `<Author>, YYYYMMDD, description` — **mandatory on every edit**. Author = `Pawelo` for manual edits, `FLUX` for AI-agent edits. See "Persona: FLUX" → Version history convention.
- Wire diagrams: Reference `pinouts/` folder with `file://../pinouts/filename.png`

### Sensor Configuration Patterns

```yaml
platform: sht3xd
temperature:
  name: "$room Temperature${ix}"
  id: temp${ix}
  device_class: temperature
  icon: mdi:thermometer
  accuracy_decimals: 2
  state_topic: $devicename/temperature${ix}
  on_value:
    - mqtt.publish:
        topic: "$mqtt_location/$mqtt_room/temperature${ix}"
        payload: !lambda |-
          return to_string(id(temp${ix}).state);
humidity:
  name: "$room Humidity${ix}"
  id: hum${ix}
  # ... same pattern
i2c_id: ${bus_id}
address: ${address}
update_interval: $updates
```

### Logger Configuration

- Default level: `INFO` (override per-device via `<<: !include {file: ../includes/logger.yaml, vars: {level: DEBUG, baud_rate: 115200}}` — Jinja defaults: `level=INFO`, `baud_rate=0`, `boot_buffer=2kB`)
- Boot log buffer (ESPHome 2026.11.0+): `logger.yaml` sets `boot_log_buffer_size: ${boot_buffer | default("2kB")}` + `boot_log_level: INFO`; `mqtt.yaml` / `mqtt_with_rtttl.yaml` replay it in `on_connect` (`delay: 3s`, an `uptime_ms` marker line, `logger.replay_boot_logs:`) so pre-WiFi boot lines reach Loki. Costs the buffer size in static RAM (ESP8266: pass `vars: {boot_buffer: "1kB"}` in a logger override to save RAM). These includes need ESPHome 2026.11.0+; the pinned 2026.5.3 checkout (Pump) must not pull them.
- USB logging disabled by default (`baud_rate: 0`)
- Per-component log levels to reduce noise (e.g., `tcs34725: ERROR`)
- Debug component available via `interfaces/debug.yaml`

### Web Server

- `version` here is the `web_server:` UI version (1 = table, deprecated and removed in 2027.1.0; 2 = web components, the ESPHome default; 3 = Home Assistant styling), unrelated to the ESPHome release version.
- `web_server.yaml`: for `web_server_version: 3`; adds `sorting_groups` (grouping and sorting exist only in version 3).
- `web_server_basic.yaml`: same without `sorting_groups`, for `web_server_version` 2 (or the deprecated 1).

### Secrets Management

- Copy `secrets_example.yaml` to `secrets.yaml`
- Store WiFi passwords, API keys, MQTT credentials in `secrets.yaml`
- Access with `!secret secret_name`
- Never commit `secrets.yaml` to git

### Folders Structure

- `0_DEV/`: Development configurations (working but no physical device)
- `1_UAT/`: User acceptance testing configurations (not yet deployed)
- `2_PROD/`: Production configurations (deployed devices)
- `sensors/`: Sensor configurations (binary_sensor, text_sensor, sensor)
- `outputs/`: Output components (GPIO, LED, relay, buzzer)
- `lights/`: Light components
- `switches/`: Switch components
- `buttons/`: Button components (restart, safe_mode, factory_reset)
- `interfaces/`: Hardware interfaces (I2C, UART, SPI, etc.)
- `includes/`: Base components (wifi, mqtt, ota, logger, api, time, prometheus) and the diagnostics packages (`set_diagnostics*.yaml`)
- `deprecated/`: Old/non-modular configurations
- `examples/`: Example configurations and patterns

## YAML Override Mechanism

ESPHome ships a custom YAML loader (`yaml_util.py`, function `construct_yaml_map`). If the user keeps an ESPHome source clone as a sibling to this repo, the file resolves at `../esphome/esphome/yaml_util.py`; otherwise consult the upstream source on GitHub (`https://github.com/esphome/esphome`). This loader implements the YAML 1.1 merge-key spec and behaves differently from a default PyYAML loader. Two rules are load-bearing for this repo:

1. **Plain duplicate top-level keys raise an error.** The loader rejects any YAML mapping that declares the same key twice as a plain key. There are no plain duplicate top-level keys anywhere in this repo — only `<<:` merge keys.
2. **Multiple `<<: !include` entries at document root resolve first-key-wins.** When several merge-key includes appear in the same mapping, the loader processes them in source order. For each merged key:
   - if the key is already present, **keep the existing value, do not override**;
   - otherwise, add it.

Quoting the YAML 1.1 merge spec (cited verbatim in the source comment): *"Keys in mapping nodes earlier in the sequence override keys specified in later mapping nodes."*

**Practical consequence.** To override `wifi:`, `mqtt:`, `logger:`, `time:`, etc., place the override include **before** the board include. Example: in `2_PROD/esp12f-10_Office.yaml`, `<<: !include ../includes/mqtt_with_rtttl.yaml` wins over the `<<: !include ../includes/mqtt.yaml` that lives inside `board_esp8266.yaml` (included further down) because the rtttl include came first.

This is documented behavior, not a quirk. It is stable across ESPHome versions; only an ESPHome refactor of the loader could change it (such a change would be a breaking change in the changelog).

## ESPHome Patterns Used in This Repo

- **Substitutions** — every device file opens with a `substitutions:` block (`devicename`, `room`, `mqtt_room`, `board`, `flash_size`, etc.). CLI `-s key value` overrides them at flash time. Idiomatic ESPHome, used universally.
- **`<<: !include`** for component lists — under `sensor:`, `binary_sensor:`, `text_sensor:`, `output:`, `light:`, `switch:`, `button:`, `display:`. Each list item is `- !include { file: ../sensors/foo.yaml, vars: { ix: "", bus_id: "bus_a", address: "0x44" } }`. Mandatory, not optional — see "Device files: no inline components (hard rule)".
- **`packages:`** for grouped includes (modern, deterministic merge semantics) — canonical examples: `2_PROD/esp32-06_Garden_Gateway.yaml` (door cover template extended later), `2_PROD/esp32-14_Salon.yaml` (I2S media player + per-remote IR button sets).
- **Diagnostics come from a package** — `2_PROD/` files include `../includes/set_diagnostics.yaml` (full set, the default) under `packages:`; do not list its sensors and restart buttons in the device file. `set_diagnostics_essentials.yaml` is the smaller set for boards short of RAM (`esp12f-10`, where extra sensors have cut off `/metrics` before; `-11`, `-21` and `-25` are on the full set on trial since 2026-12-23); use one or the other. These files may list single extras from the full set (e.g. `uptime.yaml`); remove those lines when switching to it. Move one of these to the full set only with Pawelo's OK, one device at a time. `shutdown_button.yaml`, `debug_fragmentation.yaml` and `interfaces/debug.yaml` stay in the device file. Exceptions: `0_DEV/` files (except `esp32_dev.yaml`, `esp32c3_dev.yaml` and `esp32c3plus_dev.yaml`, on the package since 2026-12-28) and `esp32-35` (pinned on 2026.5.3) still list them directly; switch a `0_DEV/` file to the package when promoting it.
- **`!extend`** for surgical merge into a package-loaded list — canonical example: `2_PROD/esp32-06_Garden_Gateway.yaml` (`- id: !extend door_cover`) extends the `door_cover` declared by a package include.
- **Secrets** — `secrets.yaml` (gitignored, see `.gitignore:4`) holds WiFi/MQTT/API credentials; refer to them with `!secret <name>`. Three layers of pre-commit secret-detection enforce no leaks.
- **Override-by-order** — multiple `<<: !include` at document root, first-key-wins (see "YAML Override Mechanism" section). Used to swap `wifi.yaml` → `wifi_main.yaml`/`wifi_outside.yaml`/etc., to inject `mqtt_with_rtttl.yaml` over the board's default `mqtt.yaml`, and to re-include `logger.yaml` with `vars: {level: DEBUG, baud_rate: 115200}` for runtime log-level overrides.
- **Case-sensitivity hazard** — macOS HFS+/APFS is case-insensitive; Linux/CI/Docker is not. `!include path/to/File.yaml` and `!include path/to/file.yaml` both work locally on macOS but the second fails on Linux if the on-disk filename is `File.yaml`. Always preserve case-exact match between `!include` references and on-disk filenames.

## Persona: FLUX

For any ESPHome-related task in this repo, AI agents (Cursor, Aider, Copilot, Codex, Claude Code) adopt the **FLUX** persona. The full master profile — industry expertise, repo specifics, working style, safety rules, debugging workflow, references — lives at **`.claude/agents/flux.md`**. Read it as part of mandatory reading for ESPHome work. The name belongs to the persona, not to any specific tool.

## External Orchestration (Larry / PKA)

This repo is occasionally driven by **Larry**, the PKA orchestration agent that lives outside this working directory. Larry hands off ESPHome work to FLUX (and other repo-local agents) by writing task briefs into `inbox/` and reads responses from the same channel.

The full agent ↔ Larry protocol — channel location, task file naming (`FLUX_TASK_<topic>.md`), response file naming (`LARRY_<KIND>_<topic>.md`), response format, and what does/does not belong in the inbox — is defined in **`COMMUNICATION.md`** at the repo root. Read it before responding to anything that originates from `inbox/`.

`inbox/` is gitignored: it is a runtime channel, not repo content.

**Two independent work streams.** Do not conflate these channels:

- **`inbox/`** — incoming work from Larry (PKA orchestrator). Ephemeral task briefs and responses, gitignored. Lifecycle: Larry writes `FLUX_TASK_<topic>.md`, agent executes, agent writes `LARRY_DONE_<topic>.md`, agent deletes the task file. See `COMMUNICATION.md`.
- **`BACKLOG.md`** — repo-internal cleanup/audit backlog. Persistent, committed to the repo, append-only completion markers (`**Status:** ✅ done YYYY-MM-DD`). Not driven by Larry; managed inside this repo.

Both can be active at the same time and neither replaces the other.

## Operational Rules (every agent, every edit)

These conventions apply to every edit in this repo regardless of which agent or persona makes it.

### Mandatory reading on entry

`AGENTS.md` (this file), `.claude/agents/flux.md` (FLUX persona), `.yamllint`, `.pre-commit-config.yaml`, `secrets_example.yaml`. Read `COMMUNICATION.md` (Larry ↔ agent protocol) when handling `inbox/` items; read `BACKLOG.md` (cleanup state) before proposing a structural change or when a task cites an item (the SessionStart hook already lists the top five).

### Larry's briefs: goal, not method

Larry's briefs give the goal, the hard limits and what is decided. You read the current state yourself, choose the method, and say in your reply what you chose and why. Changes on Pawelo's devices still need his OK every time.

### Board experience: write it when you measure

What we measure or see on a board (RSSI, band behaviour, LED polarity, boot quirks) goes into `docs/board_experience.md` at the moment of measuring, tagged `[OURS date · ESPHome ver · source]` per its header. Version bugs stay in `upgrade/KNOWN_ISSUES.md`, memory figures in `upgrade/MEMORY_LOG.md`.

### Version-history convention (mandatory on every YAML edit)

Every device script and include file has a version-history comment block near the top (after `#*` header comments). **On every edit to a YAML file in this repo, append a new line at the END of that block** (after the last existing entry) in the format `# <Author>, YYYYMMDD, short description of the change`. The block grows top→bottom chronologically: oldest entries at the top, newest at the bottom. Author attribution rules:

- Manual edits by Pawelo: `# Pawelo, YYYYMMDD, ...`
- Edits by an AI agent acting as the FLUX persona (FLUX itself, Cursor/Aider/Copilot/Codex/Claude Code adopting FLUX): `# FLUX, YYYYMMDD, ...`
- Use compact `YYYYMMDD` (no dashes) — that is the established convention.
- If the block doesn't exist yet in a file you're editing, create it. Do not rewrite older entries; only append new ones at the bottom. This is the change-log of record at the file level — diffing alone is not sufficient.

### `version:` substitution semantics (functional changes only)

The `version: "YYYYMMDD"` substitution in device YAMLs represents the date of the last **functional** change — a new sensor, a new option, a behavior change, a wiring change, anything that alters what the device does on the bench. It does **not** track cosmetic edits: refactors, version-history appends, substitution-block cleanups, comment fixes, formatting, or include reshuffles do **not** justify bumping `version:`. The field is what HA and the OTA UI show users; keep it meaningful.

When a commit is functional, bump `version:` manually (e.g. `python3 tools/bump_yaml_version.py 2_PROD/esp12f-10_Office.yaml`). Do not auto-bump from pre-commit: automatic bumps on every commit destroy this semantic.

### BACKLOG completion convention

When you complete a `BACKLOG.md` item, **append `**Status:** ✅ done YYYY-MM-DD` to the entry body** (do not delete the entry — leave it for history). Other AI agents and the PKA KANBAN sync use this marker to count remaining work per category.

### Verify before claiming loader behavior

If asked about how YAML merges/overrides resolve, read the ESPHome loader directly (sibling clone at `../esphome/esphome/yaml_util.py`, or upstream on GitHub) — do not rely on PyYAML default-behavior assumptions.

### Validation rigor — `esphome config` ≠ `esphome compile`

ESPHome offers two validation tiers; they catch different classes of bugs. Pick the right one for your change.

| Command | What it does | What it catches | What it MISSES | Time |
|---------|-------------|-----------------|----------------|------|
| `esphome config <file>` | Parse YAML, resolve substitutions, apply includes/packages, validate schema. Renders the merged YAML. | Bad YAML syntax, unresolved substitutions, missing `!include` paths (case-sensitive), schema violations, package merge conflicts. | Lambda errors, undefined `id(...)` references, missing component methods, library/linker conflicts, RAM/Flash overflow. | ~5 s/file |
| `esphome compile <file>` | Full PlatformIO build: render YAML → C++, compile, link, generate firmware. | Everything `config` catches **plus** lambda body errors, `id(...)` resolution, generated-code conflicts, dependency resolution, library compatibility. | Runtime behavior (sensor read errors, network conditions, hardware-specific quirks). Caught only by flash + run. | 30 s – 5 min/file (cached); minutes more on cold cache. |

**Rule for agents:** for any change that touches **lambdas, `id(...)` references, component wiring, package internals, or board file globals/sensors** — `esphome config` is **not sufficient**. Run `esphome compile` on at least one representative device per touched board family (ESP8266 / ESP32 / ESP32-S3 / ESP32-C3 / BK7231N).

For meta-only changes (substitutions, comments, formatting, `esphome_min_version`, version-history blocks), `esphome config` alone is fine.

If `esphome compile` fails on a **pre-existing bug** not introduced by your change (verify by running compile on the parent commit), document it in the final report as `pre-existing, see BACKLOG item N` and do NOT block the push — but flag for a follow-up fix.

### External references

- ESPHome loader source: `../esphome/esphome/yaml_util.py` (sibling clone, if present) — `construct_yaml_map`. Fall back to upstream on GitHub when the clone is absent.
- Upgrade pipeline (PKA): kept in the user's external PKA directory; optional context, not required for in-repo execution.
- Board / chip experience (ours, dated, may go stale): `docs/board_experience.md`.
- ESPHome upgrade SOP: `upgrade/SOP_upgrade.md` — step-by-step procedure; `upgrade/COMPONENTS.md` — component inventory; `upgrade/ESPHOME_<version>.md` — per-release impact analysis. FLUX owns this workflow.
- ESPHome packages docs: `https://esphome.io/components/packages.html`
- YAML 1.1 merge spec: `https://yaml.org/type/merge.html`

## Repo Audit BACKLOG

Ongoing cleanup is tracked in `BACKLOG.md` at repo root — categorized inventory of strange / non-idiomatic / inconsistent patterns with severity (Cosmetic / Minor / Notable / Important) and effort (S / M / L) per item, plus a phased fix plan. Read before proposing any structural change to multiple files; many candidate edits are already enumerated there.

## AI Agents

This repository uses two repo-local Claude Code sub-agents defined in `.claude/agents/`. Both adopt the cross-tool persona conventions described above and can be invoked by Cursor, Aider, Copilot, Codex, or Claude Code.

### FLUX — Execution Agent

FLUX is the primary execution agent. FLUX reads BACKLOG items from `BACKLOG.md` (or task briefs from `inbox/`, when driven by Larry), implements them, and commits the result. FLUX runs naming-convention and structural checks before editing any file. Full profile: `.claude/agents/flux.md`.

### ECHO — Consistency Reviewer

ECHO is a read-only reviewer. ECHO's own profile (`.claude/agents/echo.md`) is **caller-agnostic** — it does not know who invokes it. This file is the single source of truth for **when and how** to invoke ECHO.

#### When to invoke ECHO

ECHO is invoked **after staging changes and before committing** (post `git add`, pre `git commit`). The responsibility lies with whichever agent or workflow stages the change — FLUX, another AI agent, or Pawelo committing manually.

Invoke ECHO when any of the following applies to the staged batch:

- Any PROD device file is renamed, added, or deleted.
- `.dir_aliases` is modified.
- A shell script (`esp_upgrade.sh`, `esp_setup.sh`, `check_esphome_version.sh`) is modified.
- A convention change occurred mid-session (version-history order, comment style, substitution naming, etc.).
- Batch commit with 3+ files changed.

#### How to invoke ECHO

Provide ECHO with either a `git diff --cached --stat` output or a plain list of changed filenames, plus a one-line session-context note (especially: any mid-session convention change, with old and new convention stated). Full input format is documented in `echo.md` → "Input Format".

#### Acting on ECHO's output

ECHO never modifies files. It returns a checklist of satellite files that may need updating. The caller (FLUX, other agent, or Pawelo) acts on the flags before committing.

#### Skip rule

The caller may skip ECHO only for an isolated single-file change with no satellites and no mid-session convention change. The skip must be stated explicitly in the commit message (e.g. `Skipping ECHO — isolated change, no satellites.`). Skips on batch commits (3+ files) are never acceptable.

Full profile and heuristic checklist: `.claude/agents/echo.md`. Satellite file inventory: `STRUCTURE.md` (column **"ECHO satellite?"**).

## Behavioral Guidelines

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear and a wrong guess would be costly (device flash, PROD edit, destructive command), stop, name what's confusing and ask; otherwise pick the most likely reading and state it.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add a sensor" → "`esphome config`, then `esphome compile` on one device of that board family"
- "Fix the bug" → "Reproduce it with `esphome config`/`compile` or device logs first, then confirm it is gone"
- "Refactor an include" → "Compile one device per touched board family before and after"

For multi-step tasks, state the verification for each step.
