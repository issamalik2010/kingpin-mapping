# Kingpin Mapping Skill

An Agent Skill and standalone validation toolkit for authoring, converting, compiling, lighting, and verifying **Kingpin: Life of Crime** levels (`.map` and `.bsp`) using **TrenchBroom**, **ericw-tools 2.0** (`qbsp`, `vis`, `light`, `bsputil`), stock Kingpin 1.21, MH Community Patch, and KPX.

## Contents

- [`SKILL.md`](SKILL.md) — Core mapping requirements, compile pipelines, and quick-reference troubleshooting for AI coding agents and mappers.
- [`references/ericw-tools.md`](references/ericw-tools.md) — Compiler flags, lighting keys (`_bouncestyled`, `_minlight`, `_dirt`), `.wal_json` bounce metadata, and detail entities.
- [`references/kingpin-engine-and-flags.md`](references/kingpin-engine-and-flags.md) — Kingpin `SURF_*` and `CONTENTS_*` bitmasks, `worldspawn` keys, `IBSP` v38 vs KPX `QBSP` v38 limits, TGA/skybox specs, and audited legacy tutorial errata.
- [`references/kingpin-modes-and-tricks.md`](references/kingpin-modes-and-tricks.md) — Game mode entities (DM, TDM, Bagman, Crash), proven Boiler Room mapping techniques, and VIS/PVS debugging.
- [`scripts/check_kingpin_map.py`](scripts/check_kingpin_map.py) — Zero-dependency Python CLI for pre-compile `.map` linting, post-compile `.bsp` verification, and skybox shell wrapping.

## Installing the skill

Clone or copy this repository into your agent's skills directory (for example `~/.agents/skills/kingpin-mapping` or `~/.gemini/config/skills/kingpin-mapping`), or install it via a skills CLI pointing to `the-boiler-room/kingpin-mapping`.

## Using the validator directly

Requires Python 3.9+ (standard library only, no third-party packages):

```powershell
# Pre-compile .map and loose asset lint
python -B scripts/check_kingpin_map.py check-map path\to\main\maps\mymap.map --gamedir path\to\main

# Post-compile .bsp verification (add --kpx for KPX extended QBSP limits)
python -B scripts/check_kingpin_map.py check-bsp path\to\main\maps\mymap.bsp

# Wrap unsealed open geometry in a structural skybox shell
python -B scripts/check_kingpin_map.py wrap-skybox in.map out.map --sky sr --pad 256
```
