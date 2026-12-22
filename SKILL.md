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

## Recommended 4-Stage Level Production Workflow

For any new map or major rebuild, follow [level-production-pipeline.md](references/level-production-pipeline.md) (skip earlier stages only for narrow fixes or straight ports):

1. **Research:** Ground the setting in real photos, aerial/street views, film/TV stills, and walkthrough videos, and audit matching Kingpin stock textures/prefabs.
2. **Concept (`Review Gate 1`):** Render 3–5 specific eye-level concept images (`image-generator` / Nano Banana) plus a 2D top-down layout & progression blueprint; iterate with the user before building brushwork.
3. **Rough Execution (`Review Gate 2`):** Build a sealed, simply textured playable blockout with working progression, doors, AI/territories, and fast base lighting (`vis -fast`, `light -addmin`); compare shapes/mood against the concept art and get user sign-off on flow, scale, and density before detailing.
4. **Fine Execution:** Add architectural depth, catalog-verified prefabs, `lightflare`s, scripts/cutscenes, `HINT`/clip optimization, and final `-extra4 -addmin` colored radiosity, auditing finished eye-level views closely against the concept art.

---

## Non-Negotiable Kingpin Map Requirements

Check every item below before compiling or releasing a level:

- **Sealed World Hull:** Structural (non-`detail`, non-`translucent`, non-entity) `worldspawn` brushes must completely enclose every interior point and entity with zero gaps to the void. Compile with `qbsp -leaktest`; if a leak occurs, inspect the `.pts`/`.lin` file in TrenchBroom (`File -> Load Point File`).
- **Skybox (`SURF_SKY` `0x4` + `worldspawn "sky"`):** Open-air areas must be sealed by structural brushes using `SURF_SKY` (`0x4`) on inward faces and `SURF_NODRAW` (`0x80`) on hidden exterior faces. Set `worldspawn` `"sky"` to a stock set (`sr` default, `pv`, `st`, `ty`, `rc`, `cp`, `hl`) or a custom `<name>` supplying all **7** TGAs in `main/env/`: `<name>{rt,bk,lf,ft,up,dn}.tga` plus `<name>winrefl.tga`. Kingpin ignores Q2's `skyrotate`/`skyaxis`. Keep sky clipping polygons simple (`<= 62` vertices after clipping; `> 64` can overflow).
- **Valid Spawns, Titles & Mode Entities:** Include at least one `info_player_start` (SP / solo testing via `map <name>`) and `info_player_deathmatch` (DM/TDM). For Bagman, place `dm_safebag` and `dm_cashspawn` — **`dm_cashspawn` MUST set `"type"` to `"cashroll"` or `"cashbag"`** (omitting `"type"` causes a NULL-pointer crash in the SDK). Follow canonical Bagman team colors (Team 1 / `style 1` Dragons = Red/Black; Team 2 / `style 2` Nikki's Boyz = Yellow/Olive). Set `worldspawn` `"message"` using the two-character `\n` escape (`"Level Name\nAuthorName"`, **never** a raw CR/LF newline, which wipes line 1 in the console; keep SP titles concise `<= 22` bytes to avoid `Com_sprintf` autosave buffer overflow).
- **Singleplayer AI, Economy & Progression:** Hostile `cast_group >= 2` NPCs do **not** attack on sight on standalone maps unless wired through `ai_territory`, `ai_event_hostile`, or triggers (`cast_use` / `localteam`); give idle guards looping `path_corner_cast` patrols, name **every** friendly `cast_group 1` character, keep breakable props clear of non-hostile NPCs, put SP weapons inside breakable crates, set explicit `"currentcash"` on cashbags/enemies, and vary progression beyond key-and-door loops. See [kingpin-modes-and-tricks.md](references/kingpin-modes-and-tricks.md).
- **Image-Inspection Safety (Agent Tooling):** **Never call `read_file` directly on raw `.tga` or `.pcx` files** (raw `.tga` headers can be misidentified as Windows `.ico`, poisoning the turn). Always convert `.tga`/`.pcx` textures, screenshots, or thumbnails to `.png` or `.jpg` via Python Pillow first before visually inspecting them.
- **Map Format & Export Hygiene:** Author with `// Game: Kingpin` and `// Format: Quake2 (Valve)` (`"Version" "220"` on `worldspawn`). **Always enable `Strip TrenchBroom specific entity properties`** (`stripTbProperties: true`) on export; unstripped `_tb_*` keys break stock Kingpin and older mods (Crash, CTF).
- **Strict Naming & Map Prefixes:** Use strictly **lowercase**, **no spaces**, and **no hyphens (`-`)** for `.map`/`.bsp` filenames and texture paths/names (uppercase texture names trigger `MAX_GLTEXTURES` kicks on vanilla Kingpin). Beware engine-enforced filename prefixes: `bar_`, `office_` (disables weapons), `pawn_` (forces Pawn-o-matic).
- **Textures & Bounce Color:** World TGAs are 24-bit RGB or 32-bit RGBA darkened ~50% (`0–127` RGB) to offset Kingpin's overbright renderer. For alpha TGAs, fill fully transparent pixels with black or edge-matched RGB to prevent halos, and never reuse the same texture name both with and without `SURF_ALPHA` (`0x1000`). Include `.wal` (built with `IMG2WAL`, not Wally) or `ericw-tools` `.wal_json` (`"color": [r, g, b]`) alongside TGAs so radiosity bounce light is colored instead of white.
- **Lighting & Atmosphere Pitfalls:**
  - Aim for Kingpin's **low-lit noir / steampunk / ghettopunk** contrast — avoid bright flat washes or monochrome orange/green floods. Use a low-value directional `worldspawn` sun (`_sunlight`) even at night, weak upper/lower dome fills (`_sunlight2`/`_sunlight3`), `light -addmin` (additive minlight instead of a shadow-flattening floor), `"_dirt" "1"`, `"_bouncestyled" "0"` (avoids severe FPS drops), and native `worldspawn` fog (`fogdensity`/`fogval`) on open vistas.
  - **`_minlight` uses `0..1` in Q2/Kingpin mode** (not `0..255` — values `> 1` wash out the entire map).
  - On MH Patch 11+ and KPX, set surface flag **`trans light` (`0x10000`)** on `alpha`/`trans33`/`trans66`/`wndw33`/`wndw66` world faces so they receive world lighting instead of rendering fullbright.
  - Decouple `lightflare` entities from offset room-fill lights and place each flare directly against the bulb/sign/lamp surface that emits it.
- **THE `tin` LEAK TRAP (`0x02000000`):** Kingpin's `tin` (`SURF_SNOW`, bit 25) collides with Quake 2 Remastered's `SURF_ALPHATEST`. In `ericw-tools 2.0 alpha 8+`, any brush face with `0x02000000` set is treated as non-sealing detail — **causing leaks and failing to block portals**. Never apply `tin` (`0x02000000`) to hull-sealing structural brushes.
- **Token & Engine Caps:** Keep every quoted entity key and value `<= 127` bytes (`COM_Parse` limit). Keep lit face lightmap `(extent_s/16 + 1) * (extent_t/16 + 1) <= 867` (`Error: Bad s_blocklights size`). Stock renderer clips at near `4` / far `4096` units, and caps `lightflare` at `127` and directional model lights (`junior` + dynamic `light`) at `512`.
- **Proactive Non-Restrictive Anti-Snag Clipping:** Anticipate **every** potential player snag while building — never wait for playtests to discover them. Smooth every protruding pilaster, jamb, wall detail, rack leg, stair cheek, crate/pallet corner, thin wall frame, and low fixture with `PLAYERCLIP | MONSTERCLIP` (`0x30000`) deflection ramps **without restricting vertical freedom**:
  - On **jumpable props** (crates, pallets, gifts, waist-high cover), never wrap them in tall `PLAYERCLIP` sleeves that create infuriating invisible walls; instead use a **low tapered glide skirt** (vertical `Z = 0..22–24u`, just above Kingpin's `18u` `STEPSIZE` so running/strafing players slide off corners, tapering steeply inward at `>= 60°` up to `~32–34u` below the top so players still jump effortlessly onto the object).
  - Keep wall-pilaster/jamb clip ramps strictly inside wall corners, extend bottom stair steps slightly outward (or flare stair cheeks) for snag-free side entry, cap thin wall frames/paintings with `>= 60°` top bevels so players neither snag dropping past them nor perch on 2u ledges, and keep hanging lights above **jump-arc headroom (`>= 120u+`)** over platforms/walkways.
- **Geometry Craft, Alignment & Plausibility:** Never overlap coplanar brushes (z-fighting), align **all** textures cleanly (cropping baked-in door frames on sheets like `floors/dr_st_m2`, keeping single-door handles opposite hinges, matching box top-flap textures vs. side textures instead of "all tops" or "all sides", and visually auditing alpha chains/grates for alignment breaks), frame alpha catwalks with solid steel perimeter channels so railing posts bolt into real steel, give exposed railing ends real thickness so they never turn paper-thin from side angles, build diagonal cables and sloped stair handrails from vertex-sheared 3D convex prisms and curves (hooks, valve rims) from mitered vertex-matched segments (`_phong 1`), use `func_door_rotating` for hinged doors AND turning handwheel valves (`DOOR_X_AXIS`/`DOOR_Y_AXIS`, never pushing `func_button`s), keep wall decals on solid masonry between window bays, fill burning barrels with hollow recessed trash (`bricks/s_sr_m6`), seal street barricades wall-to-wall across sidewalks, close ambiguous near-passable (`24–31u`) tease gaps and cheap shoot-through/hide-in banner cracks, let 3D brushwork carry detail whenever textures are simple/low-contrast, and verify every prefab against [prefab_catalog.csv](references/prefab_catalog.csv) (`kp_prefab.py inspect`). Every structure, rail/vehicle route, and hazard must pass the plausibility sniff test with a coherent origin story and real opening clearance; if a player can see an inviting area (beyond layered distant skylines), make it reachable and rewarding or seal it with an honest visible boundary. See [level-design-principles.md](references/level-design-principles.md).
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

## Automated Toolkit (`scripts/`)

All 5 scripts in [scripts/](scripts/) are portable and contain zero hardcoded local paths (four are 100% Python stdlib; `kp_release_prep.py make-pcx` and `kp_capture.py` TGA->PNG conversion use Pillow if available):

- **Pre-compile `.map` + spatial geometry & asset lint ([check_kingpin_map.py](scripts/check_kingpin_map.py)):**
  `python -B scripts/check_kingpin_map.py check-map <path\to\map.map> [--gamedir <main_dir>] [--strict-vanilla]`
  Checks map header, unstripped `_tb_*` keys, `>127`-byte tokens, `worldspawn` keys (`sky`, `_bouncestyled`, `_minlight <= 1.0`, `message` newline/SP 22B autosave cap), missing spawns, brush-required entities missing brush models (`PF_setmodel: NULL`), SP pitfalls (`item_cashbag*` missing `currentcash`, unnamed `cast_group 1` friendlies, hostile `cast_group >= 2` missing `ai_territory`/triggers, `ai_combat_spot` in solid, unwrapped `>38`-char centerprint lines), `dm_cashspawn` `type`, `props_steam_machine` `1..10` range, `target_splash` `sounds 8` `deadticks >= 2`, broken/non-looping/attenuated-loop `target_speaker` traps, vanilla-DM stripped entities, non-detail `tin` (`0x02000000`), `CONTENTS_PROJECTILECLIP` (`0x4000`), bare `CONTENTS_LADDER`, uppercase/opaque-alpha texture collisions, skybox 7-TGA set, loose TGA brightness/format/missing `.wal` or `.wal_json`, `pics/<map>.pcx` voting thumbnail spec, **plus spatial checks** for floating `dm_safebag`, `72u`-hull ceiling-bonk horizontal `trigger_push`, overhanging beveled wall `PLAYERCLIP` ramps, and horizontal `SURF_ALPHA` grates over skybox/void.
- **Post-compile `.bsp` verification ([check_kingpin_map.py](scripts/check_kingpin_map.py)):**
  `python -B scripts/check_kingpin_map.py check-bsp <path\to\map.bsp> [--kpx]`
  Verifies `IBSP` v38 vs `QBSP` v38 limits, missing VIS/LIGHT lumps, entity tokens, texinfo flags, sky polygon edge counts (`<= 62`), and exact per-face lightmap extent `(w * h <= 867)`.
- **Wrap unsealed open geometry in a skybox shell ([check_kingpin_map.py](scripts/check_kingpin_map.py)):**
  `python -B scripts/check_kingpin_map.py wrap-skybox <in.map> <out.map> [--sky sr] [--pad 256] [--add-spawn]`
- **List, inspect, catalog & stamp Valve-220 prefabs ([kp_prefab.py](scripts/kp_prefab.py)):**
  `python -B scripts/kp_prefab.py list [--category warehouse|industrial|urban|interiors|vehicles|lighting|gameplay] [--query <keyword>]`
  `python -B scripts/kp_prefab.py inspect <prefab>` (exact convex-brush local bbox, mount type, Z-anchor offsets, entities)
  `python -B scripts/kp_prefab.py catalog [--out references/prefab_catalog.csv]` (regenerates the offline anchor/bounds catalog without adding `info_null` clutter to prefabs)
  `python -B scripts/kp_prefab.py stamp <prefab> --into <map.map> --at X Y Z [--yaw 0|90|180|270] [--suffix _2]`
  Translates and rotates geometry, Valve-220 UV locks, `angle`/`angles` (including `props_steam_machine` unit direction vectors), and rewrites `target`/`targetname`/`team` keys cleanly across all `245` categorized prefabs.
- **Release prep — PCX voting thumbnails, `.wal_json` bounce sidecars & `.txt` readmes ([kp_release_prep.py](scripts/kp_release_prep.py)):**
  `python -B scripts/kp_release_prep.py make-pcx <shot.png> <main\pics\map.pcx> [--border white|gray]`
  `python -B scripts/kp_release_prep.py make-wal-json <main\textures\mytheme>`
  `python -B scripts/kp_release_prep.py scaffold-txt <map.bsp> <main\txt\map.txt> [--title T] [--author A]`
- **Stock/custom asset search & BSP dependency audit ([kp_assets.py](scripts/kp_assets.py)):**
  `python -B scripts/kp_assets.py textures <main_dir> [--query Q] [--alpha-only]`
  `python -B scripts/kp_assets.py sounds <main_dir> [--query Q] [--loops-only]`
  `python -B scripts/kp_assets.py audit-bsp <map.bsp> [--gamedir <main_dir>] [--stock-dir <stock_main>]`
- **Config-safe live screenshot QA runner ([kp_capture.py](scripts/kp_capture.py)):**
  `python -B scripts/kp_capture.py --exe <kingpin_kpx.exe> --gamedir <main_dir> --bsp <map.bsp> --shots <shots.json> --out <out_dir> [--noclip]`
  Backs up user configs (`kpx_config.cfg`, `config.cfg`, `kpx_mapplays.dat`, `qconsole.log`), hides HUD/viewmodel/crosshair natively (`scr_hud 0`, `cl_gun 0`, `crosshair 0` — note Kingpin's HUD cvar is `scr_hud`, not `cl_hud`), captures scripted views for showcase & voting `.pcx` thumbnails, converts `.tga` outputs to `.png`, and restores configs + purges temporary `.bsp`/`.cfg`/`svauto_*.dm2` files in a guaranteed `finally` block.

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
| `props_steam_machine` shoots sideways, is invisible, or resets size | `s.angles` is a unit direction vector (`"angles" "0 0 1"` = UP, NOT `angle -1`), origin below water vis-plane, or `thudsurf`/`thudsnd > 10` | Set `"angles" "0 0 1"` for vertical plumes, keep origin above water plane, and keep `thudsurf`/`thudsnd` in `1..10` |
| Invisible snag near wall corner, invisible wall over crates/pallets, perched players on thin frames, hanging-light jump bonk, or ceiling bonk on vertical push | Unclipped protrusion, clip ramp jutting past wall corner, full-height `PLAYERCLIP` on jumpable props, flat top on thin wall frames, low hanging light in jump arc, or lateral `trigger_push` catching `72u` head early | Anticipate snags everywhere; keep wall ramps inside corners; use **low tapered glide skirts** (`Z=0..22–24u` vertical -> `>=60°` bevel below prop top) on jumpable crates/pallets; add `>=60°` top bevels on wall frames; flare lower stair steps for side entry; raise hanging lights `>= 120u+` above platforms; run vertical lift until feet clear lip before lateral push |
| Thin octagonal pole/pipe shows see-through seams or blocky shading | Off-grid float vertices (e.g. `4.62 / 1.91`) suffer plane drift on rotation without `_phong` | Build thin octagonal shafts on exact integer chamfer coordinates (e.g. `(±6,±2)/(±2,±6)`) inside a `func_group` with `"_phong" "1"` `"_phong_angle" "60"` |
| Hanging shop light/fixture blasts the ceiling, casts a dark shadow down, or shows a `lightflare` through a thin wall | Point `light` entity placed above/inside solid hood, or `lightflare` sunk inside solid masonry/clip | Place companion `light` entities `12–16u` **below** the bulb face (`Z < hood_bottom`); emit `SURF_LIGHT` only on downward lens; offset `lightflare` cleanly `4–8u` in front of its emitter in open air and visually inspect from behind thin walls |
| Visible recessed core or ornaments vanish inside an invisible bullet-blocker cone | Outer `SURF_NODRAW` `CONTENTS_SOLID` world brush CSG-strips any world face enclosed inside it during `qbsp` | Put invisible outer bullet-blockers in a separate `func_wall` (`SOLID_BSP`, `SURF_NODRAW`, `_shadow "-1"`) so `qbsp` never CSG-clips recessed world geometry or `func_detail_illusionary` ornaments inside it |
| Looped ambient/water speaker silent, cuts off, or only audible up close | Stock `world/mov_watr` & `world/stp_watr` are 0 bytes; looped `spawnflags 1` hardcodes `0.003` attenuation (~`413u` max) | Audit stock WAVs ([kingpin-stock-catalog.md](references/kingpin-stock-catalog.md)); for >413u reach, drive two crossfaded triggered speakers (`attenuation 2`) via staggered `func_timer`s (`pausetime 0` & `wait/2`) |
| Breakable brush (`func_explosive`), raincloud, or `props_*` disappears in DM | Vanilla Kingpin 1.21 strips `func_explosive`, `elements_*`, and almost all `props_*` when `deathmatch 1` | Use DM-safe entities (`light_sconce`/`bulb`/`pendant`/`chandelier`, `light_fire_*`, `smoke_*`, `props_steam_machine`) or the `weapon_blackjack` `"model"` static-prop trick |
| SP enemies stand passively & never attack on sight | `cast_group >= 2` alone only sets `MEMORY_TYPE_ENEMY`, not `MEMORY_HOSTILE_ENEMY` | Wire hostile turf with `ai_territory` (`moral 7`), `ai_event_hostile`, or trigger -> `targetname` (`cast_use`) + `"localteam"` squad tags |
| Cashbags print `Counterfeit money! 0 dollars found` or friendly NPC logs missing-name warning | `item_cashbag*` omitted `"currentcash"`, or `cast_group 1` NPC omitted `"name"` | Set explicit `"currentcash"` on cashbags/enemies (primary cash comes from corpses & safes); give every `cast_group 1` character a `"name"` |
| Center-screen message cuts off mid-sentence, or map title prints only line 2 + `Com_sprintf` overflow | `SCR_DrawCenterString` clips lines past 40 (stock) / 64 (KPX) chars with no auto-wrap; raw CR/LF in `worldspawn "message"` overwrites line 1; SP autosave caps `ENTERING %s` at 32B | Prefer F1 notepad/environmental cues over centerprint; wrap any centerprint explicitly with `\n` every `<= 38` chars; use literal `\n` escape (no raw CR/LF) and keep SP `worldspawn "message"` `<= 22` bytes |
| Pawn-O-Matic 3D menu clips into side bars, hides Exit behind counter, or shopkeep stands far back | Counter higher than player feet, bars in front of side panels, or `cast_runt` placed too deep | Match retail `pawn_*`: raise player on a `+32u` pad (`feet == counter_top`), put `pawn_o_matic` `64u` ahead at `player_z + 6..12`, keep bars strictly behind the center gap, and place `cast_runt` `25u` behind `pawn_o_matic` (`89u` from player) |
| Swinging doors slide straight up, diagonal cables/railings look boxy, or brushes z-fight | Hinged door used `func_door`, angled pieces built as stepped boxes, or coplanar brushes overlap | Use `func_door_rotating` + `CONTENTS_ORIGIN` hinge for hinged doors; build angled cables/railings with vertex-sheared 3D prisms; never overlap coplanar brushes |
| Window, girder, chain, or sign textures look misaligned, broken, or mirrored | Unaligned UVs, baked-in door trim uncropped, wrong Valve-220 `north`/`west` U polarity, or handle on hinge side | Align **all** textures cleanly, crop door-leaf regions (`floors/dr_st_m2` `u=8..64, v=16..126`), flip U on hinge-side door faces, visually audit alpha chain/grate alignment, negate `U` on `north`/`west` signs, and keep skylights whole |
| Glass panes block sunlight or radiosity bounce stays white outside `main/maps/` | Missing `CONTENTS_TRANSLUCENT` (`0x10000000`) on glass, or relative `-basedir`/`-gamedir` failed to load `.wal`/`.tga` textures | Set `CONTENTS_TRANSLUCENT` on glass brushes and pass full `-gamedir "<kingpin>\main" -path "<kingpin>\main" -filepriority loose` with `-defaultpaths 0` |
| Vanilla `IBSP` limits exceeded | Planes/verts/faces/leafs > `65536`, brushes > `8192`, or `LUMP_LIGHTING` > `2,097,152` B (often from `fit_all` over-sampling hi-res repeating textures onto small boxes) | Simplify/detail geometry, use natural tile scales (`0.20–0.50`) instead of `fit_all` on repeating wrap/crate textures, or compile `-qbism` for KPX |
| High indoor lights die before hitting floor, or `_minlight` lights up metal sides of a bulb brush | Default linear `wait 1.0` cuts off above `Z=0`, or `_minlight` applies to all textures on a `func_detail*` | Set `"wait" "0.65–0.80"` on high indoor lights; texture non-emitting bulb sides dark steel and set `"_minlight_exclude" "<metal_tex>"` |

---

## Reference Guides & Prefab Library

- **4-Stage Level Production Pipeline (Research -> Concept -> Rough Blockout -> Fine Execution):** [level-production-pipeline.md](references/level-production-pipeline.md)
- **Level design craft, Romero rules, SP plausibility & MP balance:** [level-design-principles.md](references/level-design-principles.md)
- **Compiler flags, lighting keys, `.wal_json`, and detail entities:** [ericw-tools.md](references/ericw-tools.md)
- **Kingpin bitmasks, `worldspawn`, limits, TGA/skybox specs, and hypov8 errata:** [kingpin-engine-and-flags.md](references/kingpin-engine-and-flags.md)
- **Game mode entities, SP/Pawn contracts, proven Boiler Room tricks & VIS debugging:** [kingpin-modes-and-tricks.md](references/kingpin-modes-and-tricks.md)
- **Stock 52-map catalog, Xatrix presets/idioms, verified audio/textures, & Prefab Library index:** [kingpin-stock-catalog.md](references/kingpin-stock-catalog.md)
- **Offline Prefab Anchor & Bounding-Box Catalog (`245` prefabs, exact local bounds & mount types):** [prefab_catalog.csv](references/prefab_catalog.csv)
- **Portable Valve-220 Prefab Library (`245` compiler-verified `.map` modules across 7 categories — `187` verbatim Xatrix retail assemblies + `58` crafted building blocks):** [prefabs/](prefabs/)
