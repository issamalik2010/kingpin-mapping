# `ericw-tools` 2.0 Reference for Kingpin

Authoritative compiler behavior synthesized from the `ericw-tools` documentation (`qbsp`, `vis`, `light`, `bsputil`, `bspx`) and the TrenchBroom Kingpin compilation profiles.

---

## 1. Compile Profiles

Point your compiler profile at your `ericw-tools` 2.0 folder (e.g. `<ericw-tools-dir>`). Always pass `-defaultpaths 0` and `-nocolor` in scripted/TrenchBroom builds so tools do not search unexpected Quake paths or emit ANSI escapes.

| Profile | `qbsp` | `vis` | `light` |
| :--- | :--- | :--- | :--- |
| **Fast test** | `-defaultpaths 0 -leaktest -nocolor -q2bsp` | `-defaultpaths 0 -nostate -nocolor -fast` | `-defaultpaths 0 -emissivequality low -gate 0.01 -nocolor` |
| **Standard** | `-defaultpaths 0 -leaktest -nocolor -q2bsp` | `-defaultpaths 0 -nostate -nocolor` | `-defaultpaths 0 -extra4 -addmin -emissivequality low -gate 0.01 -nocolor` |
| **Final bake** | `-defaultpaths 0 -leaktest -nocolor -q2bsp` | `-defaultpaths 0 -nostate -nocolor` | `-defaultpaths 0 -extra4 -addmin -emissivequality high -gate 0.01 -nocolor` |
| **KPX Extended (`QBSP`)** | Replace `-q2bsp` with `-qbism` | Same as Standard/Fast | Same as Standard/Final |
| **Strict Vanilla `IBSP`** | Add `-noallowupgrade` alongside `-q2bsp` | Same | Same |
| **Leak Debug** | `-defaultpaths 0 -leaktest -keepprt -debugleak -nocolor -q2bsp` | Skip until leak fixed | Skip until leak fixed |

> **Path Note:** When compiling a `.map` located outside a standard `<basedir>/main/maps/` tree (for example, scratch builds or isolated test folders) with `-defaultpaths 0`, pass the **full absolute mod path** via `-gamedir "<kingpin_dir>\main" -path "<kingpin_dir>\main" -filepriority loose` (not relative `-basedir <dir> -gamedir main`). If `qbsp`/`light` print `Couldn't locate texture`, both `.wal` colored radiosity bounce AND `_light_alpha 1` alpha-mask shadows silently break.

---

## 2. `qbsp` Geometry & Surface Compiler

- **Supported `.map` formats:** Quake 2 vanilla, **Quake 2 Valve 220** (`// Format: Quake2 (Valve)` — recommended by TrenchBroom), and Brush Primitives.
- **BSP output targeting:**
  - `-q2bsp`: Targets Quake 2 / Kingpin `IBSP` v38. **Auto-upgrades to Qbism (`QBSP` v38)** if vanilla limits overflow unless `-noallowupgrade` is specified.
  - `-qbism`: Forces 32-bit `QBSP` v38 (only loadable in KPX with `kp_extlimits_world 1` or Q2 extended ports; rejected by stock Kingpin 1.21).
- **Important CLI switches:**
  - `-leaktest`: Abort compilation if the map has a hull leak (always enable on real builds).
  - `-subdivide <n>` (default `240`): Maximum world surface span in texture units before splitting for lightmaps/warp. Do **not** raise indiscriminately for Kingpin — larger spans can trip Kingpin's 867-sample `s_blocklights` crash.
  - `-maxnodesize <n>` (default `1024`): Interval between automatic BSP split planes.
  - `-midsplitsurffraction <f>`: Useful in huge or open maps (`0.15`–`0.5` recommended by ericw docs) to improve tree balance.
  - `-noclipfaces` / `-nodetail`: Compiler switches for geometry tuning and fast silhouette testing.
- **Detail & Structural Brush Entities (ericw-tools 2.0):**
  - `worldspawn`: Structural hull brushes. Must enclose all point entities (including hidden `func_timer`/`trigger_relay` controllers — never leave logic entities in the void outside sub-floor pits) and interior space. **Never** put `SURF_TIN` (`0x02000000`) on structural `worldspawn` brushes (`ericw` alpha 8+ treats `0x02000000` as Q2 `SURF_ALPHATEST`, stripping its sealing ability). Never combine liquid content flags on one brush (e.g., `CONTENTS_SLIME | CONTENTS_WATER` fails `qbsp` with `ParseTextureDef: Mixed visible contents`), and keep total map bounding span `<= 4096` units for vanilla `IBSP` (including dark off-axis backdrop enclosures).
  - `func_group`: Merges brushes back into `worldspawn` at compile time while organizing editor groups and applying compiler-only keys (`_chop_order`, `_phong`, `_minlight`, `_shadow`). **VIS warning:** plain `func_group` brushes remain **structural** unless you also set `CONTENTS_DETAIL` on their faces — for curved `_phong` cylinders, toruses, and trim, use `func_detail` (or `CONTENTS_DETAIL`) so high-poly curves do not shred VIS portals.
  - `func_detail`: Solid, does **not** seal the hull or block vis, **does** split touching world faces; supports the same `_phong`, `_minlight`, and `_shadow` keys as `func_group`.
  - `func_detail_wall`: Solid, does **not** seal or split touching world faces, **does** clip hidden world faces behind it.
  - `func_detail_fence`: Solid, blocks gunfire/traces, does **not** seal, split, or clip world faces (ideal for grates/fences).
  - `func_detail_illusionary`: Non-solid, does **not** seal or split world faces, and intersecting brushes inside the group do not clip each other. Often paired with `"_mirrorinside" "1"` and `"_noclipfaces" "1"` for crossed X-plane foliage/crops.
  - `misc_external_map`: Embeds another `.map` prefab into the compile cleanly.
- **Special Compiler Textures:**
  - `skip` / `hintskip`: Stripped from final BSP faces; used on the unused faces of `hint` brushes.
  - `hint`: Forces a clean BSP/vis portal split plane without drawing geometry.
  - `origin`: Defines the rotation pivot of rotating brush entities (`func_door_rotating`, `func_rotating`, etc.).
- **`.wal_json` Texture Sidecar (ericw-tools 2.0 alternative to `.wal`):**
  - Place `<texname>.wal_json` next to `<texname>.tga` (or `.png`) so `qbsp` and `light` know surface defaults and radiosity bounce color without needing a `.wal` file:
  ```json
  {
    "width": 128,
    "height": 128,
    "contents": 1,
    "flags": 0,
    "value": 0,
    "animation": "",
    "color": [128, 96, 64]
  }
  ```
- **Native Blender Authoring & `.map` Export (`MapModelTools v0.2.0`):** Every Quake 2 / Kingpin `.map` brush face `(p1) (p2) (p3)` must wind so `(p2 - p1) × (p3 - p1)` points **inward** (opposite the outward surface normal); reversed triples cause `qbsp` to silently discard the brush and leak. For full native Kingpin/Q2 level authoring inside Blender `3.6`–`4.3+` (TrenchBroom-parity entity/brush/face flag & UV inspectors, `worldspawn` & `ericw-tools 2.0` compiler keys, parent-child multi-brush entities including `CONTENTS_ORIGIN`, `CONVEX` and recursive concave BSP decomposition, Valve-220 + Standard Q2 UVs, `pak*.pak` + `.wal` resolution, `.pts`/`.lin` leak loading, pre-flight validation, and 1-click Compile & Play) as well as standalone `.obj`/`.blend`/`.map`/`.bsp` conversion, see `the-boiler-room/mapmodeltools`.
- **Known ericw-tools 2.0 Caveat:**
  - `_lmscale` on brush entities is broken in ericw-tools 2.0 alphas, and BSPX `DECOUPLED_LM` (`-world_units_per_luxel`) is not supported by stock Kingpin or unmodified `IBSP` renderers. To sharpen shadows locally without BSPX, shrink texture scale on that face in the editor (while staying `<= 867` lightmap samples).

---

## 3. `vis` Visibility Compiler

- Supports both `PRT1` and `PRT2` portals (handles `func_detail` properly).
- Cannot produce useful PVS data on a leaking map.
- Key switches:
  - `-fast`: Single-pass rough visibility for quick iteration.
  - `-nostate`: Ignore prior `.vis` checkpoint state so stale vis data isn't reused after edits.
  - `-level <0..4>` (default `4`): Visibility quality/thoroughness level.
  - `-visdist <n>`: Cull vis portals beyond `<n>` world units (useful alongside Kingpin's 4096 far-clip or heavy fog).
  - `-phsonly`: Compute Potentially Hearable Set only (useful fallback while debugging).

---

## 4. `light` Radiosity & Lighting Compiler

### Common CLI Flags
- `-extra` (2×2 supersampling) / `-extra4` (4×4 supersampling — used in Standard/Final profiles).
- `-addmin`: Makes `_minlight` strictly **additive** instead of acting as a clamping floor that lifts dark shadows to a flat uniform gray/orange. Highly recommended for Kingpin's low-lit noir contrast.
- `-emissivequality low|high`: Controls sampling density on surface lights (`SURF_LIGHT`). On maps with many `_light_alpha 1` filtered faces (such as steel-grate catwalks) paired with `-extra4` and `-bounce`, `-emissivequality high` can multiply bounce raytracing by 10×+; prefer **`-extra4 -addmin -emissivequality low -gate 0.01`** for crisp 4×4 supersampled shadows in under a minute.
- `-gate <f>` (default `0.001`; Boiler Room profiles use `-gate 0.01`): Cutoff threshold below which faint distant light/bounce contributions are culled for much faster bakes.
- `-soft [n]`: Penumbra smoothing across lightmap texels.
- `-sunsamples <n>`: Sample count for `-soft` / `_sunlight_penumbra` skylights.
- `-surflight_subdivide <n>`: Override radiosity patch subdivision size for surface lights.
- `-visapprox auto|vis|rays|none`: Visibility acceleration strategy.
- Debug switches: `-dirtdebug`, `-phongdebug`, `-bouncedebug`, `-surflight_dump`.

### Critical `worldspawn` Lighting Keys
- **`_bouncestyled` (`0` recommended, ericw default `1`):** Always set `"_bouncestyled" "0"` for Kingpin; bounced styled light styles multiply dynamic lightmap updates and degrade Kingpin frame rates.
- **`_dirt` (`1` recommended on virtually every map, default `0`):** Enables ambient occlusion (`_dirtmode`, `_dirtdepth`, `_dirtscale`, `_dirtgain`, `_dirtangle`) that grounds corners, props, and floor/wall seams cleanly.
- **`_minlight` (`0..1` in Q2 mode!):** Global ambient contribution. In `qbsp -q2bsp` / `-qbism` mode, `ericw` uses **`0..1`** scale (`0.02`–`0.12` for moody noir; never `> 1.0`, which washes out the map). Pass **`-addmin`** on `light.exe` so `_minlight` adds gently instead of flattening deep shadow contrast; pair with `"_minlight_color" "r g b"` and `"_minlight_dirt" "1"`.
- **Sun & Skylights (Directional Contrast Even at Night):**
  - `"_sunlight" "<strength>"`, `"_sun_mangle" "<yaw> <pitch> <roll>"` (pitch `-90` points straight down), `"_sunlight_color" "r g b"`, `"_sunlight_penumbra" "<deg>"`. **Use a low-value directional sun even on night maps** (e.g. cool moonlight `_sunlight 20..50`) so exteriors get crisp directional glow and shadow modeling instead of flat even lighting.
  - `"_sun2"`, `"_sun2_mangle"`, `"_sun2_color"` for a secondary directional sun (useful even upward for reflected rooms).
  - `"_sunlight2" "<strength>"` / `"_sunlight2_color"` (upper hemisphere sky dome) and `"_sunlight3"` / `"_sunlight3_color"` (lower ground/under-dome bounce fill). Keep both domes **weak** so alleys, overhangs, and interior rooms remain genuinely dark and atmospheric instead of uniformly flooded.
- **Bounce / Radiosity:**
  - `"_bounce" "1"`, `"_bouncescale" "<f>"`, `"_bouncecolorscale" "<0..1>"` (note: colors come from `.wal` palette average or `.wal_json` `"color"`).
- **Noir Lighting & Translucent Glass Recipe (`ericw-tools 2.0`):**
  - Set **`CONTENTS_TRANSLUCENT` (`0x10000000`)** on window and interior glass brushes so sunlight and room lights transmit naturally through panes while real 3D frames, thin secondary mullions, crooked boarding planks, and `"_light_alpha" "1"` grates cast razor-sharp shadows.
  - Carve dramatic interior contrast using aimed downward conical spotlights (`mangle "0 -90 0"`, `angle 50–68`, `_softangle 22–30`, `delay 2` inverse-square falloff) with low bulb `SURF_LIGHT` (`16–32`, plus a tiny under-shade rim light) so vaulted ceilings and rafters stay inky dark; leave secondary fixtures unlit/broken to create genuine shadow pockets, and contrast cool directional exterior moonlight (`_sunlight` + weak `_sun2`, tiny `_sunlight2 3–5`, `_sunlight3 0`, `-addmin`, `_minlight 0.004–0.01`, `_dirtscale 1.8–2.0`, `_bouncescale 0.35–0.45`) and inward cool window-portal rim spotlights against isolated warm amber/crimson interior pools.
  - Inside pitch-black flashlight rooms, avoid `SURF_LIGHT` even on small pilot LEDs (radiosity bounce lights up compact rooms); use self-lit `_minlight` + `_minlight_color` with a tiny short-range `delay 2` point light (`light 18–25`, `wait 2.4`) instead.

### Light Entity & Bmodel Keys
- **Point `light` keys:** `light`, `wait`, `delay` (`0` linear, `1` `1/x`, `2` `1/x^2`, `3` constant, `4` local minlight, `5` softer `1/x^2`), `_falloff`, `_color`, `targetname`, `style`, `_anglescale`, `_dirt`, `_deviance` + `_samples` (area-light soft shadows).
  - *High-ceiling linear reach:* Default linear lights (`delay 0`, `wait 1.0`) mounted high (`Z >= 200–260`) often die out before reaching `Z = 0`, leaving dark floors under bright ceilings. Set **`"wait" "0.65–0.80"`** on high indoor lights (or pair with aimed downward spotlights) and always place companion point lights `12–16u` **below** solid reflector hoods so fixtures project downward instead of blasting the ceiling and casting dark shadows straight down.
- **Spotlights:** Set `target` (pointing to an `info_null`) or `mangle`, plus cone `angle` and `_softangle`.
- **Entity-defined suns/skylights:** Place a `light` with `"_sun" "1"`, `"_sunlight2" "1"`, or `"_sunlight3" "1"`, optionally filtered by `"_suntexture" "<texname>"` so multiple rooms/sky textures can use different skylight colors in one map.
- **Surface-light templates & projections:** `_surface`, `_surface_offset`, `_surface_spotlight`, `_surflight_group`; projected textures via `_project_texture`, `_project_mangle`, `_project_fov`.
- **Brush-entity / `func_group` keys:**
  - Phong smoothing: `"_phong" "1"`, `"_phong_angle" "<deg>"`, `"_phong_angle_concave" "<deg>"`, `"_phong_group" "<id>"`.
  - Shadow control: `"_shadow" "1"` (cast shadow from `func_detail`/`func_wall`/`func_door`), `"_shadow" "-1"` (disable), `"_shadowself"`, `"_shadowworldonly"`. For wall sconces, lanterns, and lamp housings, setting **`CONTENTS_WINDOW` (`0x2`)** on all brushes of the fixture keeps solid collision while letting light pass cleanly through the housing without razor-sharp shadow lines behind it.
  - Selective self-lit fixtures (`_minlight_exclude`): When applying `_minlight` to a `func_detail*` / `func_group` fluorescent bar or bulb brush, texture the 5 non-emitting metal housing sides dark opaque steel and set **`"_minlight_exclude" "<metal_tex>"`** so *only* the downward bulb lens glows (preventing lit metal side stripes), and fit the bulb lens UV to its brush bounds.
  - Vanilla `LUMP_LIGHTING` (`2,097,152` B) luxel hygiene: Never use `fit_all` to squeeze high-res (`256×256`–`512×512`) repeating patterns (wrapping paper, brick, trim, snow) onto dozens of small boxes — ultra-small UV scales (`0.06–0.12`) multiply lightmap luxel density and can silently blow past vanilla Kingpin's `2 MiB` `LUMP_LIGHTING` limit. Reserve `fit_all` for single-panel art (crates, signs, posters, lenses) and use natural tile scales (`0.20–0.50`) on repeating textures.
  - Misc: `"_dirt" "-1"`, `"_minlight"`, `"_minlight_exclude"`, `"_autominlight"`, `"_light_twosided" "1"`, `"_light_alpha" "1"`, `"_bounce" "-1"`, `"_lightcolorscale"`, lighting channels (`_light_channel_mask`, `_shadow_channel_mask`, `_object_channel_mask`).

---

## 5. `bsputil` Quick Commands

- Verify internal BSP consistency: `bsputil --check map.bsp`
- Extract/replace entity text without recompiling geometry (only when the brush-entity list `*1..*N` is identical!):
  - `bsputil --extract-entities map.bsp` -> creates `map.ent`
  - `bsputil --replace-entities map.ent map.bsp`
  - **Variant crash warning:** Never run `--replace-entities` across game-mode variants (e.g., DM vs. Bagman/TDM) if one variant adds or removes any brush entity (extra spawn pits, mode-specific doors, triggers, or walls); compile each variant independently with `qbsp`/`vis`/`light` or Kingpin crashes with `CM_InlineModel: bad number: *N`.
- Decompile BSP back to `.map`: `bsputil --decompile map.bsp` (adds `.decompile.map`; also `--decompile-geomonly`, `--decompile-ignore-brushes`, `--decompile-hull N`).
- Container convert between vanilla Q2 and Qbism: `bsputil --convert q2bsp|qbism map.bsp`.
