# SOP: ESPHome Version Upgrade

Procedure for upgrading ESPHome in this repo, updating the component inventory, and reflashing devices.

---

## Overview

This directory contains:
- `COMPONENTS.md` — inventory of all components used in the repo (updated on each upgrade cycle)
- `ESPHOME_<version>.md` — impact analysis for a specific ESPHome version
- `SOP_upgrade.md` — this file

---

## Step 1: Check Current Version

```bash
cd ~/dev/esphome_scripts
source .venv/bin/activate
esphome version
```

Or use the helper script:

```bash
bash check_esphome_version.sh
```

If the installed version matches the latest available: nothing to do.

---

## Step 2: Upgrade ESPHome

```bash
# Activate venv
source .venv/bin/activate

# Upgrade
pip install -U esphome

# Verify
esphome version
```

Or use the helper script with auto mode:

```bash
bash check_esphome_version.sh --auto
```

### Refresh the override symlink farm (mandatory after every pip upgrade)

The repo ships a local override of the esp32 component (NVM/FRAM, PR#14119) as a symlink farm under `esphome-overrides/`, where every sibling file symlinks to the pip-installed esp32 component and only `preferences.h` + `preference_backend.h` are real patched files. The farm is pinned to the version it was last built against — a new ESPHome release can **add** files to the esp32 component (e.g. 2026.5.0 added `hal.h`/`hal.cpp` in the HAL split), and a stale farm will be missing them, breaking **every ESP32 build that uses the override** with a `fatal error: ... No such file or directory`.

```bash
bash esphome-overrides/refresh.sh
```

This re-symlinks all current sibling files and re-checks the two patched headers against upstream. Watch the output:

- **No warning** → upstream `preferences.h`/`preference_backend.h` are unchanged; the patches still apply, nothing to do.
- **`⚠ upstream <file> CHANGED`** → upstream moved a patched file; manually rebase the local patch per `SOP_pr14119_refresh.md` before compiling.

---

## Step 3: Update COMPONENTS.md

Scan the repo and update `upgrade/COMPONENTS.md` to reflect the current state:

1. Check platforms in use: `grep -r "^esp32:\|^esp8266:" 2_PROD/ --include="*.yaml" -l`
2. Check min_version pins: `grep -rn "esphome_min_version" --include="*.yaml" . | grep -v ".esphome"` (device pins) and the board-level default in `includes/board_*.yaml` (`min_version: ${esphome_min_version | default(...)}`)
3. Update the **ESPHome Version** table in `COMPONENTS.md`:
   - Set "Installed in `.venv`" to the new version
   - Update "Last used to flash" to the previous version
4. Update the **Snapshot date** field

---

## Step 4: Create Version Impact File

Create `upgrade/ESPHOME_<new_version>.md` (copy from the previous version file as a template).

Research the changelog for the new version:
- Official changelog: `https://esphome.io/changelog/<version>/`
- GitHub releases: `https://github.com/esphome/esphome/releases`

Populate sections:
1. **Breaking Changes** — list anything that requires config edits; include grep commands to find affected files
2. **New Features Worth Exploring** — rate by relevance (★★★ high / ★★ medium / ★ low) based on what this repo actually uses
3. **Positive Fixes** — stability/performance improvements, no action required
4. **Devices to Reflash** — prioritized list with reason

---

## Step 5: Pre-Flight Checks

Before reflashing any device, run the breaking change checks from the new impact file:

```bash
cd ~/dev/esphome_scripts

# Standard checks (update these based on the new impact file)
grep -rn "trigger_id" --include="*.yaml" . | grep -v ".esphome"
grep -rn "FlushResult" --include="*.yaml" . | grep -v ".esphome"
grep -rn "\.raw_state" --include="*.yaml" . | grep -v ".esphome"
```

Fix any matches before proceeding.

---

## Step 6: Compile and Test (Dry Run)

Compile without flashing to catch YAML/config errors:

```bash
esphome compile 2_PROD/<device>.yaml
```

If compile fails: fix the error, re-check breaking changes section.

---

## Step 7: Smoke-Test on Reference Rigs (mandatory before any PROD flash)

**Always** flash the new ESPHome version onto the reference rig of a chip family and observe behavior **before** flashing any PROD device of that family. Each rig gates only its own family:

| Rig | Gates | Notes |
|-----|-------|-------|
| `esp12f-29` | every ESP8266 PROD device | test rig and upgrade gate in one |
| `esp32-30` | every ESP32 PROD device | basic rig, does not cover S3/C3 |
| `esp32-31` | `esp32-35` Pump only | holds the FRAM; built from the pinned copy `~/dev/esphome_scripts_2026.5.3` (`./build_esp32-31.sh`), like the Pump |
| `esp32-32` | nothing | experiments only (currently RS485/Haba receive-only decoder), not part of the upgrade path |

```bash
# ESP8266 rig — esp12f-29
esphome -s devicename esp12f-29 -s updates 30s -s room Test -s mqtt_location measures -s mqtt_room test run 0_DEV/esp12f_dev.yaml

# ESP32 rig — esp32-30
esphome -s devicename esp32-30 -s updates 1min -s room Test32 -s mqtt_location measures -s mqtt_room test32 -s room2 Test32b -s mqtt_location2 measures -s mqtt_room2 test32b run 0_DEV/esp32_dev.yaml
```

Observe on each rig: clean boot, no panic / Guru Meditation, no reset loop, sensors report. Only proceed to PROD devices of a chip family once its rig is healthy. If a rig is unreachable or busy, document the skip in the impact file (carryover note).

If a rig surfaces an upstream behavior/quirk that is not this version's fault and may recur across versions (e.g. a web_server frontend glitch), record it in `KNOWN_ISSUES.md` rather than the per-version impact file, so future cycles don't re-investigate it.

---

## Step 8: Flash Devices

Flash in priority order from the impact file. Start with lowest-risk devices to validate the process.

```bash
# OTA flash (device must be online)
esphome run 2_PROD/<device>.yaml --device <ip_address>

# USB flash (first-time or recovery)
esphome run 2_PROD/<device>.yaml
```

After each flash:
- Verify device appears in Home Assistant
- Check logs: `esphome logs 2_PROD/<device>.yaml --device <ip_address>`
- Monitor for 2–3 minutes for crashes or reboots

---

## Step 9: Mark Device as Done

In the impact file (`ESPHOME_<version>.md`), update the **Devices to Reflash** table:
- Change priority to `Done` once reflashed and verified

---

## Directory Structure

```
upgrade/
├── SOP_upgrade.md          ← this file
├── COMPONENTS.md           ← repo component inventory (updated each cycle)
├── ESPHOME_2026.12.0.md    ← impact file for 2026.12.0 (covers 2026.11.3 → 2026.12.2)
└── ESPHOME_<next>.md       ← created on next upgrade
```

---

## Notes

- Keep only the last 2–3 version impact files; older ones can be archived or deleted.
- `COMPONENTS.md` is a living document — update it whenever a new component is added to any device config.
- The `check_esphome_version.sh` script can be run on cron or at shell startup to get notified of new versions.

## Maintenance Policy

All configs in the repo are kept up to date with every ESPHome upgrade — including include files and device configs for components or hardware not currently in active use. This ensures the whole setup compiles cleanly and nothing bitrotates.

## Dev vs Prod Workflow

- **Small changes / upgrades**: edit directly in `2_PROD/`, flash with the alias (e.g. `esp10`).
- **Large changes / experiments**: copy the config to `0_DEV/`, make changes there, flash using the `dev` alias (e.g. `esp10dev`) to test on the physical device without touching the production config. Once validated, apply the changes to `2_PROD/` and remove the `0_DEV/` copy.
