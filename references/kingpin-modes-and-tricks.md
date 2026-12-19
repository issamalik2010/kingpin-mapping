# Kingpin Game Modes, Proven Tricks & VIS Debugging

Compiled from The Boiler Room TrenchBroom Guide, all five Boiler Room map writeups (*3DMark 2001*, *Duke Burger*, *Everyone's Mortal But Me*, *Lamont World Arena*, *Mineycrafta*), Kingpin Source Mapping Notes, and validated `hypov8` VIS/PVS techniques.

---

## 1. Game Mode Entity Checklists

### Singleplayer (`deathmatch 0`)
- **`info_player_start`:** Mandatory for SP spawn and solo engine testing (`map <name>`).
- **Map transitions:** Reference destination trigger targets as `levelname$targetname` (e.g. `bar_pv$pv_h`).
- **Bot/AI navigation:** Companion files live in `main/navdata/<mapname>.nav` (not `.map` entities).

### Deathmatch / Team Deathmatch (`deathmatch 1`)
- **`info_player_deathmatch`:** Place well-spaced pads facing open room centers to avoid wall spawns and telefrags.

### Bagman / Grab da Loot (`deathmatch 1`, `teamplay 1`)
- **Team Palette & Attribution Conventions:** Team 1 (`style 1`, Dragons) uses **Red / Black**; Team 2 (`style 2`, Nikki's Boyz) uses **Yellow / Olive-Green**. Format `worldspawn` `"message"` as `"Level Name\nAuthorName"`.
- **`dm_safebag`:** One safe bag per team base. **Community convention:** Do not gate safes behind manual button/door switches — keep safes directly raidable, and keep approaches out of deep water so runners can shoot while fighting to/from the safe.
  - **CRITICAL (Prevent Floating Safebags):** Unlike weapon/ammo drops (`MOVETYPE_TOSS`), `dm_safebag` uses **`MOVETYPE_NONE`** and never drops to the floor! Its model (`money_lg.md2`) has `min_z = -14.96` (`~-15`), so always set `dm_safebag` origin to **`Z = floor_z + 15`** (NOT `+24` or `+32`, which makes it hover in mid-air).
- **`dm_props_banner` (Team Flags):** `style 1` = Dragons (red), `style 2` = Nikki's Boyz (yellow). The entity origin sits at the base of the diagonal wall pole — anchor it directly onto a real wall or pilaster bracket so it never floats disconnected in mid-air (and verify bracket depth if targeting older KPX builds with banner scale quirks).
- **`dm_cashspawn`:** Spawns cash drops.
  ```text
  {
  "classname" "dm_cashspawn"
  "origin" "0 0 64"
  "type" "cashroll"
  "angle" "90"
  "speed" "10"
  }
  ```
  - **CRITICAL:** Always set `"type"` to `"cashroll"` or `"cashbag"`. Omitting `"type"` passes a `NULL` string pointer in the stock SDK and can crash on map load!
  - Spawner cadence is driven by `g_cashspawndelay` (default `5`: roll every 5s, bag every 10s, up to the active cash-item limit).
- **Static cash/prop entities:** `item_cashroll`, `item_cashbagsmall`, `item_cashbaglarge` (uses `"currentcash"`), `props3_cash`.

### Crash Mod (`bom_` / `vip_`)
- **Spawns:** `info_crash_start` (Crash Squad / CT) and `info_gang_start` (Crenshaw Mafia / T).
- **Objectives (brush entities):**
  - Bomb maps (`bom_`): `>= 2` `trigger_bomb` zones.
  - VIP maps (`vip_`): `>= 1` `trigger_vip` escape zones.

### Power2 & Colors CTF
- Supported via Boiler Room's extended `kingpin.fgd` (`power2_`, `ctf_` prefixes).

---

## 2. Engine-Specific Entity Gotchas

- **`lightflare` (shares spawn path with `light`):**
  - **Must set `"spawnflags" "2"`** (`FLARE`) — classname `lightflare` alone does not activate flare rendering!
  - `"health"` = flare radius (default `24`). Add flag `4` (`"spawnflags" "6"`) for fixed screen size regardless of distance/angle.
  - `"dmg"` = type: `0` Normal, `1` Sun (**uses `"origin"` as a direction vector from `(0,0,0)`**, not world position!), `2` Amber, `3` Red, `4` Blue, `5` Green (`> 5` rejected).
  - Hard cap: **127 flares per map**.
- **`junior` vs dynamic `light` (Directional Model Lighting):**
  - `junior` always registers as a directional model light source (omitted/zero `light` defaults to `300`; registered strengths `< 128` clamp up to `128`). Color (`_color`) is quantized to 1 decimal place and origin to whole units. Switchable via `"targetname"` + `"style" >= 32`.
  - Ordinary `light` only acts as directional model lighting if it has **`"spawnflags" "8"` (`DYNAMIC`)**, `light > 100`, and does **not** have `FLARE` (`2`).
  - Hard cap: **512 directional sources per map** (engine picks up to 3 visible unobstructed sources within `1.5 * strength` for each model). Toggleable via `r_directional_lighting` in SP.
- **`func_wall` spawnflags:**
  - `1` `TRIGGER_SPAWN`, `2` `TOGGLE`, `4` `START_ON`, `8` `ANIMATED`, `16` `ANIMATED_FAST`, `32` `SURF2_ALPHA`. (Only needed for lit alpha on unpatched stock 1.21; prefer world `SURF_TRANSLIGHT` `0x10000` on MH11+/KPX.)
- **`target_lightramp`:**
  - Removed in vanilla deathmatch, **re-enabled in MH Community Patch**.
  - Must set `"target"` (light's `targetname`), `"message"` (two different lowercase letters `a`–`z`, `a`=dark, `m`=normal), positive `"speed"` (no nonzero default), and **`"spawnflags" "1"` (`TOGGLE`)** if triggered more than once.
- **Reserved Skill/Mode Spawnflags:** Flags **`256+`** (`!Easy`, `!Medium`, `!Hard`, `!Deathmatch`) are shared across all entities; never overload them in custom `.fgd`/`.def` definitions.
- **`target_splash` (`sounds 8` / `TE_SFXSMOKE2`, source-verified in `G_TARGET.C` & `cl_tent.c`):**
  - Every smoke puff has a hardcoded **`1.8`-second fade-in** (`fade_time = 1.8f`), and setting `deadticks < 2` (`life < 1.8`) triggers the renderer's `past_life` branch and suppresses early drawing.
  - **Slow-rising opaque mist bank (*Duke Burger* kitchen fryer technique):** Start emitters slightly below the visible rim with low `fxdensity` (`3`–`5`), `deadticks 6`–`10`, `firetype 32`, and no `rotate` so clouds finish fading in right as they cross the threshold players see.
  - **Unclamped `alphalevel` for faster-moving puffs:** Unlike `props_steam_machine`, `G_TARGET.C` writes `self->alphalevel` raw (`gi.WriteByte`), `cl_tent.c` scales by `0.1f`, and both retail (`ref_sfx_draw.c`) and KPX (`gl_sprfx.c`) clamp final `alpha` to `1.0` before drawing — so `alphalevel 16`–`18` makes faster `rotate` spray puffs hit full opacity in `~1.0s` while still fading out smoothly.
  - Avoid `target_splash` `sounds 2` inside white steam or underwater — it spawns dark palette-176 specks.
- **`props_steam_machine` (`TE_SFXSTEAM`):**
  - `thudsurf` and `thudsnd` clamp strictly to **`1..10`** (any value `> 10` silently resets to `5`!).
  - Place the origin cleanly **above any water vis-plane** — origins below a water surface can be culled by `MULTICAST_PVS` when viewed from dry ground.
- **`target_speaker` & Kingpin Ambient Soundscape (source-verified in `snd_dma.c` & `G_target.c`):**
  - **Looped speakers ignore `"attenuation"`!** Looped `target_speaker` (`spawnflags 1`, `ent->s.sound`) hardcodes `SOUND_LOOPATTENUATE = 0.003` (`~333`–`413u` audible cutoff) regardless of its `"attenuation"` key. Clustering multiple identical looped speakers sums their volume (`S_AddLoopSounds`) for strong up-close punch, but does **not** extend range past ~413u.
  - **True long-range continuous sound (`attenuation 2` ≈ `~1,080u` / `attenuation 1` ≈ `~2,000u+`):** Only **triggered (non-looped) `target_speaker`** (`gi.positioned_sound`, omit `spawnflags`) obeys `"attenuation"`. To build seamless long-range ambient roars (geysers, waterfalls, turbines), bake a `22050 Hz` 16-bit mono `.wav` with a **sine/cosine equal-power fade-in/fade-out envelope** (`sin(pi * t / L)` so overlapping energies sum cleanly: `sin² + cos² = 1`) and drive **two alternating triggered speakers** (`targetname` `foo_a` / `foo_b`, `attenuation "2"`) with two zero-drift staggered `func_timer`s (`wait "3.2"`, `pausetime "0"` and `wait "3.2"`, `pausetime "1.6"` — no `random`)!
  - **Click-free custom loops & no native pitch key:** Neither looped nor triggered `target_speaker` exposes pitch in stock Kingpin — pre-bake pitched/layered `22050 Hz` 16-bit mono PCM `.wav` assets offline (`~2.5`–`3.0s` long, crossfaded ends aligned to the cleanest continuous **zero-crossing** so the wrap is click-free).
  - **Stock WAV traps:** Stock `world/mov_watr.wav` is **0 bytes (silent)**, and `world/steam2.wav`, `steam3.wav`, and `splashes.wav` are non-looping fade-out bursts. Always verify stock WAV size and seamlessness before looping them.
  - **Layered ambient soundscape recipe:** Don't leave maps dead silent — place ear-level looped speakers for local texture (`world/waterfall`, `world/water1`, `world/lightf_hum`, `world/mach_lt`, `world/harboramb`, `world/amb_wind`), layer far-field triggered crossfade speakers on major landmarks, and add subtle map-wide periodic accents (`func_timer` with `wait` + `random` -> triggered `target_speaker` with `attenuation "-1"`, `volume "0.35"`, e.g. `world/foghorn`).

---

## 3. Proven Boiler Room Mapping Tricks

1. **Static custom prop models without custom game code** (*Duke Burger*):
   Place a `weapon_blackjack` with `"model" "models/..."`. Because players spawn carrying the pipe, they never pick up the entity, turning it into a zero-code static prop.
2. **Tinting entity/model lighting cleanly** (*Mineycrafta*):
   Entities sample lightmap color directly below their center. To pick up a colored spotlight without flooding the floor, place a tiny invisible brush textured with a 100%-transparent TGA directly beneath the entity center so `light` paints that hidden surface.
3. **Sharp shadows without BSPX `_lmscale`** (*Duke Burger*):
   Since `ericw` `_lmscale` on bmodels is broken and stock Kingpin lacks BSPX decoupled lightmaps, shrink the texture scale (e.g. `0.063x`) on a smooth solid texture where crisp shadow edges are needed. Monitor face extents so `width * height <= 867`!
4. **Control `func_explosive` debris origin** (*Duke Burger*):
   Debris spawns at the center of the entity's bounding box. Add a small hidden solid brush inside the `func_explosive` to pull its bbox center to the exact explosion origin you want.
5. **Shoot-only `func_button` (prevent through-wall pressing)** (*Everyone's Mortal But Me*):
   Manual `+use` checks a fixed radius around the entity bbox center, while weapon hits check every solid brush. Add a distant hidden brush inside the `func_button` to shift the bbox center out of player reach while keeping the visible button shootable.
6. **Make `trigger_gravity` affect NPCs/items on spawn** (*Everyone's Mortal But Me*):
   `trigger_gravity` only engages while an actor/item is airborne. Spawn targets atop a `func_wall` and remove it 2 seconds later via `trigger_always` (`delay 2`, `killtarget`), dropping them into the gravity field.
7. **Crawlable vents & low shafts** (*Duke Burger*):
   Use `CONTENTS_LADDER` (`0x20000000`) + `CONTENTS_MIST` (`0x40`) enclosing hidden 5-unit step brushes — Kingpin automatically climbs steps of 1–5 units, pulling crouching players smoothly through vents.
8. **Silent fall-damage pads** (*Lamont World Arena*):
   Place a thin `trigger_push` aimed upward (or softening Z velocity) just above hard landing floors to absorb fatal fall velocity cleanly.
9. **Fix `target_spawner` infinite-item leaks** (*Lamont World Arena*):
   Dropped/spawned items respawn endlessly and can leak or accumulate. Funnel discarded items into a pit sealed by `func_areaportal` containing a crushing `func_door` to destroy extras.
10. **Dense walkable foliage & crops** (*Mineycrafta*):
    Build crossed brushes as `func_detail_illusionary` with `"_mirrorinside" "1"`, `"_noclipfaces" "1"`, and invisible alpha textures on end caps so stalks don't clip each other or block players.
11. **Multiple sky/ambient colors in one map** (*Lamont World Arena*):
    Place individual `light` entities with `"_sunlight2" "1"` and `"_suntexture" "<sky_tex>"` instead of relying solely on global `worldspawn` `_sunlight2`, allowing distinct sky illumination per courtyard.
12. **True floor reflections** (*3DMark 2001*):
    Duplicate and mirror the room upside-down beneath a `SURF_TRANS66` floor, place a 1-unit `alpha`-textured light-blocking sheet just under the floor, add an upward `_sun2` / `_sunlight3` lower dome for the inverted half, and use a custom 2048×2048 `winrefl.tga` on `SURF_WNDW66` faces seen from below.
13. **Water gameplay, realistic capping/drains, grates & alpha-sorting hygiene** (*Team StackedWater*):
    - **Underwater combat & easy water exits:** Players **cannot fire while submerged** in Kingpin (`waterlevel == 1` shallow ankle/waist-deep `~16`–`36u` still lets players run and shoot freely!). Keep primary Bagman/DM combat lanes, safe approaches, and high-traffic walkways dry or shallow; reserve deep water for flanks, vertical columns, and geyser escapes. Around deep plunge pools and waterfall basins, build **auto-steppable `<= 12–16u` terraced exit steps** (within Kingpin's `18u` step height) so players walk smoothly out in any direction instead of fighting Kingpin's awkward water-jump physics.
    - **Non-swimmable waterfalls & exact `SURF_FLOWING` direction/speed:** Use **`CONTENTS_MIST` (`0x40`)** on decorative/non-swimmable vertical waterfalls (players can overpower `CONTENTS_CURRENT_DOWN` by jump-swimming). In `gl_warp.c`, `SURF_FLOWING` scrolls pixels visibly in the **`+U` world direction** at a fixed `32` texels/sec — set `U = (0, 0, -1)` for downward falls (`(0, 0, +1)` for upward geysers) and crank the flow-axis texture scale (`4.5×`–`14×`, paired with denser vertical foam streaks in custom textures) for realistic plunging speeds (`144`–`448 u/s`).
    - **Realistic water sources, caps & outlets (hydrologic continuity):** Never let a waterfall, water wall, or geyser appear out of bare solid rock/concrete or abruptly vanish into a flat floor. Always cap BOTH ends cleanly:
      - *Sources:* Overhead steel drain nozzles with flush solid 3D `+` cross-bars, roof spillway gutters feeding eave overflow scuppers, or sunken lit intake grates under geysers.
      - *Outlets / drains:* Framed floor drain grates paired with matching under-deck outfall grates pouring into the pool below, or recessed concrete storm-drain channels (`~6u` deep) filled with fast outward-flowing water emptying into a main basin beneath flush solid 3D steel cross-bars (`~2u` flush/recessed so players never snag).
      - *Impacts & thresholds:* Mask geyser water-column-to-steam transitions with a slow-rising + rotated-fast dual mist collar (`TE_SFXSMOKE2`), and add subtle water splashes where upper streams hit gutters/pools.
    - **Grate rules (no skybox bleed, no one-sided x-ray containers):**
      - Never put `SURF_ALPHA` grates directly over skybox/void — they expose the skybox and cause Hall-of-Mirrors smearing when panning the camera. Use non-alpha grates or recessed solid channels with 3D opaque steel cross-bars.
      - Never put a see-through `SURF_ALPHA` grate on the top of a hollow room or shipping container without matching it on the underside; otherwise players see inside from above while the ceiling inside looks solid.
    - **Zero water seams, unbroken vertical swim columns & preventing glass-vs-water alpha fighting:**
      - Make stacked swimmable vertical water columns **one unbroken water volume** (keep structural framing posts/belts strictly outside the water!) — splitting them with a mid-height air gap or narrow aperture lets players breathe in the gap and makes swimming straight up frustrating.
      - Whenever contiguous water *must* be split into touching brushes (e.g. an H-shaped pool), keep zero gap between them and set `SURF_NODRAW` on every shared internal face so no internal water planes appear.
      - OpenGL `R_DrawAlphaSurfaces` sorts translucent brushes loosely — placing a translucent glass brush flush against `CONTENTS_WATER` behind it causes the water to visually override the window! Fix by leaving a clear air gap (`>= 12–16u`) between the glass and water, setting `SURF_NODRAW` on the water-facing back face of the glass (single-sided pane), and building **real 3D opaque steel mullions & transom bars** so the window frame writes cleanly to the depth buffer.
14. **Window, crate & light UV alignment, architectural grounding & movement flow** (*Team StackedWater*):
    - **Exact window alignment (`pvglass/pv_g6` & `pv_g8`):** `pv_g6` (`64×64`) has `32×32` panes (`2×2`) and `pv_g8` (`64×64`) has `32×64` panes (`2×1`), with black mullion stripes centered on `0` and each cell boundary. Anchor UVs to brush corners and snap scales to whole integer pane counts so black stripes sit **100% flush with every side of the brush** (zero cut-off slivers!). When using real 3D steel mullions, scale the glass texture so its baked black stripes hide directly behind the 3D mullions instead of creating double lines. Never let a floor/wall grid loop slice through a skylight — emit each skylight as one unsplit brush fitted edge-to-edge (`fit_all`).
    - **Crates, containers & light fixtures:** Fit wooden crate faces edge-to-edge (`fit_all`), fit corrugated container walls vertically (`fit_v`), and fit recessed fluorescent tube lenses (`fit_all`) with opaque metal side housings so frames and light tubes never look split or miscentered. Ensure underwater/wall light fixtures actually emit light (`SURF_LIGHT` + a nearby point light directly in front of the lens) and audit symmetric sides so no fixture is missing its emissive brush face.
    - **Two-stage `trigger_push` & `32×32×72` standing hull:** `trigger_push` fires the instant a player's *head* (`foot + 72`) enters it. On underwater vertical shafts/geysers, extend the straight-up vertical lift until the player's feet clear the ceiling/lip (`Z_top >= ceiling_z + 64`) and start any lateral vault trigger strictly above that height. Leave generous standing headroom (`>= 84–96u`) above stairs and through arches/doorways so players never crouch or bonk mid-jump.
    - **Snag-free clipping & grounded architecture:**
      - Keep beveled `CONTENTS_PLAYERCLIP` ramps around protruding wall panels/signs **strictly inside the supporting wall's corners** so they never extend past an edge into open air and snag wall-hugging players.
      - Wrap low overhead ceiling lights (especially in spawn rooms) in beveled clip frustums so jumping into them rolls the player smoothly down and away.
      - Put fence/windbreak posts strictly on the *outward* side of walkable edges; avoid unexplained invisible walls over open skybox drops (use visible railings/windbreaks + outer backdrop geometry so the level never looks like it's floating in void).
      - Keep adjacent structures flush (`0u` gap instead of useless `8`–`16u` dead cracks players get wedged in), mount ladders strictly clear of doorways and weapon pickups, keep overhead cross-beams `>= 84u` above stairs/ramps, support staircases solidly against walls/walkways (no floating side-overhangs), enclose cashdrop wall openings (`dm_cashspawn`) with dark backing walls and overhead drop hoppers instead of leaving see-through holes to void, and verify `dm_safebag`, weapons, and `dm_props_banner` (team flags) sit cleanly grounded or attached to real brackets rather than floating.
    - **Stock assets, cross-engine props & automated live verification:**
      - Check your stock Kingpin install (`<kingpin_dir>\main\textures` / `pak0.pak`) and stock Kingpin singleplayer maps for authentic signage, control panels, windows, pipes, and industrial decorations before authoring custom textures from scratch.
      - Atmospheric modded-server props (`props_roof_vent`, `props2_buoy_animate`) enhance KPX / modded servers while vanishing harmlessly in stock `1.21`; keep core gameplay 100% vanilla `IBSP v38` (`-q2bsp -noallowupgrade`).
      - **Live engine testing hygiene:** When automating screenshots or physics traces (`viewpos` + `logfile 2` via `+exec`) in KPX/stock Kingpin, back up and restore user configs (`kpx_config.cfg`, `config.cfg`, `kpx_mapplays.dat`, `qconsole.log`), delete all temporary maps/cfgs/`svauto_*.dm2` demos in a `finally` block, and run screenshot captures in `teamplay 0` so Bagman's spectator team-select overlay doesn't cover the view. Also sweep a `32×32×72` hull along wall-hugging stair/corner paths and inspect real `.dm2` playtest demos to catch movement snags before release.

---

## 4. Release Packaging Standards (`txt/` & `pics/`)

- **Map Write-Up (`main/txt/<mapname>.txt`):** Include a plain-text readme matching the BSP filename with Title, Filename, Author, Game Modes, Inspiration/Concept, Layout & Features, Spawns/Weapons/Custom Assets inventory, Construction tools, Credits, and Installation instructions.
- **Post-Game Voting Thumbnail (`main/pics/<mapname>.pcx`):**
  - Exact size **`192×128`**, **8-bit indexed PCX v5** (`bpp=8`, `planes=1`).
  - Double 1px border: outer 1px `(255, 255, 255)` (most common on `team_*.pcx` and `bom_dukeburger`) or `(221, 221, 221)`, inner 1px **`(167, 170, 167)`** (`#A7AAA7`).
  - Quantize interior (`188×124`) to **`<= 253` colors** (indices `0..252`), store border colors in `253`/`254`, and set **index `255` = `(255, 0, 255)`** with **zero pixels using index 255** (index 255 is transparent in Kingpin).
  - *Tooling safety:* Convert `.pcx`/`.tga` previews to `.png`/`.jpg` before visually inspecting with `read_file`.

---

## 5. VIS Optimization, HINT Brushes & In-Game Debugging

- **Structural vs Detail Discipline:** Keep outer hull walls, major room dividers, floors, and ceilings structural (`worldspawn`). Convert pillars, trims, pipes, crates, cylinders, staircases, and angled brushwork to `CONTENTS_DETAIL` (`0x8000000`) or `func_detail*` so `vis` finishes in seconds instead of hours and does not leave Hall-of-Mirrors (`HOM`) cracks.
- **HINT Brushes (`SURF_HINT` `0x100` + `SURF_SKIP` `0x200`):** Place an axial or angled `hint` face across L-corridor corners or tall doorways (`skip` on the other 5 brush faces) so players around a corner don't draw the next room. Remember `qbsp` also auto-splits the world on every `1024`-unit boundary (`-maxnodesize`).
- **TrenchBroom Portal Inspection:** After `qbsp`, load `<map>.prt` in TrenchBroom (`File -> Load Portal File`) to inspect where massive rooms aren't being broken into leaf portals.
- **In-Game Renderer Console Checks:**
  - `gl_showtris 1` — visualize exactly which triangles the engine is still drawing behind walls! On stock OpenGL (`gl_ext_multitexture 1`), run `gl_ext_multitexture 0` then `vid_restart` first so wireframe overlays render cleanly.
  - `gl_lockpvs 1` — freeze the PVS from your current leaf and walk around to verify which portals are culled or leaking visibility.
  - `gl_clear 1` — clear the framebuffer to bright solid color each frame so any HOM / sky gap flashes noticeably.
  - `gl_fog 0` — disable fog temporarily (works in SP / `deathmatch 0`).
  - `sky <name>` — hot-swap skybox sets live in `main/env/`.
