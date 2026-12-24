# Kingpin Mapping Skill

An Agent Skill, standalone CLI toolkit, and Valve-220 prefab library for authoring, converting, compiling, lighting, and verifying **Kingpin: Life of Crime** levels (`.map` and `.bsp`) — preferring **Blender (`MapModelTools v0.2.0`)** by default (with full **TrenchBroom** support when requested) — using **ericw-tools 2.0** (`qbsp`, `vis`, `light`, `bsputil`), stock Kingpin 1.21, MH Community Patch, and KPX.

## Contents

- [`SKILL.md`](SKILL.md) — Core mapping requirements, 4-stage production workflow, compile pipelines, and quick-reference troubleshooting for AI coding agents and mappers.
- [`references/level-production-pipeline.md`](references/level-production-pipeline.md) — Multi-stage mapping workflow (Research, Concept, Rough Execution, and Fine Execution) with review gates.
- [`references/level-design-principles.md`](references/level-design-principles.md) — Architectural craft, Romero rules, Kingpin spatial metrics, singleplayer plausibility, noir contrast, and Deathmatch/Bagman balance.
- [`references/ericw-tools.md`](references/ericw-tools.md) — `qbsp`, `vis`, `light`, and `bsputil` compiler flags, lighting keys (`_bouncestyled`, `_minlight`, `_dirt`, `-addmin`), noir spotlight and translucent glass recipes, `.wal_json` bounce metadata, and detail entities.
- [`references/kingpin-engine-and-flags.md`](references/kingpin-engine-and-flags.md) — Kingpin `SURF_*` and `CONTENTS_*` bitmasks, `worldspawn` keys, `IBSP` v38 vs KPX `QBSP` v38 limits, TGA/skybox specs, and audited legacy tutorial errata.
- [`references/kingpin-modes-and-tricks.md`](references/kingpin-modes-and-tricks.md) — Singleplayer, Deathmatch, Bagman, and Crash entity checklists, rotating doors and valves, proven Boiler Room mapping techniques, and axial/angled `HINT` VIS optimization.
- [`references/kingpin-stock-catalog.md`](references/kingpin-stock-catalog.md) — Stock 52-map catalog, Xatrix entity presets, verified stock audio/texture inventories, and prefab index.
- [`references/prefab_catalog.csv`](references/prefab_catalog.csv) — Offline bounding-box and anchor catalog covering all 245 prefabs.
- [`prefabs/`](prefabs/) — 245 compiler-verified Quake2 Valve-220 `.map` modules across 7 categories (`gameplay`, `industrial`, `interiors`, `lighting`, `urban`, `vehicles`, `warehouse`).
- [`scripts/`](scripts/) — Portable Python 3.9+ CLI tools:
  - [`check_kingpin_map.py`](scripts/check_kingpin_map.py) — Pre-compile `.map` and spatial/asset linter, post-compile `.bsp` validator, and skybox shell wrapper.
  - [`kp_prefab.py`](scripts/kp_prefab.py) — List, inspect, catalog, and stamp Valve-220 prefabs with automatic UV, angle, and targetname rewriting.
  - [`kp_assets.py`](scripts/kp_assets.py) — Search stock/custom textures and sounds, and audit compiled BSP dependencies.
  - [`kp_release_prep.py`](scripts/kp_release_prep.py) — Build compliant `192x128` 8-bit voting `.pcx` thumbnails, `.wal_json` bounce sidecars, and `txt/<map>.txt` readmes.
  - [`kp_capture.py`](scripts/kp_capture.py) — Config-safe automated live screenshot QA runner for KPX/Kingpin (backs up and restores user configs automatically).
- **Full native Blender level authoring & standalone converter:** [`the-boiler-room/mapmodeltools`](https://github.com/the-boiler-room/mapmodeltools) (`v0.2.0`) — Complete TrenchBroom-parity Kingpin/Q2 mapping inside Blender `3.6`–`4.3+` (entity, `worldspawn`, `ericw-tools`, 32-flag face & UV inspectors, parent-child multi-brush entities, overlays, leak loader, prefab stamping, and 1-click Compile & Play) plus standalone Windows GUI and CLI tools (`.obj`, `.blend`, `.map`, `.bsp` in Valve-220 and Standard Q2 formats).

## Installing the skill

Clone or copy this repository into your agent's skills directory (for example `~/.agents/skills/kingpin-mapping` or `~/.gemini/config/skills/kingpin-mapping`), or install it via a skills CLI pointing to `the-boiler-room/kingpin-mapping`.

## Using the scripts directly

Requires Python 3.9+ (four scripts use only the Python standard library; `kp_release_prep.py make-pcx` and `kp_capture.py` TGA conversion use Pillow when installed):

```powershell
# Pre-compile .map and loose asset lint
python -B scripts/check_kingpin_map.py check-map path\to\main\maps\mymap.map --gamedir path\to\main

# Post-compile .bsp verification (add --kpx for KPX extended QBSP limits)
python -B scripts/check_kingpin_map.py check-bsp path\to\main\maps\mymap.bsp

# Wrap unsealed open geometry in a structural skybox shell
python -B scripts/check_kingpin_map.py wrap-skybox in.map out.map --sky sr --pad 256

# Browse, inspect, or stamp a Valve-220 prefab
python -B scripts/kp_prefab.py list --category industrial
python -B scripts/kp_prefab.py inspect kp_ind_boiler_unit
python -B scripts/kp_prefab.py stamp kp_ind_boiler_unit --into mymap.map --at 256 128 0 --yaw 90

# Audit BSP texture and sound dependencies
python -B scripts/kp_assets.py audit-bsp path\to\main\maps\mymap.bsp --gamedir path\to\main
```
