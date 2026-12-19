---
name: kingpin-mapping
description: Author, convert, fix, compile, light, and validate Kingpin: Life of Crime maps (.map/.bsp) using TrenchBroom, ericw-tools 2.0 (qbsp, vis, light, bsputil), stock Kingpin 1.21, MH Community Patch, and KPX. Use when creating or porting levels to Kingpin, fixing leaks, skyboxes, lighting, surface/content flags, textures, or validating .map and .bsp files.
---

# Kingpin Mapping

## Source Authority Order

Always resolve conflicting advice in strict descending order:

1. **Highest — `ericw-tools` 2.0 docs** (`qbsp`, `vis`, `light`, `bsputil`, `bspx`): authoritative for compiler flags, detail entities, `.wal_json`, and lighting behavior.
2. **Boiler Room TrenchBroom Guide, 5 Map Writeups, Kingpin Source/SDK (`qfiles.h`, `GameConfig.cfg`)**: authoritative for Kingpin-specific entity fields, bitmasks, limits, MH Patch / KPX differences, and practical tricks.
3. **Lowest — `hypov8` legacy tutorials (audited)**: older Q3Radiant / `kpbsp` / `kpvis` / `kprad` / Wally workflows are superseded. Only retain verified renderer/naming/VIS principles; see the errata table in [kingpin-engine-and-flags.md](references/kingpin-engine-and-flags.md).

---

## Non-Negotiable Kingpin Map Requirements

Check every item below before compiling or releasing a level:

- **Sealed World Hull:** Structural (non-`detail`, non-`translucent`, non-entity) `worldspawn` brushes must completely enclose every interior point and entity with zero gaps to the void. Compile with `qbsp -leaktest`; if a leak occurs, inspect the `.pts`/`.lin` file in TrenchBroom (`File -> Load Point File`).
- **Skybox (`SURF_SKY` `0x4` + `worldspawn "sky"`):** Open-air areas must be sealed by structural brushes using `SURF_SKY` (`0x4`) on inward faces and `SURF_NODRAW` (`0x80`) on hidden exterior faces. Set `worldspawn` `"sky"` to a stock set (`sr` default, `pv`, `st`, `ty`, `rc`, `cp`, `hl`) or a custom `<name>` supplying all **7** TGAs in `main/env/`: `<name>{rt,bk,lf,ft,up,dn}.tga` plus `<name>winrefl.tga`. Kingpin ignores Q2's `skyrotate`/`skyaxis`. Keep sky clipping polygons simple (`<= 62` vertices after clipping; `> 64` can overflow).
- **Valid Spawns & Mode Entities:** Include at least one `info_player_start` (SP / solo testing via `map <name>`) and `info_player_deathmatch` (DM/TDM). For Bagman, place `dm_safebag` and `dm_cashspawn` — **`dm_cashspawn` MUST set `"type"` to `"cashroll"` or `"cashbag"`** (omitting `"type"` causes a NULL-pointer crash in the SDK). Follow canonical Bagman team colors (Team 1 / `style 1` Dragons = Red/Black; Team 2 / `style 2` Nikki's Boyz = Yellow/Olive) and set `worldspawn` `"message"` using `"Level Name\nAuthorName"`.
- **Image-Inspection Safety (Agent Tooling):** **Never call `read_file` directly on raw `.tga` or `.pcx` files** (raw `.tga` headers can be misidentified as Windows `.ico`, poisoning the turn). Always convert `.tga`/`.pcx` textures, screenshots, or thumbnails to `.png` or `.jpg` via Python Pillow first before visually inspecting them.
- **Map Format & Export Hygiene:** Author with `// Game: Kingpin` and `// Format: Quake2 (Valve)` (`"Version" "220"` on `worldspawn`). **Always enable `Strip TrenchBroom specific entity properties`** (`stripTbProperties: true`) on export; unstripped `_tb_*` keys break stock Kingpin and older mods (Crash, CTF).
- **Strict Naming & Map Prefixes:** Use strictly **lowercase**, **no spaces**, and **no hyphens (`-`)** for `.map`/`.bsp` filenames and texture paths/names (uppercase texture names trigger `MAX_GLTEXTURES` kicks on vanilla Kingpin). Beware engine-enforced filename prefixes: `bar_`, `office_` (disables weapons), `pawn_` (forces Pawn-o-matic).
- **Textures & Bounce Color:** World TGAs are 24-bit RGB or 32-bit RGBA darkened ~50% (`0–127` RGB) to offset Kingpin's overbright renderer. For alpha TGAs, fill fully transparent pixels with black or edge-matched RGB to prevent halos, and never reuse the same texture name both with and without `SURF_ALPHA` (`0x1000`). Include `.wal` (built with `IMG2WAL`, not Wally) or `ericw-tools` `.wal_json` (`"color": [r, g, b]`) alongside TGAs so radiosity bounce light is colored instead of white.
- **Lighting Pitfalls:**
  - Set `"_bouncestyled" "0"` on `worldspawn` (ericw defaults to `1`, which severely drops Kingpin FPS).
  - Set `"_dirt" "1"` on `worldspawn` for clean ambient occlusion.
  - **`_minlight` uses `0..1` in Q2/Kingpin mode** (not `0..255` — values `> 1` wash out the entire map).
  - On MH Patch 11+ and KPX, set surface flag **`trans light` (`0x10000`)** on `alpha`/`trans33`/`trans66`/`wndw33`/`wndw66` world faces so they receive world lighting instead of rendering fullbright.
- **THE `tin` LEAK TRAP (`0x02000000`):** Kingpin's `tin` (`SURF_SNOW`, bit 25) collides with Quake 2 Remastered's `SURF_ALPHATEST`. In `ericw-tools 2.0 alpha 8+`, any brush face with `0x02000000` set is treated as non-sealing detail — **causing leaks and failing to block portals**. Never apply `tin` (`0x02000000`) to hull-sealing structural brushes.
- **Token & Engine Caps:** Keep every quoted entity key and value `<= 127` bytes (`COM_Parse` limit). Keep lit face lightmap `(extent_s/16 + 1) * (extent_t/16 + 1) <= 867` (`Error: Bad s_blocklights size`). Stock renderer clips at near `4` / far `4096` units, and caps `lightflare` at `127` and directional model lights (`junior` + dynamic `light`) at `512`.
- **Release Companions (`txt/` & `pics/`):** Ship a community write-up in `main/txt/<mapname>.txt` and a post-game map-vote thumbnail in `main/pics/<mapname>.pcx` (`192×128` 8-bit indexed PCX v5, 1px `(255, 255, 255)` or `(221, 221, 221)` outer border, 1px `(167, 170, 167)` inner border, `<= 253` interior colors, palette index `255` = `(255, 0, 255)` strictly unused). See [kingpin-modes-and-tricks.md](references/kingpin-modes-and-tricks.md) for water, smoke/steam, audio, clipping, and glass framing standards.

---

## Standard Compile Pipeline (`ericw-tools 2.0`)

Replace `<tools>` with your `ericw-tools` 2.0 folder (e.g. `<ericw-tools-dir>`) and `<map>` with `"<kingpin_dir>\main\maps\<name>.map"`. Always include `-defaultpaths 0` (plus `-gamedir`/`-basedir`/`-path` if compiling outside the game root):

- **Fast dev test:**
  1. `"<tools>\qbsp.exe" -defaultpaths 0 -leaktest -nocolor -q2bsp <map>`
  2. `"<tools>\vis.exe" -defaultpaths 0 -nostate -nocolor -fast <map>`
  3. `"<tools>\light.exe" -defaultpaths 0 -emissivequality low -gate 0.01 -nocolor <map>`
- **Standard compile:**
  1. `"<tools>\qbsp.exe" -defaultpaths 0 -leaktest -nocolor -q2bsp <map>`
  2. `"<tools>\vis.exe" -defaultpaths 0 -nostate -nocolor <map>`
  3. `"<tools>\light.exe" -defaultpaths 0 -extra4 -emissivequality low -gate 0.01 -nocolor <map>`
- **Final bake:** Change `-emissivequality low` to `-emissivequality high`.
- **Fast entity-only iteration (`bsputil`, < 1s, zero recompile):** When tuning non-light entities (`target_splash`, `props_steam_machine`, `target_speaker`, `func_timer`, `dm_safebag`, spawns, `trigger_push` speed/angles), patch the compiled BSP's entity lump directly without re-running `qbsp`/`vis`/`light`:
  1. `"<tools>\bsputil.exe" --extract-entities <map.bsp>` (writes `<map.ent>`)
  2. Edit `<map.ent>` (keep `<map.map>` in sync!)
  3. `"<tools>\bsputil.exe" --replace-entities <map.ent> <map.bsp>`
- **KPX Extended (`QBSP` v38):** Replace `-q2bsp` with `-qbism` for maps exceeding vanilla `IBSP` limits (note `-q2bsp` auto-upgrades unless `-noallowupgrade` is passed; KPX requires `kp_extlimits_world 1` if exceeding vanilla caps).

---

## Automated Validation & Skybox Helper

Use [scripts/check_kingpin_map.py](scripts/check_kingpin_map.py) (zero third-party dependencies) before and after compiling:

- **Pre-compile `.map` + asset lint:**
  `python -B scripts/check_kingpin_map.py check-map <path\to\map.map> [--gamedir <main_dir>] [--strict-vanilla]`
  Checks map header, unstripped `_tb_*` keys, `>127`-byte tokens, `worldspawn` keys (`sky`, `_bouncestyled`, `_minlight <= 1.0`), missing spawns, `dm_cashspawn` `type`, `props_steam_machine` `1..10` range, `target_splash` `sounds 8` `deadticks >= 2`, silent/non-looping/attenuated-loop `target_speaker` traps, non-detail `tin` (`0x02000000`), `CONTENTS_PROJECTILECLIP` (`0x4000`), bare `CONTENTS_LADDER`, uppercase/opaque-alpha texture collisions, skybox 7-TGA set, loose TGA brightness/format/missing `.wal` or `.wal_json`, and `pics/<map>.pcx` voting thumbnail spec (when present).
- **Post-compile `.bsp` verification:**
  `python -B scripts/check_kingpin_map.py check-bsp <path\to\map.bsp> [--kpx]`
  Verifies `IBSP` v38 vs `QBSP` v38 limits, missing VIS/LIGHT lumps, entity tokens, texinfo flags, sky polygon edge counts (`<= 62`), and exact per-face lightmap extent `(w * h <= 867)`.
- **Wrap unsealed open geometry in a skybox shell:**
  `python -B scripts/check_kingpin_map.py wrap-skybox <in.map> <out.map> [--sky sr] [--pad 256] [--add-spawn]`
  Encloses open geometry in 6 non-overlapping structural skybox walls (`SURF_SKY` inward, `SURF_NODRAW` outward) and ensures `"sky"` + `"_bouncestyled" "0"` are present.

---

## Troubleshooting Quick Reference

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| Map leaks despite solid outer walls | Brush uses `tin` (`0x02000000`), `window`/`mist`/`detail`, or tiny grid gap | Remove `tin` from structural brushes; load `.pts`/`.lin` leak line; ensure hull brushes are structural |
| Entire map is blindingly over-lit | `_minlight` set > `1.0` (e.g. Q1-style `55`) | Keep `worldspawn` `"_minlight"` in `0..1` (`0.05`–`0.25`) |
| Severe FPS drops in Kingpin with dynamic/styled lights | `_bouncestyled` defaulted to `1` in `light` | Set `"_bouncestyled" "0"` on `worldspawn` |
| Alpha/glass world brushes appear fullbright | Missing `trans light` (`0x10000`), or stock 1.21 engine | Set `SURF_TRANSLIGHT` (`0x10000`) for MH11+/KPX; use `func_wall` `spawnflags 32` for stock 1.21 |
| `Error: Bad s_blocklights size` | Lit surface lightmap `(w * h) > 867` | Split brush or raise texture scale (`qbsp -subdivide` default `240` also helps) |
| Client kicked (`MAX_GLTEXTURES`) or missing textures | Uppercase letters/spaces in texture or map names | Rename all textures and maps strictly lowercase with underscores |
| Radiosity bounce light is pure white | Missing `.wal` or `.wal_json` metadata for TGAs | Generate `.wal` via `IMG2WAL` or add `.wal_json` `"color"` sidecars |
| Ladder brush doesn't grab player | `CONTENTS_LADDER` (`0x20000000`) set alone | Pair with `CONTENTS_PLAYERCLIP` (`0x10000` -> `0x20010000`) |
| Crash when loading Bagman map, or safebag floats in mid-air | `dm_cashspawn` missing `"type"`, or `dm_safebag` (`MOVETYPE_NONE`) placed too high | Set `"type" "cashroll"`/`"cashbag"` on `dm_cashspawn`; set `dm_safebag` origin to exact `Z = floor_z + 15` |
| Extreme `vis` times or HOM glitches | Non-axis props structural, or `CONTENTS_PROJECTILECLIP` (`0x4000`) used | Mark complex geometry `detail` / `func_detail*`; remove `projectileclip` (`0x4000`) |
| Players swim up waterfalls or get stuck underwater unable to fire | Waterfall uses `CONTENTS_WATER` (jump-swim beats `CURRENT_DOWN`) or deep combat water | Use `CONTENTS_MIST` (`0x40`) on non-swimmable falls; keep main combat lanes dry or shallow |
| Waterfalls flow upwards or crawl too slowly | `SURF_FLOWING` moves pixels in `+U` at `32` texels/sec (`gl_warp.c`) | Set `U = (0, 0, -1)` for downward falls and raise flow-axis scale (`4.5×`–`14×`) with denser vertical foam streaks |
| Water overrides glass window behind it, or grate smears skybox | Translucent glass touches water (OpenGL alpha sort), or `SURF_ALPHA` grate faces void/skybox | Leave `>= 12–16u` air gap + single-sided glass + real 3D opaque mullions; use recessed solid channels + 3D steel cross-bars instead of alpha grates over void |
| Flowing water or cashdrop looks ungrounded | Waterfall/geyser starts/stops in mid-air or bare floor, or cashdrop hole shows void | Cap every stream with real nozzles/scuppers/recessed drains + floor/outfall grates; enclose spawner openings with dark back walls & hoppers |
| Smoke (`target_splash` `sounds 8`) looks invisible or too faint | `TE_SFXSMOKE2` hardcodes a `1.8s` fade-in (`deadticks < 2` suppresses draw) | Start slightly lower with low `fxdensity` (`3`–`5`) and `deadticks 6`–`10`, or raise unclamped `alphalevel` (`16`–`18`) |
| `props_steam_machine` invisible from dry deck or resets size | Origin below water vis-plane (PVS-culled) or `thudsurf`/`thudsnd > 10` (clamps to `5`) | Keep origin above water plane and keep `thudsurf`/`thudsnd` in `1..10` |
| Invisible snag near wall corner or ceiling bonk on vertical push | Clip ramp juts past wall corner, or lateral `trigger_push` catches `72u` player head early | Keep clip ramps strictly inside wall edges; run vertical lift until feet clear lip before lateral push |
| Looped ambient/water speaker silent, cuts off, or only audible up close | Stock `world/mov_watr.wav` is 0 bytes; looped `spawnflags 1` hardcodes `0.003` attenuation (~`413u` max) | Audit stock WAVs; for >413u reach, drive two crossfaded triggered speakers (`attenuation 2`) via staggered `func_timer`s (`pausetime 0` & `wait/2`) |
| Window textures show cut-off pane slivers | `pvglass` panes (`pv_g6` `32×32`, `pv_g8` `32×64`) unanchored or skylight split by floor grid | Keep skylights unsplit and snap glass brushes to whole pane counts anchored at brush edges |
| Vanilla `IBSP` limits exceeded | Planes/verts/faces/leafs > `65536` or brushes > `8192` | Simplify/detail geometry, or compile `-qbism` for KPX |

---

## Reference Guides

- **Compiler flags, lighting keys, `.wal_json`, and detail entities:** [ericw-tools.md](references/ericw-tools.md)
- **Kingpin bitmasks, `worldspawn`, limits, TGA/skybox specs, and hypov8 errata:** [kingpin-engine-and-flags.md](references/kingpin-engine-and-flags.md)
- **Game mode entities, proven Boiler Room mapping tricks, and VIS/PVS debugging:** [kingpin-modes-and-tricks.md](references/kingpin-modes-and-tricks.md)
