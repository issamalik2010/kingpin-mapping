# Kingpin Level Production Pipeline

A four-stage workflow for designing, blocking out, detailing, and verifying Kingpin: Life of Crime levels so mood, real-world plausibility, layout flow, and gameplay mechanics are locked down **before** investing time in heavy brushwork, prefabs, scripts, or final light bakes.

## When to Use This Workflow

- **Use all four stages** for any brand-new map, major overhaul, or multi-zone singleplayer/multiplayer level.
- **Skip earlier stages** only for narrow bugfixes, entity-only tuning (`bsputil`), or faithful ports where layout and art direction are already fixed.
- **Interactive vs. autonomous runs:**
  - *Interactive sessions:* Pause and present deliverables to the user at **Review Gate 1** (after Stage 2) and **Review Gate 2** (after Stage 3) so course corrections happen while changes are cheap.
  - *Hands-off / `/goal` runs:* Still execute all four stages in strict order — never jump straight to fine detailing — and perform a rigorous self-critique against the concept renders and checklists at both gates before advancing.

---

## Stage 1 — Research & Reference Grounding

Ground the level in real-world references and media before designing a single room, so every area looks purposeful, lived-in, and structurally plausible rather than like generic video-game boxes.

1. **Gather real-world and media reference material:**
   - Look up real photographs, aerial/street imagery (e.g., Google Earth / Maps), architectural references, films/shows set in the same world, and documentary or walkthrough videos covering the real environment.
   - Examples by theme:
     - *Grimy inner-city alleys / industrial slums:* Historic high-crime urban corridors, brick tenements, alleys, dockyards, and rust-belt industrial streets (e.g., Baltimore, Detroit, San Francisco alleys, older port warehouses).
     - *Industrial facilities / ships / transit:* Real steel mills, substations, ship decks, rail yards, boiler rooms, and harbor piers — study how cranes, tracks, catwalks, drains, vents, and safety rails actually work.
     - *Speculative or natural settings:* Real engineering/interior footage plus iconic genre films for sci-fi spaces; real caving/spelunking footage and cavern tours for underground spaces.
2. **Extract functional & visual takeaways:**
   - Identify what props, utilities, signage, wear patterns, and architectural silhouettes genuinely belong in each zone.
   - Establish each area's **origin story and plausibility**: who built it, how people arrive and move through it, where roads/rails/pipes lead (including blocked L-bends or fog-shrouded continuations), and why any hazard or traversal obstacle exists.
3. **Cross-check against Kingpin's asset palette:**
   - Audit stock textures (`kp_assets.py`), retail SP/MP maps ([kingpin-stock-catalog.md](kingpin-stock-catalog.md)), and the offline prefab catalog ([prefab_catalog.csv](prefab_catalog.csv)) — plus any planned custom assets — so Stage 2 concepts align with materials and lighting Kingpin's renderer can genuinely achieve.

**Stage 1 Output:** A concise **Research Brief** summarizing visual references, architectural motifs, realistic props/utilities, world-continuation logic, and the target Kingpin sky/fog/texture palette.

---

## Stage 2 — Concept Art & 2D Blueprint (`Review Gate 1`)

Establish an explicit, shared visual and spatial target before building brushwork.

1. **Render hero concept art:**
   - Use high-quality image generation (`image-generator` / Nano Banana or equivalent) informed directly by Stage 1 research to produce **3–5 specific eye-level concept renders** covering the level's signature areas.
   - Be highly specific: match Kingpin's low-lit noir / steampunk / ghettopunk atmosphere, exact lighting temperatures, shadow depth, fog density, silhouette framing, and prop density so each render works later as a **direct side-by-side comparison target**.
   - Iterate until the renders genuinely capture the vibe you and the user want.
2. **Draft a 2D Top-Down Layout & Progression Blueprint (with a clear color/symbol legend):**
   - Always include an explicit visual legend defining every marker, path line, opening type (windows, swinging doors, rolling shutters, ladders), NPC patrol loop, and camera POV so the diagram reads effortlessly at a glance.
   - Map out zones, vertical tiers, interconnected loops (2–3 routes, zero unintentional dead ends), sightlines, landmark payoffs ("if a player can see it, they should be able to go there"), and spawn/hub flow.
   - For singleplayer, chart encounter pockets (with realistic `ty*`-style breathing room), friendly hub/bar zones (keeping breakables clear of non-hostile NPCs), and **varied progression mechanics** (quest/trade items, valves/cranks/drawbridges, draining hazards, explosive breaches, moving vehicles/machinery — using simple key-and-door sparingly).
   - For multiplayer/Bagman, chart spawn safety, safebag LOS breaks, cashdrop signposting, and item separation.
3. **Cross-view consistency audit (treat all renders + floorplans as ONE real 3D building):**
   - **Exterior-to-interior continuity:** Verify every window view, waterfront, street, or adjacent building visible in interior concept renders matches the exterior concept renders and 2D site plan (e.g., if interior windows show water along two sides, the exterior street view must visibly open onto that same shoreline rather than blocking it with extra buildings).
   - **Concept-to-floorplan geometry parity:** Trace every hero concept render's actual camera POV and sightline onto the 2D blueprint so signature shapes (angled/chamfered rooms, wrapping catwalk bridges, hoist wells, flanking windows) are faithfully accounted for in the plan with zero missing links or accidental dead stubs.
   - **Multi-floor vertical alignment:** Verify that exterior windows and doors share one consistent load-bearing bay grid across floors (lining up horizontally when viewed from outside), interior partitions land cleanly on solid piers between bays, and stairs (including switchback/dog-leg cutouts and top/bottom landings), ladders, and shafts align 1:1 at identical XY coordinates across every floor layer.

> **Review Gate 1 (User Sign-off):** Present the Research Brief, Concept Renders, and 2D Blueprint to the user. Iterate on mood, architectural direction, and gameplay structure until approved before writing brushes.

---

## Stage 3 — Rough Execution / Textured Playable Blockout (`Review Gate 2`)

Build a fast-compiling, fully playable version of the level that validates scale, traversal, combat pacing, progression mechanics, and broad visual composition *before* heavy detailing.

1. **Block out sealed architecture with readable simple textures (prefer Blender + `MapModelTools v0.2.0`):**
   - **Prefer authoring natively in Blender (`3.6`–`4.3+`) using `MapModelTools v0.2.0` by default unless TrenchBroom or another editor is specifically requested** (`MapModelTools` provides TrenchBroom-parity entity, `worldspawn`, `ericw-tools`, 32-flag face & UV inspectors, parent-child multi-brush entities, `CONVEX`/BSP decomposition, and direct Valve-220 `.map` export).
   - Build complete structural rooms, floors, stairs, doorways, roofs, and skybox shell using **simple, readable stock textures** (not blank gray — textures immediately communicate floor vs. wall vs. trim, doors, water, and room purpose).
   - Enforce structural hygiene from frame 1: zero hull leaks (`qbsp -leaktest`, keeping all non-brush logic entities inside sealed rooms), pure single liquid content flags per brush (never combine `SLIME | WATER`), total map bounding span `<= 4096` for vanilla `IBSP`, zero perimeter floor/wall gaps, **never overlap coplanar brushes**, align textures cleanly, and keep Kingpin clearances (`32×32×72` hull, `96–128u` corridors, `>= 104u` doors, `>= 64u` stair landings).
2. **Wire up core progression, entities & combat:**
   - Place essential weapons (inside breakable crates for SP), health, armor, cash (`"currentcash"` on corpses/stashes), and stacked auto-pickup starter gear.
   - Wire essential interactive geometry: hinged `func_door_rotating` doors vs. flush rolling shutters, progression switches/valves/explosives/trains/objectives, and companion `pawn_*` shop framing if applicable.
   - Place enemies with working aggro hooks (`ai_territory` / `ai_event_hostile` / triggers + `"localteam"`), looping `path_corner_cast` patrols for unanchored guards, and named friendly NPCs (`cast_group 1`).
3. **Establish base colors, atmosphere & rough lighting:**
   - Set `worldspawn` `sky`, native fog (`fogdensity`/`fogval`), `_dirt 1`, `_bouncestyled 0`, low-value directional sun (`_sunlight`), weak upper/lower dome fills (`_sunlight2`/`_sunlight3`), and broad zone light colors.
   - Compile fast (`vis -fast`, fast `light -addmin -emissivequality low`) so iteration takes seconds.
4. **Compare directly against Stage 2 concept art & lint:**
   - Run `check_kingpin_map.py check-map` and `check-bsp` (zero errors, zero SP AI/cashbag/title warnings).
   - Inspect eye-level views alongside the Stage 2 concept renders to verify that major room proportions, silhouettes, sightlines, and overall color/lighting mood match before adding detail.

> **Review Gate 2 (Playable Blockout Sign-off):** When delivering the Stage 3 playable BSP and eye-level concept comparisons to the user or playtester, **always explicitly state that this is the early simple blockout built before the detailed architectural and decoration pass**, and ask for sign-off on layout, scale, and flow before starting Stage 4 (for example: *"This is the early simple blockout to test layout, scale, and gameplay flow before I build out the full architectural detail and decorations—let me know if you're happy with how it plays and flows, and once you sign off I'll move on to the full detail pass."*). Nail down room proportions, clearances, enemy density, progression variety, and overall pacing right here before investing hours in fine detail.

---

## Stage 4 — Fine Execution, Optimization & Concept-Parity QA

Elevate the approved blockout to finished quality while preserving the exact look, feel, and readability established in Stages 2 and 3.

1. **Architectural & prop detailing:**
   - Add 3-tier wall depth (baseboards, pilasters, recessed panels, cornices), height-stepped floor transitions, **3D beveled coping trims (`3–4u` tall, parallel-grained)** wherever repeating floor/grate patterns would otherwise terminate mid-tile ("when in doubt, add trim"), and extra 3D brushwork wherever simple low-contrast textures aren't carrying visual detail.
   - Audit **coplanar UV alignment and 2D/3D texture rotations** across every surface: verify directional ramp/bridge treads point in the direction of travel, rotate striped trim `90°` on vertical jambs/mullions, align angled chevron cheeks to their bevel slope, match trims on canted pylons to the exact taper slope, wrap multi-segment cylindrical/organic brushwork (pipes, conduits, sculpted props) with continuous axial cylindrical UVs and cap pipe bends with solid elbows (`90°` or rounded/mitered) and mounting flanges, fit displays/console screens/glowing objective pads `1:1` inside recessed 3D bezel frames, pair warm accent lighting with floor guide strips at recessed stair portals, and fit framed glowing strips `1×`.
   - Build diagonal cables/wires and sloped stair handrails from **vertex-sheared 3D convex prisms** (never stepped boxes).
   - Stamp prefabs strictly after checking [prefab_catalog.csv](prefab_catalog.csv) (`kp_prefab.py inspect`) for exact local bounds, mount height, and facing; prefer stock placeable light models (`light_chandelier`, `light_sconce`, `light_pendant`, `light_deco_sconce`) over rough brushwork substitutes; apply `_phong 1` to curved props; ensure `func_rotating` spins only the rotor/blades; verify interior realism (boss desks facing doors, booths facing tables, glossy `SURF_WNDW66` bar trim, grounded taps/steam/water).
2. **Atmosphere, KPX materials, scripting & post-detail anti-snag optimization:**
   - Add decoupled fixture-mounted `lightflare`s, layered ambient soundscapes, interwoven cutscenes/scripts, and (optionally for KPX) validated OpenGL `+Y` world normal maps & `.tga.props` sidecars using `env = env/<sky>winrefl.tga`.
   - Add `HINT` + `SKIP` portal-splitting brushes for strong VIS performance, complete `.nav` routing for SP/hired goons, and perform a **full post-detail anti-snag & corridor-clearance re-audit**: verify smooth `PLAYERCLIP | MONSTERCLIP` ramps on the actual exposed faces of every newly added pilaster, jamb, or wall trim (strictly inside corners, honest visible boundaries — no unexplained clip walls on reachable areas!), project a **straight-out `32×32×72` doorway-exit sweep (`>= 128u`)** past every doorway into open rooms/yards, and verify that no added trim, column, or pilaster pinched a doorway, catwalk, or ramp exit.
3. **Final lighting bake, verification & concept-parity audit:**
   - Run full `vis` and `-extra4 -addmin` lighting (with `.wal` / `.wal_json` colored radiosity, running full independent compiles for any DM/Team variants whose brush-entity counts differ), plus `pics/<map>.pcx` and `txt/<map>.txt` release companions (explicitly packing `.tga.props` + `*_n.png` + `env/<sky>winrefl.tga` if used, excluding `.wal_json`, and splitting heavy reusable `1024×1024` skyboxes into a companion ZIP when sharing `< 10 MiB` playtests on Discord).
   - Run `check_kingpin_map.py` (zero errors/unexpected warnings), verify a **zero-warning startup console log**, run a compiled-BSP `32×32×72` hull sweep across ramps, jump pads, corridors, and pilaster walls, and test end-to-end playability (including hired-goon following in SP). Keep builds versioned as playtest betas (`b1`, `b2`, `b3`, …) and **never label a release "final"** until it has survived real playtesting.
   - **High-scrutiny Concept Parity Review & Cinematic Promo Screenshot Framing:** Compare finished eye-level shots directly side-by-side against every Stage 2 concept render, auditing silhouette fidelity, shadow contrast, color temperature, texture alignment and rotation, trim framing, prop grounding, and immersion before delivery. When capturing promotional or showcase screenshots (`kp_capture.py`, HUD/viewmodel/crosshair hidden via `scr_hud 0`, `cl_gun 0`, `crosshair 0`), avoid flat horizontal "building inspector" mugshots: compose **low-angle, gently upward-pitched hero diagonals** (`lookup_slight` / `lookup`) that layer foreground cover/props, mid-ground focal landmarks, framing arches/galleries, and overhead skybox/architecture in one frame, paired with a **sweeping high diagonal isometric overview** capturing the full arena silhouette together (resetting `centerview` before every shot so pitch never accumulates across a multi-shot batch).
