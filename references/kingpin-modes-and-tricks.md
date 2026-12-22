# Kingpin Game Modes, Proven Tricks & VIS Debugging

Compiled from The Boiler Room TrenchBroom Guide, all five Boiler Room map writeups (*3DMark 2001*, *Duke Burger*, *Everyone's Mortal But Me*, *Lamont World Arena*, *Mineycrafta*), Kingpin Source Mapping Notes, and validated `hypov8` VIS/PVS techniques.

---

## 1. Game Mode Entity Checklists

### Singleplayer (`deathmatch 0`)
- **`info_player_start` & clean starting loadout:** Mandatory for SP spawn and solo engine testing (`map <name>`). Never scatter starting gear loose on the floor in front of the spawn — stack starting items directly above `info_player_start` so they drop onto the player and auto-pickup cleanly on frame 1.
- **Hostile AI aggro rules (source-verified in `g_ai_memory.c`):** Setting `"cast_group" "2"` (or higher) alone only creates a `MEMORY_TYPE_ENEMY` record; `AI_FindTarget` will **not** attack until `MEMORY_HOSTILE_ENEMY` is set! Outside retail episode hooks, hostile NPCs only open fire when:
  - The player crosses an **`ai_territory`** brush (matching `cast_group`, `"moral" "7"` > `MORAL_HAPPY`, `"angle"` pointing inward into their turf, `"dmg_radius"` trespass radius) and either lingers past their warning, pushes past `dmg_radius`, or carries a raised weapon.
  - The player touches an **`ai_event_hostile`** brush (matching `cast_group`) in line of sight.
  - A trigger fires the enemy's `targetname` (`cast_use` -> `AI_MakeEnemy`) or activates a triggered spawn (`spawnflags 2`), ideally grouped with `"localteam"` squad tags so squadmates chain-aggro cleanly.
  - The player walks within `200u` (`AI_NOT_HOLSTERED_RANGE_1`) with an unholstered firearm (holstered weapons and the flashlight do not trigger this).
- **Looping NPC patrols & combat spots:** Give any guard/thug who is not actively posted at a specific landmark (door, safe, gate) or contextual idle (desk, booth, conversation) a closed **looping patrol path** using `path_corner_cast` entities (`targetname` -> next `target`, looping back to the start; set `spawnflags 32` `IMMEDIATE_FOLLOW_PATH` on the NPC to patrol on spawn). Ensure every `ai_combat_spot` sits completely in open air (overlapping any solid brush logs `Warning: ai_combat_spot in solid` and disables it).
- **Friendly NPCs, hub life & breakable safety:** Friendly/neutral NPCs (`cast_group 1` or `0`) belong in city hub streets and safe transitional areas as well as inside bars (`bar_*`). **Every `cast_group 1` friendly MUST set `"name"`** (`g_cast.c` warns and rejects unnamed friendlies); set negative `"currentcash"` (e.g. `-25`/`-50`) for hireable muscle. Because breaking crates or boards forces the player to draw a weapon (which spooks or turns nearby NPCs hostile), **keep breakable props cleanly away from friendly, neutral, or non-combat NPCs**.
- **Authentic SP weapons, cash & boss drops:**
  - **Weapons in crates:** Never leave firearms lying bare on streets or empty floors in SP — place weapons and key ammo inside `props_crate_bust_32`/`48`/`64` or `props_ammocrate_bust` (`"item" "weapon_..."`) tucked into plausible storage alcoves or back rooms.
  - **Cash economy (`g_items.c`):** Primary player income comes from enemies' `"currentcash"` dropped on death. `item_cashbagsmall`/`item_cashbaglarge` default to `0` (`"Counterfeit money! 0 dollars found"`) unless `"currentcash"` is explicitly set; place bonus stashes inside safes, lockboxes, or on desks rather than loose on bare floors.
  - **Boss drops (`cast_death_use`):** Set `"item"` (key/objective) and `"deathtarget"` directly on the boss so keys and victory/unlock events trigger strictly upon death.
- **Map transitions & companion Pawn-O-Matic (`pawn_<name>.bsp`):** Reference destination trigger targets as `levelname$targetname` (e.g., `pawn_myhub$myhub` out and `myhub$pawn_myhub` back). On the companion `pawn_` map, set `"episode" "6"` (`EP_RADIOCITY`) for full arsenal/mod/armor stock with a clean generic greeting, and match **exact retail `pawn_*` framing (`pawn_sr`/`pawn_pv`/`pawn_rc`)**:
  - Stand the player on a raised `+32u` step/pad so the **service counter top is at the exact same Z as the player's feet (`player_z - 24`)** — a higher counter hides the bottom Exit row of the 3D menu!
  - Place `pawn_o_matic` **`64u` in front of `info_player_start`** at `Z = player_z + 6..12`, facing the player.
  - Keep a `128u`-wide window opening (`±64u` from center) and keep security bars/glass strictly **behind the center gap (`Y <= pawn_y`)** so neither left nor right 3D menu panel clips into bars or glass.
  - Place the `cast_runt` shopkeep **right behind the counter window** (~`25u` behind `pawn_o_matic`, `89u` from player, `Z = player_z - 24`) — never timidly far back in the room where he couldn't plausibly hand over goods.
  - Omit `"episode"` on standalone custom main maps so `EP_HiredGuys` works cleanly.
- **Player guidance — F1 Notepad vs. center-screen messages:** Kingpin rarely uses center-screen text (`centerprintf`) to tell players what to do — skip `trigger_relay` `"message"` banners whenever world audio/visual feedback (lights snapping on, fan spinning up, shutter opening, steam cutting out) already communicates the event clearly. Retail SP conveys item nudges and leads via the **F1 Notepad** (`picnote`), written in-character in first-person lore voice, paired with NPC speech and environmental signposting. *(Source-verified SDK note: retail Kingpin 1.21 `#if 0`s out `SP_target_help` in `g_target.c` and hardcodes `HelpComputer()` -> `EP_PlayerLog()` in `p_hud.c`/`ep_log.c` to the 6 retail episodes, so standalone vanilla `.map`s have no built-in entity to write custom notepad entries — full SP mods like *Nightwork at the Factory* ship a custom `gamex86.dll` for custom notepad logs; unless targeting a custom DLL / KPX notepad entity, rely on environmental cues and NPC signposting, and keep any rare centerprint pure ASCII wrapped `<= 38` chars per line.)*
- **Swinging doors, turning valves & rotating assemblies:** Use **`func_door_rotating`** (with a `CONTENTS_ORIGIN` hinge brush, `distance 90`, `speed 65–120`) for every hinged wooden/metal door, cropping asymmetric door sheets (`floors/dr_st_m2`: leaf `u=8..64, v=16..126`) and flipping U on whichever face puts the handle on the hinge side. Reserve vertical-sliding `func_door` strictly for rolling steel warehouse shutters/gates. Build interactive **handwheel valves and cranks** as **`func_door_rotating`** around a centered `CONTENTS_ORIGIN` shaft pivot (`spawnflags 64` `DOOR_X_AXIS` or `128` `DOOR_Y_AXIS`, `distance 360–720`, `wait -1`, `target`) so valves visibly **turn** instead of pushing into a wall like a `func_button`. On `func_rotating` fans/machinery, put **only the blades/rotor** inside `func_rotating` around its `CONTENTS_ORIGIN` pivot so only the moving part spins.
- **Measured `CONTENTS_MONSTERCLIP` around furniture:** Avoid rigid full-height clips over desks/tables that could block hired goons following player parkour; instead, place minimal `CONTENTS_MONSTERCLIP` step/lip bumpers strictly where NPCs would otherwise accidentally walk up onto furniture (forcing them to at least jump intentionally) and route `ai_combat_spot` / patrol nodes around furniture rather than straight across it.
- **Cutscene engine (`misc_cutscene_camera` / `misc_cutscene_trigger` / `misc_use_cutscene`):** **Never** set `"duration"` on cutscene triggers (causes a 60-second black fade on map load or Pawn-O-Matic return). Always set `"accel"` (e.g. `"2.5"`) on moving cameras (`ent->speed` starts at `0` and will not move without `accel != 0`); `target2` pointing to an `info_notnull` smoothly tracks focal targets (`FollowEnt`).
- **Bot/AI navigation & hired goon followability:** Companion files live in `main/navdata/<mapname>.nav` (`ROUTE_VERSION=4` binary graph; keep playable AI coordinates strictly inside `±5000` `MAX_MAP_AXIS`). Always pair `CONTENTS_PLAYERCLIP` with **`CONTENTS_MONSTERCLIP` (`0x30000`)** so NPCs and hired goons share smooth, snag-free geometry with the player. Set **`wait -1`** (stay permanently open) on every keyed (`key 1..10`) or switch-unlocked (`key -1`) door so hired goons never get stranded behind a re-closing locked door, and pair vertical `func_plat` lifts with a walkable staircase so goons can climb every floor alongside you.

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
  - **Placement discipline & wall-bleed audit:** Keep `lightflare` entities **separate** from offset room-fill `light` entities — place every flare `4–8u` cleanly in open air in front of the actual bulb, neon tube, or lamp lens producing it (never sunk inside solid masonry or clip brushes!), sized (`"health"`) to match the fixture rather than tiny dots floating in empty space, and visually inspect thin walls from the back side to confirm zero flare bleed-through.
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
  - **Direction vector trap (`g_joe_misc.c`):** `steam_think` calls `gi.WriteDir(ent->s.angles)` directly! `"angles"` is a **unit direction vector `(X, Y, Z)`**, NOT Euler angles and NOT `angle -1` (setting `angle -1` puts `-1` in `angles[1]`, firing sideways along `-Y`!). Use **`"angles" "0 0 1"`** to shoot straight up.
  - `thudsurf` and `thudsnd` clamp strictly to **`1..10`** (any value `> 10` silently resets to `5`!).
  - Place the origin cleanly **above any water vis-plane** — origins below a water surface can be culled by `MULTICAST_PVS` when viewed from dry ground.
- **`elements_raincloud` / `elements_snowcloud` (`g_joe_misc.c`):**
  - **Brush-entity trap (`PF_setmodel: NULL` crash!):** Both `elements_raincloud` and `elements_snowcloud` are **brush entities** (`SOLID_BSP` -> `gi.setmodel(self, self->model)`) whose brush `mins`/`maxs` define the rain/snow drop box (`fxdensity` defaults to `400`, range `1..1000`). Spawning them as point entities without a brush immediately crashes map load with `ERROR: PF_setmodel: NULL`!
- **`target_speaker` & Kingpin Ambient Soundscape (source-verified in `snd_dma.c` & `G_target.c`):**
  - **Looped speakers ignore `"attenuation"`!** Looped `target_speaker` (`spawnflags 1`, `ent->s.sound`) hardcodes `SOUND_LOOPATTENUATE = 0.003` (`~333`–`413u` audible cutoff) regardless of its `"attenuation"` key. Clustering multiple identical looped speakers sums their volume (`S_AddLoopSounds`) for strong up-close punch, but does **not** extend range past ~413u.
  - **True long-range continuous sound (`attenuation 2` ≈ `~1,080u` / `attenuation 1` ≈ `~2,000u+`):** Only **triggered (non-looped) `target_speaker`** (`gi.positioned_sound`, omit `spawnflags`) obeys `"attenuation"`. To build seamless long-range ambient roars (geysers, waterfalls, turbines), bake a `22050 Hz` 16-bit mono `.wav` with a **sine/cosine equal-power fade-in/fade-out envelope** (`sin(pi * t / L)` so overlapping energies sum cleanly: `sin² + cos² = 1`) and drive **two alternating triggered speakers** (`targetname` `foo_a` / `foo_b`, `attenuation "2"`) with two zero-drift staggered `func_timer`s (`wait "3.2"`, `pausetime "0"` and `wait "3.2"`, `pausetime "1.6"` — no `random`)!
  - **Click-free custom loops & no native pitch key:** Neither looped nor triggered `target_speaker` exposes pitch in stock Kingpin — pre-bake pitched/layered `22050 Hz` 16-bit mono PCM `.wav` assets offline (`~2.5`–`3.0s` long, crossfaded ends aligned to the cleanest continuous **zero-crossing** so the wrap is click-free).
  - **Stock WAV traps:** Stock `world/mov_watr.wav` and `world/stp_watr.wav` are **0 bytes (124B header-only silent)**, and `world/steam2.wav`, `steam3.wav`, and `splashes.wav` are non-looping fade-out bursts. Always verify stock WAV size and seamlessness (see [kingpin-stock-catalog.md](kingpin-stock-catalog.md)).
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
15. **Valve-220 Sign UVs, Flag Hygiene, `ericw-tools` Colored Radiosity & Architectural Grounding** (*Xmas Tinsel Depot* & *Iron Wharf*):
    - **Avoid mirrored text on `north` (+Y) and `west` (-X) faces & align ALL textures:** Viewing a box from outside, Left->Right is `(+1,0,0)` on `south`, `(-1,0,0)` on `north`, `(0,+1,0)` on `east`, and `(0,-1,0)` on `west`. Always negate `u_axis` and set `u_off = +(u_start + span_u) / su` on `north`/`west` sign, poster, and door faces so lettering reads cleanly left-to-right (never backwards `TIXE`). Ensure **every** texture across the level (bricks, girder/alpha railings, multi-pane windows, light lenses, crates, trims, tires, valves, manholes) is aligned cleanly to its brush bounds with zero mid-pattern cuts or wrap gaps.
    - **Zero coplanar brush overlap, skewed 3D cables/railings & sealed floors:** **Never overlap coplanar brushes anywhere** (guaranteed z-fighting). Build diagonal overhead cables/wires and sloped stair handrails by shifting individual brush vertices into clean, thin **skewed 3D convex prisms** joined flush end-to-end — never chunky axis-aligned stair-stepped boxes. Extend every floor slab cleanly into its enclosing outer walls (zero perimeter cracks, floating pilasters, street pits, or exterior skybox seams), give hanging/projecting exterior signs real 3D housing thickness and bracket clearance, keep flat wall posters `<= 1u` deep (`CONTENTS_MIST` or smooth clip ramps), and never tuck signs behind structural beams.
    - **Large bodies of water, puddles & steam grounding:** On expansive harbors/oceans, use a **large UV scale (`2×–4×+`)** paired with **`SURF_WARP` (`0x8`)** and **worldspawn fog** so distant water fades smoothly instead of tiling like a small grid into a hard skybox wall. Never drop bare uncontained water blocks onto dry streets or basement floors (build recessed basins/curbs, and set `_shadow -1` on thin puddles so water never casts box shadows). Ground every `props_steam_machine` on a real pipe flange, boiler vent, or recessed manhole/grate and verify its `"angles"` unit direction vector shoots outward, never into a wall or out of bare pavement.
    - **Prefab Anchor Catalog & stock model preference:** Never stamp prefabs blind or clutter `.map` prefabs with `info_null` markers — consult [prefab_catalog.csv](prefab_catalog.csv) or run `kp_prefab.py inspect <name>` first to verify exact convex-brush local bounds, mount type (`floor`/`ceiling`/`wall`), Z-anchor offset, and prop identity (avoiding backwards dumpsters/booths, floating bottles/panels, head-height low-ceiling pendants, or misidentified scrap-car stacks). Where Kingpin already includes a detailed placeable stock model (`light_chandelier`, `light_sconce`, `light_pendant`, `light_deco_sconce`), prefer the stock model over crude brushwork substitutes; apply `_phong 1` (`_phong_angle 60`) to barrels, pipes, wheels (with tire-side textures on wheel faces), and rounded shapes.
    - **Flag bitmask & texture-cache hygiene:** Verify true Kingpin bitmasks (`SURF_ALPHA = 0x1000`, `SURF_WNDW33 = 0x4000`, `SURF_WNDW66 = 0x8000`, `SURF_TRANSLIGHT = 0x10000`) — never confuse `SURF_ALPHA` with Q2R's `0x02000000` (`tin`/`SURF_SNOW` leak hazard) or put `SURF_ALPHA` on 24-bit opaque TGAs (`sprites/mt_pv_v7`) or on metal frame sides of mixed-texture sign/grate brushes. Always set `"spawnflags" "2"` on `lightflare` entities or flares will not render.
    - **Colored `.wal` radiosity, `-addmin` & fast large-map bakes (`ericw-tools 2.0`):** Always pass `-defaultpaths 0 -addmin -path "<meta_dir_with_colormap_and_wals>" -path "<kingpin>\main"` (including `pics/colormap.pcx` + `.wal` files) so `light` emits true colored bounce light without flattening dark shadows. On large `QBSP` maps, pass `-subdivide 384` to `qbsp` to stay under the `867`-sample `s_blocklights` cap, use self-lit `_minlight 0.95` instead of `SURF_LIGHT` on far offshore vista windows (avoids multi-hour bounce ray storms), and use `-extra -addmin -emissivequality low -surflightsubdivision 32 -bounce 2 -bouncelightsubdivision 192 -gate 0.04 -soft` for fast crisp radiosity.
    - **Architectural grounding, prop spacing, foliage cores & non-KPX color tinting:**
      - Ground every prop structurally and physically: attach hanging garlands/lights to real beams or ceilings, align roof trusses flush to pitched rooflines instead of floating triangles, keep crate stacks physically balanced, verify prop bottom Z matches exact floor Z, keep flagpole mounts from poking through thin walls while showing exposed pole out front, and audit bridge/arch intersections so stray corner stubs don't sprout.
      - Respect wall composition & sign clearances: center posters cleanly inside open wall bays, never let structural bars cut through signs or banners, and make hero focal toppers visibly lit with a motivated `lightflare`.
      - Never put solid decorative lights or trims on stairs/floors where players have to jump over them, and keep hanging lights cleanly above **jump-arc headroom (`>= 120u+`)** over platforms/walkways with consistent heights across a room; keep narrow passages open (or center small cover cleanly so both sides flow), proactively wrap wall pilasters, support beams, wall frames, and paintings with corner-bounded `PLAYERCLIP | MONSTERCLIP` ramps (plus `>= 60°` top bevels on thin frames), use **low tapered glide skirts** (`Z=0..22–24u` vertical -> `>= 60°` bevel below prop top) on climbable crates/pallets so strafing players slide past corners without blocking jumping onto them, extend lower stair steps slightly for snag-free side entry, and replace unexplained floating tactical cover walls with believable objects of realistic height.
      - For alpha foliage landmarks (such as dense trees or hedges), layer double-density `SURF_ALPHA` leaves around a slightly recessed solid core; if you add an invisible `SURF_NODRAW` bullet-blocker cone around the foliage so players can't take cheap blind shots through leaves, place that invisible blocker inside a separate **`func_wall`** (`SOLID_BSP`, `_shadow "-1"`) rather than `worldspawn` so `qbsp` doesn't CSG-strip the visible core or ornaments enclosed inside it.
      - When stock textures lack a specific hue, tint a neutral stock brush in a `func_group` using `ericw-tools` `_minlight` + `_minlight_color` so **both KPX and stock/non-KPX clients** see the right color without custom textures.
    - **First-person eye-level QA, zero-warning startup, MP version bumps & FastDL parity:** Programmatic checks alone miss visual absurdity — always inspect **eye-level first-person captures/demo frames** across every room, stairwell, prefab cluster, vista, and Pawn-O-Matic view alongside a clean startup console log (`0` `ai_combat_spot in solid`, `0` unnamed friendlies, `0` `Com_sprintf` overflows, `0` `$0` cashbags, verified hostile AI aggro) plus a `32×32×72` hull walkthrough (and `.nav` reachability check for SP/goons) before final release. When deploying an updated multiplayer map that players have already downloaded, always bump the version suffix (`_b2`, `_v2`) so existing clients never hit BSP mismatch errors (`had an old ver`), and verify every custom texture/sound/thumbnail exists in BOTH `main/` and the active mod gamedir plus HTTP FastDL.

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

- **Structural vs Detail Discipline:** Keep only the outer hull walls, major room dividers, and large vis-blocking geometry structural (`worldspawn`). Convert pillars, trims, pipes, crates, cylinders, staircases, railings, and angled brushwork to `CONTENTS_DETAIL` (`0x8000000`) or `func_detail*` (~80–90%+ detail) so `vis` finishes in seconds instead of hours and does not leave Hall-of-Mirrors (`HOM`) cracks.
- **Axial & Angled Corner `HINT` Brushes (`SURF_HINT` `0x100` + `SURF_SKIP` `0x200`):** Segment rooms and outdoor wings with `hint` planes (`skip` on the other 5 brush faces) — including **angled corner `HINT` walls** across L-bends, alley mouths, and doorway sightlines so the engine does not render the hidden wing around a corner until the player actually steps far enough to see into it. Remember `qbsp` also auto-splits the world on every `1024`-unit boundary (`-maxnodesize`).
- **TrenchBroom Portal Inspection:** After `qbsp`, load `<map>.prt` in TrenchBroom (`File -> Load Portal File`) to inspect where massive rooms aren't being broken into leaf portals.
- **In-Game Renderer Console Checks:**
  - `gl_showtris 1` — visualize exactly which triangles the engine is still drawing behind walls! On stock OpenGL (`gl_ext_multitexture 1`), run `gl_ext_multitexture 0` then `vid_restart` first so wireframe overlays render cleanly.
  - `gl_lockpvs 1` — freeze the PVS from your current leaf and walk around to verify which portals are culled or leaking visibility.
  - `gl_clear 1` — clear the framebuffer to bright solid color each frame so any HOM / sky gap flashes noticeably.
  - `gl_fog 0` — disable fog temporarily (works in SP / `deathmatch 0`).
  - `sky <name>` — hot-swap skybox sets live in `main/env/`.
