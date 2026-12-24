# Kingpin Engine Flags, Limits & Asset Rules

Verified from TrenchBroom's `Kingpin/GameConfig.cfg`, `qfiles.h`, the Kingpin Source Mapping Notes, Boiler Room's TrenchBroom guide, and audited `hypov8` tutorials.

---

## 1. Surface Flags (`SURF_*`)

Combine flags by bitwise OR (sum of hex bits) in the second trailing field of each brush face (`contents flags value`).

| Bit / Hex | Dec | Editor Name | Engine Constant / Behavior |
| :--- | ---: | :--- | :--- |
| `0x00000001` | 1 | `light` | Emits radiosity light using the face `value` field |
| `0x00000002` | 2 | `slick` | Low-friction icy surface |
| `0x00000004` | 4 | `sky` | `SURF_SKY` — renders skybox; seals map when structural |
| `0x00000008` | 8 | `warp` | `SURF_WARP` — turbulent liquid warp |
| `0x00000010` | 16 | `trans33` | `SURF_TRANS33` — 33% opacity (unlit without `0x10000`) |
| `0x00000020` | 32 | `trans66` | `SURF_TRANS66` — 66% opacity (unlit without `0x10000`) |
| `0x00000040` | 64 | `flowing` | `SURF_FLOWING` — scrolls texture at `32` texels/sec visibly in the **`+U` world direction** (requires `warp`); set `U = (0, 0, -1)` for downward waterfalls, `(0, 0, +1)` for upward jets, and increase U scale (`4.5×`–`14×`) for faster flow |
| `0x00000080` | 128 | `nodraw` | `SURF_NODRAW` — omitted by renderer (ideal for outer skybox sides) |
| `0x00000100` | 256 | `hint` | Forces a vis portal split plane |
| `0x00000200` | 512 | `skip` | Stripped at compile time (pair on non-splitting faces of `hint` brushes) |
| `0x00000400` | 1024 | `specular` | Reflects `lightflare` entities |
| `0x00000800` | 2048 | `diffuse` | Diffuse surface hint flag |
| `0x00001000` | 4096 | `alpha` | 32-bit RGBA TGA alpha cutout/blend (fullbright unless `0x10000` on MH11+/KPX) |
| `0x00002000` | 8192 | `mirror` | Mirror surface flag |
| `0x00004000` | 16384 | `wndw33` | 33% parallax skybox `winrefl.tga` overlay (unlit without `0x10000`) |
| `0x00008000` | 32768 | `wndw66` | 66% parallax skybox `winrefl.tga` overlay (unlit without `0x10000`) |
| `0x00010000` | 65536 | **`trans light`** | **`SURF_TRANSLIGHT`** — applies world lightmaps to `alpha`/`trans`/`wndw` faces (**MH Patch 11+ & KPX**) |
| `0x00080000` | 524288 | `water` | `SURF_WATER` — plays `sound/actors/player/step water` |
| `0x00100000` | 1048576 | `concrete` | `SURF_CONCRETE` — plays `step pavement` (default when no material flag is set) |
| `0x00200000` | 2097152 | `fabric` | `SURF_FABRIC` — plays `step rug` |
| `0x00400000` | 4194304 | `gravel` | `SURF_GRAVEL` — plays `step gravel` |
| `0x00800000` | 8388608 | `metal` | `SURF_METAL` — plays `step metal heavy` |
| `0x01000000` | 16777216 | `metal lite` | `SURF_METAL_L` — plays `step metal light` |
| **`0x02000000`** | **33554432** | **`2M tin` (`tin`)** | **`SURF_SNOW` (`step tin`) — CRITICAL LEAK HAZARD in `ericw-tools 2.0 alpha 8+`!** Collides with Q2 `SURF_ALPHATEST`; treats brush as non-sealing detail so it **causes leaks and fails to block portals**. Never put on hull-sealing brushes! |
| `0x04000000` | 67108864 | `tile` | `SURF_TILE` — plays `step marble` |
| `0x08000000` | 134217728 | `wood` | `SURF_WOOD` — plays `step wood` |
| `0x10000000` | 268435456 | `reflect fake` | Unknown / legacy reflection flag |
| `0x20000000` | 536870912 | `reflect light` | Unknown / legacy reflection flag |

**Footstep priority rule:** If multiple material flags are set on a face, the SDK picks the first match in order: `concrete` -> `fabric` -> `gravel` -> `metal` -> `metal lite` -> `snow/tin` -> `tile` -> `wood` -> `water`. Shallow water (`waterlevel == 1`) always forces `step water`.

---

## 2. Content Flags (`CONTENTS_*`)

Stored in the **first** trailing field (`contents flags value`). All faces of a brush should share the same `contents` value. Never combine liquid content flags (`lava`, `slime`, `water`) on the same brush — `qbsp` rejects mixed liquids with `ParseTextureDef: Mixed visible contents`.

| Bit / Hex | Dec | Editor Name | Notes & Gotchas |
| :--- | ---: | :--- | :--- |
| `0x00000001` | 1 | `solid` | Default structural brush (`0` defaults to `solid` in `worldspawn`) |
| `0x00000002` | 2 | `window` | Translucent, does **not** seal an area, 1-sided, occludes entities. **Light-fixture trick:** applying `CONTENTS_WINDOW` to all brushes of a wall sconce or lamp housing keeps solid player/weapon collision while letting `light` pass cleanly through the housing, eliminating sharp shadow cutoffs behind fixtures |
| `0x00000004` | 4 | `aux` | Auxiliary brush content |
| `0x00000008` | 8 | `lava` | Hurts entities inside |
| `0x00000010` | 16 | `slime` | Mildly damages entities inside |
| `0x00000020` | 32 | `water` | Swimmable water volume |
| `0x00000040` | 64 | `mist` | Non-solid, 1-sided, does not seal |
| `0x00000080` | 128 | `fence` | Solid movement, bullets pass through, 2-sided, does **not** seal |
| **`0x00004000`** | **16384** | **`projectileclip` (BROKEN)** | Worked in Quake 2, **broken in Kingpin**: acts solid and causes Hall-of-Mirrors (HOM) |
| `0x00008000` | 32768 | `areaportal` | Quake-style portal (`func_areaportal` uses portals between areas) |
| `0x00010000` | 65536 | `playerclip` | Blocks players only (projectiles/NPCs pass) |
| `0x00020000` | 131072 | `monsterclip` | Blocks AI/monsters only (players pass) |
| `0x00040000`–`0x00800000` | — | `current_0/90/180/270/up/dn` | Water/volume conveyor push directions (`40K`, `80K`, `100K`, `200K`, `400K`, `800K`) |
| `0x01000000` | 16777216 | `origin` | Marks rotation pivot brush inside rotating entities |
| `0x02000000` | 33554432 | `monster` | Runtime only — never set in `.map` |
| `0x04000000` | 67108864 | `corpse` / `deadmonster` | Runtime only — never set in `.map` |
| `0x08000000` | 134217728 | `detail` | Does **not** seal areas or generate vis portals; keep complex geometry `detail` |
| `0x10000000` | 268435456 | `translucent` | Passes light; does not seal |
| **`0x20000000`** | **536870912** | **`ladder`** | **MUST pair with `playerclip` (`0x10000` -> `0x20010000`), `solid`, or `mist`!** `CONTENTS_LADDER` alone is excluded from normal player collision traces so players fall right through it |

---

## 3. `worldspawn` Keys & Filename Prefixes

### Essential `worldspawn` Keys
- `"classname" "worldspawn"`
- `"Version" "220"` (written automatically by TrenchBroom in `Quake2 (Valve)` mode).
- `"sky"`: Selects 7-file sky/reflection set in `main/env/`:
  - Stock skies: `sr` (Skid Row — default), `pv` (Poisonville), `st` (Steeltown), `ty` (Trainyards), `rc` (Radio City), `cp` (Crystal Palace), `hl` (Half-Life variant).
  - Test live in console via `sky <name>`. Kingpin ignores Quake 2's `skyrotate` and `skyaxis`.
- `"episode"`: Controls script directory lookup & Pawn-o-matic inventory; leave blank for custom standalone maps.
- `"fogdensity"` / `"fogval"` (OpenGL) and `"fogdensity2"` / `"fogval2"` (3dfx — typically half density, 15% less red):
  - **Essential on open outdoor/harbor/city vistas:** Retail SP maps (`sr1`, `sy1`, `sy2`, `pv_1`, `steel1`, `ty1`, `rc1`) almost all set world fog so distant skylines fade naturally into night haze and large bodies of water never abruptly expose hard skybox walls.
  - Standard example (`sr1`): `"fogdensity" "0.00025"`, `"fogval" "0.30 0.30 0.35"`, `"fogdensity2" "0.000125"`, `"fogval2" "0.25 0.30 0.35"`.
  - Harbor / docks (`sy1`/`sy2`): `"fogdensity" "0.001"`–`"0.0015"`, `"fogval" "0.17 0.15 0.12"`, `"fogdensity2" "0.00055"`, `"fogval2" "0.20 0.18 0.16"`.
  - Steeltown (`steel1`) example: `"fogdensity" "0.00018"`, `"fogval" "0.70 0.28 0.16"`, `"fogdensity2" "0.00030"`, `"fogval2" "0.35 0.14 0.08"`.
- `"sounds"`: Looping CD track (`2`–`4` vocal Checkmate / 16 Men / Lightning Strikes; `5`–`7` instrumental combat / city / boss; blank = none).
- `"message"`: Level title printed on load. Format as `"Map Title\nAuthorName"` using the **two-character `\n` escape** (`ED_NewString` converts `\n` to a newline) — **never** embed a raw OS CR+LF newline inside the quotes (a raw `\r` overwrites line 1 in the console so only the author line prints!). In singleplayer, `SV_WriteServerFile` formats `"ENTERING %s"` into a fixed `char comment[32]` buffer, so keeping `"message"` `<= 22` bytes avoids `Com_sprintf: overflow of N in 32` autosave warnings.
- `"_dirt" "1"` (ericw AO) and `"_bouncestyled" "0"` (prevent FPS drop in Kingpin).

### Map Filename Conventions
- **Engine-enforced prefixes:**
  - `bar_`, `office_`: **disables weapons**.
  - `pawn_`: forces Pawn-o-matic UI and returns the player to the previous map on exit.
- **Community mode prefixes:** `team_` (TDM / Bagman), `dm_` (FFA Deathmatch), `bom_` / `vip_` (Crash Bomb / VIP), `ctf_` (Colors CTF), `hw_` (Halloween), `kp_` / `kp2_` (Killapin), `kpq2-` (Kingpin Q2), `power2_` (Power2 Domination), `xmas_` (Xmas).
- Keep `.map` / `.bsp` filenames lowercase with no spaces or stray hyphens unless required by `kpq2-`.

---

## 4. Vanilla `IBSP` v38 vs KPX `QBSP` v38 & Engine Limits

| Limit / Resource | Vanilla `IBSP` v38 (`qfiles.h`) | KPX `QBSP` v38 (`kp_extlimits_world 1`) |
| :--- | ---: | ---: |
| Header Magic & Version | `IBSP`, `38` | `QBSP`, `38` (KPX only) |
| `MODELS` | `1,024` | Expanded |
| `BRUSHES` | `8,192` | `16,777,216` (`1<<24`) |
| `ENTITIES` | `2,048` | Expanded |
| `ENTSTRING` | `256 KiB` (`0x40000`) | `64 MiB` |
| `TEXINFO` | `8,192` | `16,777,216` |
| `AREAS` / `AREAPORTALS` | `256` / `1,024` | Expanded |
| `PLANES`, `NODES`, `LEAFS`, `VERTS`, `FACES`, `LEAFFACES`, `LEAFBRUSHES`, `BRUSHSIDES`, `PORTALS` | `65,536` each | `16,777,216` (`1<<24`, 32-bit indices & float node/leaf bounds) |
| `EDGES` / `SURFEDGES` | `128,000` / `256,000` | `16,777,216` |
| `LIGHTING` / `VISIBILITY` | `2 MiB` / `1 MiB` | Expanded / `256 MiB` |

### Hard SDK & Renderer Caps (Apply to Every Build)
- **Surface lightmap extent cap:**
  `width = (extent_s / 16) + 1`, `height = (extent_t / 16) + 1`, **`width * height <= 867`**.
  Exceeding `867` triggers **`Error: Bad s_blocklights size`** at load time. Split huge faces or increase texture scale (`qbsp -subdivide 240` also breaks world faces above 240 texels).
- **Entity key/value token limit:** Each quoted key or quoted value in entity text must be **`<= 127` bytes** (`COM_Parse` buffer).
- **Center-screen message line cap (`SCR_DrawCenterString`):** Kingpin does **not** word-wrap center-screen text (`centerprintf` / trigger `"message"`). Each line is hard-clipped at **40 characters** in stock Kingpin 1.21 (**64 characters** in KPX) and all remaining characters up to `\n` are silently dropped! Always insert explicit `\n` line breaks every **`<= 38` characters** whenever center-screen text is used.
- **View clipping planes & map span:** Stock OpenGL renderer clips at **near = `4` units** and **far = `4,096` units** along the view axis (`softMapBounds` in TrenchBroom: `±4096`). Keep the entire map's bounding span (including dark off-axis backdrop corridors or scenery enclosures) within `4096` units for vanilla `IBSP`, or compile `-qbism` for KPX.
- **Sky clipping polygon limit:** Keep sky face vertex count `<= 62` after clipping (`> 64` can overflow the temporary sky vertex buffer).
- **Lightflare & dynamic model light limits:** Max **`127` flares** (`lightflare` / `FLARE`) and max **`512` directional model lights** (`junior` + `DYNAMIC` `light`).
- **MD2 (v8) / MDX (v4) models:** `1–2048` vertices, `>= 1` frame, declared skin height `<= 480`.
- **LightPaint (`.pnt` companion file):** Created in single-client mode via `burn_enabled 1`, `burn_size 1..255` (sizes `> 255` truncate upper byte when reloaded), `burn_intensity`, `burn_r/g/b`, `burn_pickcolor`, `burn_save` -> `main/maps/<mapname>.pnt`.

---

## 5. Textures, TGAs, WALs & Skyboxes

- **Lowercase filenames & paths everywhere:** No uppercase letters, spaces, or slashes ambiguity. Uppercase texture references can cause `MAX_GLTEXTURES` kicks on unpatched vanilla Kingpin servers/clients.
- **World TGA format:** 24-bit RGB (opaque) or 32-bit RGBA (`SURF_ALPHA` `0x1000`), uncompressed (type `2`) or RLE (type `10`).
  - Darken world textures by **~50%** (`0–127` RGB) because Kingpin's OpenGL renderer overbrightens surfaces.
  - On 32-bit alpha TGAs, fill hidden `alpha == 0` pixels with black or matching border color so bilinear filtering does not bleed colored halos.
  - **Never mix opaque and `SURF_ALPHA` references to the exact same texture name** — Kingpin caches textures by name and can collide opaque vs alpha state.
- **Bounce color metadata:** Generate `.wal` files with **`IMG2WAL`** (better palette accuracy than Wally) or write `ericw-tools` `.wal_json` `"color": [r, g, b]` files in the same folder; otherwise `light` bounces pure white light.
- **Skybox 7-file set (`main/env/`):**
  `<name>rt.tga`, `<name>bk.tga`, `<name>lf.tga`, `<name>ft.tga`, `<name>up.tga`, `<name>dn.tga`, **plus `<name>winrefl.tga`** (required for `wndw33`/`wndw66` reflections). Note: if paletted textures are forced on old GPUs, Kingpin checks `.pcx` sky faces with no TGA fallback.

### KPX Optional World `.tga.props`, Native Normal Maps & Rippled Water
KPX supports client-side material sidecars placed directly next to world textures (`main/textures/<dir>/<name>.tga.props`) over standard vanilla `IBSP v38` maps — no `.overlay.glb` required, 100% optional, and safely ignored by stock Kingpin 1.21 and MH Community Patch (toggled live in KPX via `r_world_normals`):

- **Supported world keys:**
  - `normal texture = textures/<dir>/<name>_n.png` (PNG, JPEG, or TGA — **strictly OpenGL `+Y` up** tangent-space normal map: `R`=right, `G`=up, `B`=out; DirectX `-Y` maps and greyscale height maps are rejected by KPX / `kpvalidate` and drawn flat).
  - `normal scale` (`0..10`, default `1`), `relief direct` (`0..4`, default `0.6` — static lightmap directional relief share), `relief specular` (scalar or RGB `0..10000` — GGX highlights from BSP static lights).
  - `specular` (`0`/`1`), `roughness` (`0..1`), `env` (`none` | `engine` | `PATH`), `env strength` (`0..1`), `reflection strength` (`0..4`), `flow speed` (`0..4096`), `lighting rgb`, `alpha`.
  - On `SURF_WARP` water textures: adding `normal texture` activates dual-layer Toksvig-filtered ripples with Schlick Fresnel reflections and GGX highlights, tuned via `ripple tiling` (`u1, u2`, e.g. `1.2, 2.1`) and `ripple scroll` (`u1, v1[, u2, v2]`, e.g. `0.025, 0.012, -0.016, 0.022`).
- **Practical authoring traps & release packing:**
  - **Override `env = engine` on custom themes & rippled water:** Leaving `env` at default `engine` reflects Kingpin's stock warm-brown interior sphere map (`textures/reflmap.tga`), which tints cool/sci-fi/night walls and water warm brown. Always set **`env = env/<sky>winrefl.tga`** to match the map's skybox palette.
  - **Avoid pinpoint plastic hotspots on walls/floors & milky glare on see-through glass:** Keep matte/satin wall `roughness` around `0.48–0.58` and `relief specular` moderate (`0.45–0.75`), and keep satin floor `roughness` around `0.60–0.65` with low `relief specular` (`~0.20`) and `env strength` (`~0.08`) — never float bright point `light` entities tight against normal-mapped wall faces or directly above satin floors (which creates unexplained bright white specular dots in KPX). On translucent see-through glass near bright lights (e.g. transit tubes or display windows), keep the base texture dark and desaturated with low `env strength` (`0.12–0.18`) so reflections never turn opaque and obscure moving details behind the glass.
  - **Explicit ZIP packing:** Standard BSP scanners only discover textures referenced in the `.bsp`. Always explicitly pack `textures/<dir>/*.tga.props`, `textures/<dir>/*_n.png`, and `env/<sky>winrefl.tga` into release ZIPs (while excluding compiler-only `.wal_json` files).

---

## 6. Audited `hypov8` / Legacy Mapping Errata

When reading older `kingpin.info` / `hypov8` tutorials, separate outdated workflow claims from rules that still hold:

| Legacy / `hypov8` Claim | Status | Modern Ground Truth |
| :--- | :--- | :--- |
| Use `kpbsp`/`kpvis`/`kprad`, `kingpin.qe4`, Q3Radiant 202, and DOS `Progra~1` 8.3 paths | **Obsolete** | Use **TrenchBroom** (`Quake2 (Valve)` + `stripTbProperties: true`) and **`ericw-tools 2.0`** (`qbsp`/`vis`/`light`). |
| Build `.wal` in **Wally**; all textures must be multiples of 16 | **Outdated** | **`IMG2WAL`** (or `.wal_json` for `ericw-tools`) gives better bounce colors. Power-of-two dimensions are good GL practice; multiple-of-16 was a Wally batch-tool constraint. |
| "No Kingpin compiler support; must live with compiler HOM bugs" | **Outdated** | `ericw-tools 2.0` actively compiles Q2/Kingpin `IBSP` and `QBSP` without legacy HOM bugs. |
| "Alpha world brushes must be `func_wall` with `spawnflags 32` to be lit" | **Superseded (MH11+/KPX)** | Use `trans light` (`0x10000`) on world alpha/trans faces. Only use the `func_wall` `spawnflags 32` trick if targeting unpatched retail `1.21`. |
| Keep texture names lowercase (`MAX_GLTEXTURES`), darken TGAs ~50%, fill alpha borders black, mark complex brushes `detail`, `hint`+`skip` corners, debug with `gl_showtris`/`gl_lockpvs`/`gl_clear`, avoid `256+` `NOT_IN_*` spawnflags collision | **Still Valid** | Directly verified in engine source and modern workflows. |
