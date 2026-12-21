# Kingpin Stock Map Catalog, Xatrix Idioms & Prefab Library

Mined directly from all **52 stock Kingpin BSPs**, **125 stock `sound/world/*.wav` files**, and **292 SDK `SP_*` spawn functions** (`qfiles.h`, `g_spawn.c`, `G_MISC.C`, `G_FUNC.C`, `g_joe_misc.c`, `G_TARGET.C`, `g_trigger.c`).

---

## 1. Portable Valve-220 Prefab Library (`prefabs/` — 245 Modules Across 7 Categories)

All **245 prefabs** in [prefabs/](../prefabs/) use **100% verified stock Kingpin textures, sounds, and entities**, zero `_tb_*` metadata, and have been test-compiled cleanly to vanilla `IBSP v38` with `ericw-tools 2.0` (`qbsp -leaktest -q2bsp -noallowupgrade`, `vis -fast`, `light`) and photographed live in KPX. Includes both **verbatim Xatrix brushwork** mined directly from the 52 retail singleplayer/multiplayer maps (shelves, catwalks, arched trusses, fire escapes, neon billboards, elevators, cargo truck, rail boxcar, classic car, lamps, bar/office furniture) and **precision-crafted Kingpin building blocks**.

**How to browse & stamp prefabs:**
- **Browse / filter / search:**
  `python -B scripts/kp_prefab.py list [--category warehouse|industrial|urban|interiors|vehicles|lighting|gameplay] [--query <keyword>]`
- **Stamp with exact Valve-220 UV lock & rotation (accepts bare name or `category/name`):**
  `python -B scripts/kp_prefab.py stamp kp_wh_shelf_pv1 --into your_map.map --at 256 -128 0 --yaw 90 --suffix _2`
- **TrenchBroom:** Open any prefab `.map` in a second TrenchBroom window, `Ctrl+A` -> `Ctrl+C`, switch to your map, and `Ctrl+V`.
- **Multiple instances:** Pass `--suffix _2` on prefabs containing `target`/`targetname`/`team` (`kp_urb_double_door`, `kp_wh_rolling_shutter`, `kp_gp_two_stage_geyser`, `kp_gp_electric_fence`, `kp_gp_teleporter_pad`, `kp_ind_*_lift`).

### `warehouse/` — Warehouse (Shelves, Ceiling Roof Trusses, Portal Frames, Catwalks, Drum Racks & Cargo) (36)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `warehouse/kp_wh_acid_vat_pvb.map` | `256×256×96` | `19b / 0e` | **Yes** | Xatrix Blanco Chemical 16-Sided Acid Mixing Vat (pv_b) |
| `warehouse/kp_wh_barrel_cluster.map` | `128×96×112` | `18b / 0e` | **Yes** | Xatrix Multi-Tier Chemical Barrel Stack (pv_boss) |
| `warehouse/kp_wh_barrel_rack_4.map` | `128×48×96` | `4b / 0e` | **Yes** | Xatrix Stacked Metal Drum Rack (pv_b) |
| `warehouse/kp_wh_barrel_rack_long.map` | `64×180×96` | `7b / 0e` | **Yes** | Xatrix Long Multi-Barrel Warehouse Rack (pv_b) |
| `warehouse/kp_wh_bridge_truss_rc.map` | `256×16×128` | `6b / 0e` | **Yes** | Xatrix Riveted Steel Bridge/Roof Span Truss (rc2) |
| `warehouse/kp_wh_cardboard_stack.map` | `84×54×58` | `6b / 0e` | **Yes** | Stacked Warehouse Cardboard Boxes (DM Safe) |
| `warehouse/kp_wh_ceiling_coffer_steel3.map` | `144×144×64` | `16b / 0e` | **Yes** | Xatrix Coffered Industrial Warehouse Ceiling Skylight Bay (steel3) |
| `warehouse/kp_wh_corner_truss.map` | `244×336×292` | `25b / 0e` | **Yes** | Xatrix Yellow Staircase & Mezzanine Landing (pv_1) |
| `warehouse/kp_wh_crane_hook_ty3.map` | `36×41×214` | `14b / 0e` | **Yes** | Xatrix Trainyards Suspended Forged Crane Hook & Pulley Block (ty3) |
| `warehouse/kp_wh_crate_pallet.map` | `80×80×82` | `8b / 0e` | **Yes** | Wooden Cargo Pallet with Edge-Fitted Crates (DM Safe) |
| `warehouse/kp_wh_deco_beam_towers.map` | `40×192×40` | `3b / 0e` | **Yes** | Xatrix Art Deco Steel Roof Beam Span (team_towers) |
| `warehouse/kp_wh_flat_ceiling_girder.map` | `256×20×44` | `6b / 0e` | **Yes** | Open-Web Steel Warehouse Ceiling Support Girder (256x20x44, DM Safe) |
| `warehouse/kp_wh_gantry_crane_ty3.map` | `320×480×344` | `29b / 2e` | **Yes** | Xatrix Trainyards Overhead Container Gantry Crane & Grapple (ty3) |
| `warehouse/kp_wh_gantry_deck_pvh.map` | `384×246×268` | `25b / 0e` | **Yes** | Xatrix Elevated Grated Warehouse Mezzanine Deck (pv_h) |
| `warehouse/kp_wh_gantry_hoist.map` | `256×44×80` | `7b / 0e` | **Yes** | Overhead Industrial Gantry Crane & Chain Hoist (DM Safe) |
| `warehouse/kp_wh_open_stairs.map` | `128×64×160` | `30b / 0e` | **Yes** | Open-Riser Industrial Steel Staircase (128x64x128, DM Safe) |
| `warehouse/kp_wh_pipe_bundle_steel2.map` | `136×72×44` | `9b / 0e` | **Yes** | Xatrix Strapped Horizontal Steel Pipe Storage Stack (steel2) |
| `warehouse/kp_wh_pitched_roof_truss.map` | `325×20×104` | `11b / 0e` | **Yes** | Pitched Steel Warehouse Roof Support Truss (320x16x80, DM Safe) |
| `warehouse/kp_wh_platform_lift_pvb.map` | `140×130×51` | `17b / 1e` | **Yes** | Xatrix Open-Top Industrial Cargo Platform Lift (pv_b) |
| `warehouse/kp_wh_rolling_shutter.map` | `128×24×136` | `6b / 3e` | **Yes** | Industrial Rolling Steel Shutter Door + Dual Buttons (DM Safe) |
| `warehouse/kp_wh_roof_truss_bay.map` | `212×244×148` | `23b / 0e` | **Yes** | Xatrix Stepped Industrial Ceiling Truss Frame (pv_1) |
| `warehouse/kp_wh_roof_truss_long.map` | `352×14×152` | `21b / 0e` | **Yes** | Xatrix Long Industrial Catwalk Railing & Ladder (pv_b) |
| `warehouse/kp_wh_roof_truss_mid.map` | `14×192×144` | `20b / 0e` | **Yes** | Xatrix Mid-Span Catwalk Railing & Ladder (pv_b) |
| `warehouse/kp_wh_shelf_barrels.map` | `44×116×160` | `15b / 0e` | **Yes** | Xatrix Barrel-Stocked Warehouse Rack (pv_boss) |
| `warehouse/kp_wh_shelf_double.map` | `252×36×144` | `25b / 0e` | **Yes** | Xatrix Double-Bay Warehouse Shelving Rack (pv_b) |
| `warehouse/kp_wh_shelf_pv1.map` | `132×36×128` | `25b / 0e` | **Yes** | Xatrix Poisonville 4-Tier Warehouse Shelf (pv_1) |
| `warehouse/kp_wh_shelf_pvh.map` | `40×124×160` | `22b / 0e` | **Yes** | Xatrix Loaded Poisonville Storage Shelf (pv_h) |
| `warehouse/kp_wh_shelf_steel.map` | `40×120×112` | `24b / 0e` | **Yes** | Xatrix Steeltown Industrial Shelf Rack (steel2) |
| `warehouse/kp_wh_shelf_ty2.map` | `40×124×160` | `15b / 0e` | **Yes** | Xatrix Trainyards Tall Warehouse Shelf (ty2) |
| `warehouse/kp_wh_shipping_container.map` | `256×116×112` | `8b / 0e` | **Yes** | Walk-In Corrugated Steel Shipping Container (DM Safe) |
| `warehouse/kp_wh_steel_arch_lamp_sr1.map` | `192×36×192` | `11b / 0e` | **Yes** | Xatrix Steel Warehouse Rib Arch w/ Hanging Lamp (sr1) |
| `warehouse/kp_wh_steel_arch_sr4.map` | `68×228×240` | `10b / 0e` | **Yes** | Xatrix Massive Skid Row Warehouse Steel Arch (sr4) |
| `warehouse/kp_wh_steel_portal_frame.map` | `328×28×192` | `8b / 0e` | **Yes** | Heavy Steel Warehouse Column & Roof Portal Frame (320x20x192, DM Safe) |
| `warehouse/kp_wh_timber_truss_sy1.map` | `378×16×160` | `8b / 0e` | **Yes** | Xatrix Shipyard Pitched Timber Warehouse Roof Truss (sy1) |
| `warehouse/kp_wh_tower_truss_sr4.map` | `68×228×364` | `16b / 0e` | **Yes** | Xatrix Tall Braced Industrial Steel Tower Truss (sr4) |
| `warehouse/kp_wh_wood_barrels_syh.map` | `64×64×96` | `12b / 0e` | **Yes** | Xatrix Shipyard Stacked Wooden Stave Cargo Barrels (sy_h) |

### `industrial/` — Industrial (Tanks, Silo, Working Elevators, Exhaust Fan, Workbenches, Pipes & Utilities) (39)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `industrial/kp_ind_ac_unit_sr3.map` | `36×70×64` | `3b / 0e` | **Yes** | Xatrix Rooftop/Wall Air Conditioner Box (sr3) |
| `industrial/kp_ind_blast_furnace_steel2.map` | `256×256×224` | `16b / 0e` | **Yes** | Xatrix Steeltown Riveted Iron Blast Furnace & Firebox Grate (steel2) |
| `industrial/kp_ind_boiler_unit.map` | `62×56×148` | `7b / 1e` | **Yes** | Vertical Riveted Factory Boiler + Exhaust Flue (DM Safe) |
| `industrial/kp_ind_breaker_switch_sr4.map` | `8×16×24` | `10b / 2e` | **Yes** | Xatrix Working Wall Electrical Breaker Throw-Switch (sr4) |
| `industrial/kp_ind_bulkhead_door_sy1.map` | `26×76×128` | `17b / 1e` | **Yes** | Xatrix Cargo Ship Working Watertight Bulkhead Door & Frame (sy1) |
| `industrial/kp_ind_car_lift_sr4.map` | `224×128×136` | `6b / 0e` | **Yes** | Xatrix Garage Hydraulic Two-Rail Car Lift (sr4) |
| `industrial/kp_ind_catwalk_ladder.map` | `128×76×164` | `27b / 0e` | **Yes** | Modular Industrial Catwalk + Grate + Climbable Ladder (DM Safe) |
| `industrial/kp_ind_compressor_teampv.map` | `272×192×200` | `24b / 0e` | **Yes** | Xatrix Twin-Fin Industrial Air Compressor / Diesel Generator (team_pv) |
| `industrial/kp_ind_control_console.map` | `8×60×40` | `4b / 0e` | **Yes** | Xatrix Wall Machinery Gauge & Breaker Console (pv_b) |
| `industrial/kp_ind_conveyor_belt.map` | `192×48×36` | `7b / 2e` | **Yes** | Working Industrial Roller Conveyor Belt (DM Safe) |
| `industrial/kp_ind_deck_hatch_sy2.map` | `128×123×16` | `14b / 1e` | **Yes** | Xatrix Cargo Ship Working Hinged Steel Deck Hatch (sy2) |
| `industrial/kp_ind_exhaust_fan.map` | `192×192×18` | `5b / 1e` | **Yes** | Xatrix 192u Spinning Subway/Warehouse Exhaust Fan (rc1) |
| `industrial/kp_ind_freight_lift.map` | `136×124×134` | `40b / 1e` | **Yes** | Xatrix 40-Brush Industrial Freight Elevator Cab (pv_1) |
| `industrial/kp_ind_fuse_box.map` | `32×10×136` | `4b / 0e` | **Yes** | Wall Electrical Breaker / Fuse Box + Steel Conduit (DM Safe) |
| `industrial/kp_ind_grate_tower.map` | `208×224×256` | `33b / 0e` | **Yes** | Xatrix Steeltown Angled Hoist Boom & Grate Landing (steel2) |
| `industrial/kp_ind_low_bench.map` | `92×44×22` | `8b / 0e` | **Yes** | Xatrix Low Wooden Factory Bench / Skid (steel1) |
| `industrial/kp_ind_luxury_lift.map` | `144×144×176` | `27b / 1e` | **Yes** | Xatrix Crystal Palace Marble/Wood Elevator Cab (rcboss1) |
| `industrial/kp_ind_molten_crucible_steel3.map` | `272×124×288` | `32b / 0e` | **Yes** | Xatrix Suspended Molten-Steel Foundry Crucible & Hoist Yoke (steel3) |
| `industrial/kp_ind_molten_vat_steel1.map` | `256×256×240` | `26b / 0e` | **Yes** | Xatrix 12-Sided Riveted Iron Molten-Steel Smelter Vat (steel1) |
| `industrial/kp_ind_pipe_elbow.map` | `111×28×111` | `7b / 0e` | **Yes** | Flanged Octagonal Industrial Pipe 90-Degree Elbow (DM Safe) |
| `industrial/kp_ind_pipe_manifold.map` | `128×12×48` | `5b / 0e` | **Yes** | Triple Color-Coded Wall Steam/Chemical Pipe Run (DM Safe) |
| `industrial/kp_ind_rail_trolley_steel3.map` | `128×152×48` | `23b / 0e` | **Yes** | Xatrix Foundry Rail-Mounted Steel Flatbed Trolley Cart (steel3) |
| `industrial/kp_ind_recessed_drain.map` | `132×40×16` | `23b / 0e` | **Yes** | Recessed Storm Drain Channel + 3D Steel Cross-Bars (DM Safe) |
| `industrial/kp_ind_rooftop_duct.map` | `108×64×54` | `4b / 1e` | **Yes** | Rooftop Sheet-Metal HVAC Exhaust Hood & Duct (DM Safe) |
| `industrial/kp_ind_sewer_gate.map` | `2×64×72` | `8b / 0e` | **Yes** | Xatrix Iron-Bar Sewer Culvert Gate (sewer) |
| `industrial/kp_ind_ship_gangplank_sy1.map` | `136×376×172` | `26b / 1e` | **Yes** | Xatrix Shipyard Grated Ship Boarding Gangplank & Landing (sy1) |
| `industrial/kp_ind_spigot_tank_sr2.map` | `32×92×34` | `9b / 0e` | **Yes** | Xatrix 16-Sided Horizontal Steel Spigot Tank (sr2) |
| `industrial/kp_ind_station_lift.map` | `128×192×136` | `16b / 1e` | **Yes** | Xatrix Radio City Station Elevator Cab (rc4) |
| `industrial/kp_ind_steam_valve_teampv.map` | `56×42×73` | `17b / 0e` | **Yes** | Xatrix 3D Steam Pipe Manifold & Red Handwheel Valve (team_pv) |
| `industrial/kp_ind_switch_levers_ty4.map` | `152×32×32` | `25b / 3e` | **Yes** | Xatrix Trainyards Working 3-Lever Switch-Tower Control Console (ty4) |
| `industrial/kp_ind_tank_horiz.map` | `160×96×108` | `5b / 0e` | **Yes** | Xatrix Horizontal Cylindrical Fuel Tank on Cradles (steel1) |
| `industrial/kp_ind_tank_silo.map` | `256×256×232` | `1b / 0e` | **Yes** | Xatrix 18-Sided Giant Vertical Industrial Silo (ty2) |
| `industrial/kp_ind_transformer_steel2.map` | `152×472×112` | `33b / 0e` | **Yes** | Xatrix Steeltown High-Voltage Electrical Transformer Bank (steel2) |
| `industrial/kp_ind_turbine_gen_pvb.map` | `320×144×272` | `23b / 1e` | **Yes** | Xatrix Working Spinning Industrial Turbine Generator (pv_b) |
| `industrial/kp_ind_valve_wheel_ty1.map` | `32×20×32` | `14b / 1e` | **Yes** | Xatrix Trainyards Working Rotating Pipeline Valve Handwheel (ty1) |
| `industrial/kp_ind_wall_ladder_kpdm3.map` | `8×36×175` | `12b / 0e` | **Yes** | Xatrix Climbable Wall-Mounted Steel Rung Ladder (kpdm3) |
| `industrial/kp_ind_water_tower_rc3.map` | `192×192×384` | `5b / 0e` | **Yes** | Xatrix Radio City 18-Sided Elevated Rooftop Water Tower (rc3) |
| `industrial/kp_ind_workbench_steel.map` | `60×124×38` | `8b / 0e` | **Yes** | Xatrix Steeltown Sheet-Metal Work Table (steel2) |
| `industrial/kp_ind_workbench_wood.map` | `124×60×38` | `8b / 0e` | **Yes** | Xatrix Heavy Wooden Factory Workbench (steel1) |

### `urban/` — Urban (Fire Escapes, Rooftop Neon Billboards, Doors, Windows, Fences & Street Furniture) (59)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `urban/kp_urb_barbed_fence.map` | `128×13×156` | `7b / 0e` | **Yes** | Chain-Link Security Fence + Angled Barbed-Wire Top (DM Safe) |
| `urban/kp_urb_barred_door_pvb.map` | `16×70×112` | `14b / 1e` | **Yes** | Xatrix Working Heavy Iron-Barred Security Door (pv_b) |
| `urban/kp_urb_billboard_china.map` | `74×252×188` | `4b / 0e` | **Yes** | Xatrix Rooftop Steel Truss Chinatown Billboard (rc4) |
| `urban/kp_urb_billboard_dragon.map` | `73×248×256` | `6b / 0e` | **Yes** | Xatrix Rooftop Steel Truss Dragon Billboard (rc4) |
| `urban/kp_urb_brick_archway.map` | `168×40×148` | `8b / 0e` | **Yes** | Chamfered Brick Urban Alley Archway (DM Safe) |
| `urban/kp_urb_bus_stop_rc4.map` | `96×16×111` | `3b / 0e` | **Yes** | Xatrix Radio City Street Bus Stop Sign Post (rc4) |
| `urban/kp_urb_callbox_panel.map` | `88×4×72` | `6b / 0e` | **Yes** | Xatrix Recessed Steel Wall Callbox / Intercom (bar_rc) |
| `urban/kp_urb_callbox_sr1.map` | `9×40×43` | `16b / 1e` | **Yes** | Xatrix Working Street Intercom Callbox w/ Conduit (sr1) |
| `urban/kp_urb_chain_gate_ty2.map` | `139×16×112` | `20b / 2e` | **Yes** | Xatrix Trainyards Working Double Chain-Link Yard Gate (ty2) |
| `urban/kp_urb_chinatown_lanterns.map` | `50×50×192` | `3b / 0e` | **Yes** | Xatrix Chinatown 3-Tier Angled Hanging Neon Lanterns (rc4) |
| `urban/kp_urb_crossing_gate_ty2.map` | `308×16×144` | `14b / 1e` | **Yes** | Xatrix Trainyards Working Railroad Crossing Gate & Signal (ty2) |
| `urban/kp_urb_danger_fence_pv1.map` | `384×16×160` | `15b / 0e` | **Yes** | Xatrix 3-Bay Barbed-Wire Security Fence + Danger Sign (pv_1) |
| `urban/kp_urb_deco_arch_kpdm5.map` | `256×48×240` | `22b / 0e` | **Yes** | Xatrix Crystal Palace 22-Brush Stepped Art Deco Archway (kpdm5) |
| `urban/kp_urb_double_door.map` | `144×16×120` | `8b / 3e` | **Yes** | Paired Swinging Double Doors + VIS Areaportal (DM Safe) |
| `urban/kp_urb_dumpster_crates.map` | `218×64×112` | `9b / 0e` | **Yes** | Urban Alley Dumpster & Edge-Fitted Crate Stack (DM Safe) |
| `urban/kp_urb_dumpster_rc4.map` | `128×64×130` | `7b / 0e` | **Yes** | Xatrix Radio City Hollow Open-Lid Alley Dumpster (rc4) |
| `urban/kp_urb_dumpster_sr1.map` | `64×128×130` | `7b / 0e` | **Yes** | Xatrix Skid Row Hollow Open-Lid Alley Dumpster (sr1) |
| `urban/kp_urb_dumpster_tall.map` | `64×128×130` | `7b / 0e` | **Yes** | Xatrix Radio City Stacked Wood Crate Pile (rc4) |
| `urban/kp_urb_fire_escape_1.map` | `224×104×164` | `14b / 0e` | **Yes** | Xatrix Radio City Exterior Steel Fire Escape (rc2) |
| `urban/kp_urb_fire_escape_2.map` | `104×224×276` | `14b / 0e` | **Yes** | Xatrix Two-Story Exterior Fire Escape & Stairs (rc2) |
| `urban/kp_urb_firehose_box_sy1.map` | `48×16×48` | `9b / 0e` | **Yes** | Xatrix Shipyard Wall-Mounted Fire-Hose Cabinet (sy1) |
| `urban/kp_urb_framed_window.map` | `144×16×144` | `9b / 0e` | **Yes** | Zero-Sliver Industrial Window Bay + 3D Steel Mullions (DM Safe) |
| `urban/kp_urb_helipad_rcboss2.map` | `575×512×40` | `8b / 0e` | **Yes** | Xatrix Crystal Palace Rooftop (H) Helipad & Beacons (rcboss2) |
| `urban/kp_urb_iron_cell_bars.map` | `128×8×112` | `5b / 0e` | **Yes** | Iron Security / Jail Cell Bar Wall (DM Safe) |
| `urban/kp_urb_jersey_barrier.map` | `96×24×36` | `4b / 0e` | **Yes** | Concrete Street Jersey Barrier (DM Crouch Cover, DM Safe) |
| `urban/kp_urb_kiosk_booth.map` | `96×96×104` | `12b / 1e` | **Yes** | Station Ticket / Security Guard Booth Kiosk (80x80x104, DM Safe) |
| `urban/kp_urb_lattice_tower_ty2.map` | `256×94×320` | `8b / 0e` | **Yes** | Xatrix Trainyards Steel Lattice Gantry Pier & Floodlight (ty2) |
| `urban/kp_urb_lighthouse_syh.map` | `260×260×600` | `13b / 0e` | **Yes** | Xatrix Shipyard Octagonal Harbor Lighthouse Tower (sy_h) |
| `urban/kp_urb_loading_dock.map` | `160×101×44` | `6b / 0e` | **Yes** | Concrete Truck Loading Dock Bay + Bumpers & Bollards (DM Safe) |
| `urban/kp_urb_neon_blade_rc3.map` | `2×64×88` | `4b / 0e` | **Yes** | Xatrix Radio City Animated Hanging Neon Blade Sign (rc3) |
| `urban/kp_urb_neon_jax_sr2.map` | `44×45×192` | `4b / 0e` | **Yes** | Xatrix Vertical Corner Neon JAX Bar & Martini Sign (sr2) |
| `urban/kp_urb_neon_marquee_rc3.map` | `258×258×252` | `20b / 2e` | **Yes** | Xatrix Radio City Circular Neon Marquee & Spinning Crown (rc3) |
| `urban/kp_urb_newsstand_rc3.map` | `24×192×128` | `18b / 0e` | **Yes** | Xatrix Radio City Street Wooden Newsstand & Magazine Rack (rc3) |
| `urban/kp_urb_park_bench.map` | `80×24×36` | `8b / 0e` | **Yes** | Slatted Wooden Street / Subway Bench (DM Safe) |
| `urban/kp_urb_pawn_sign.map` | `104×8×56` | `3b / 1e` | **Yes** | Illuminated Hanging Pawn-O-Matic Blade Sign (DM Safe) |
| `urban/kp_urb_phone_booth_rc4.map` | `64×64×84` | `11b / 0e` | **Yes** | Xatrix Radio City Payphone Canopy Kiosk (rc4) |
| `urban/kp_urb_plank_fence_sr1.map` | `384×12×128` | `18b / 0e` | **Yes** | Xatrix Skid Row Patchwork Wooden Alley Plank Fence (sr1) |
| `urban/kp_urb_radio_tower_rc3.map` | `64×64×192` | `9b / 0e` | **Yes** | Xatrix Radio City Rooftop Steel Radio Mast & Beacon (rc3) |
| `urban/kp_urb_railroad_track.map` | `256×112×12` | `13b / 0e` | **Yes** | Modular Trainyard Railroad Track Section (256u, DM Safe) |
| `urban/kp_urb_rc_column_frame.map` | `160×188×164` | `12b / 0e` | **Yes** | Xatrix Radio City Exterior Steel Staircase (rc4) |
| `urban/kp_urb_rotating_sign.map` | `16×64×64` | `2b / 1e` | **Yes** | Xatrix Spinning Rooftop Street Sign (rc4) |
| `urban/kp_urb_sawhorse_rc4.map` | `28×80×40` | `7b / 0e` | **Yes** | Xatrix Radio City Steel Street Barricade Sawhorse (rc4) |
| `urban/kp_urb_shack_sr1_leanto.map` | `162×70×106` | `12b / 0e` | **Yes** | Xatrix Skid Row Corrugated-Tin & Scrap-Wood Bum Shack (sr1) |
| `urban/kp_urb_shack_sr1_tall.map` | `136×176×136` | `10b / 0e` | **Yes** | Xatrix Skid Row Tall Corrugated-Metal Bum Shelter (sr1) |
| `urban/kp_urb_shack_sr2_gabled.map` | `208×208×197` | `12b / 0e` | **Yes** | Xatrix Walk-In Gabled Corrugated Metal Shed (sr2) |
| `urban/kp_urb_sign_blanco_teampv.map` | `256×44×144` | `3b / 0e` | **Yes** | Xatrix Illuminated Blanco Chemical Signboard + Dual Floodlights (team_pv) |
| `urban/kp_urb_sign_moker_steel1.map` | `256×16×128` | `4b / 0e` | **Yes** | Xatrix Steeltown Moker Shipping 256u Signboard (steel1) |
| `urban/kp_urb_sign_redlion_sr2.map` | `256×12×128` | `4b / 0e` | **Yes** | Xatrix Illuminated Red Lion Ammunition Signboard (sr2) |
| `urban/kp_urb_sign_swank_pvh.map` | `40×8×140` | `5b / 0e` | **Yes** | Xatrix Club Swank Vertical Neon Blade Sign & Brackets (pv_h) |
| `urban/kp_urb_skylight_kpdm3.map` | `128×132×96` | `48b / 1e` | **Yes** | Xatrix Pitched Broken-Glass Rooftop Skylight Bay (kpdm3) |
| `urban/kp_urb_skylight_roof.map` | `144×144×14` | `9b / 1e` | **Yes** | Framed Warehouse Roof Skylight (Exact 4x2 pv_g8 Panes, DM Safe) |
| `urban/kp_urb_sliding_gate_dm2.map` | `104×16×192` | `22b / 1e` | **Yes** | Xatrix Working Vertical-Sliding Chain-Link Portcullis Gate & Frame (kpdm2) |
| `urban/kp_urb_speakeasy_door_rc4.map` | `16×70×112` | `9b / 1e` | **Yes** | Xatrix Radio City Speakeasy Barred-Peephole Swinging Door (rc4) |
| `urban/kp_urb_steel_ladder_rival.map` | `42×5×220` | `9b / 0e` | **Yes** | Xatrix Climbable 220u Wall-Mounted Steel Rung Ladder (team_rival) |
| `urban/kp_urb_storefront_awning.map` | `128×48×30` | `4b / 0e` | **Yes** | Sloped Metal Storefront Awning & Tie-Rods (DM Safe) |
| `urban/kp_urb_tire_stack.map` | `64×32×32` | `16b / 0e` | **Yes** | Xatrix Stacked Alley Rubber Tires (sr4) |
| `urban/kp_urb_tram_doors_rc4.map` | `68×4×132` | `18b / 2e` | **Yes** | Xatrix Radio City Sliding Barred Steel Tram Station Doors (rc4) |
| `urban/kp_urb_utility_pole.map` | `96×16×256` | `7b / 0e` | **Yes** | Wooden Urban Utility Pole + Twin Crossarms (DM Safe) |
| `urban/kp_urb_window_bars_dm1.map` | `16×128×40` | `3b / 0e` | **Yes** | Xatrix Barred Alley Basement Window (kpdm1) |

### `interiors/` — Interiors (Noir Bar, Liquor Shelf, Pinball, Pool Table, Offices, Pawn Cage & Art Deco) (65)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `interiors/kp_int_armchair_sr2.map` | `60×60×48` | `15b / 0e` | **Yes** | Xatrix Skid Row Upholstered Living-Room Armchair (sr2) |
| `interiors/kp_int_artdeco_column.map` | `44×44×192` | `5b / 0e` | **Yes** | Art Deco Marble & Brass Lobby Column (DM Safe) |
| `interiors/kp_int_bar_back_shelf.map` | `100×26×98` | `8b / 0e` | **Yes** | Nautical Wood Back-Bar Cabinet & Mirror Frame (96x24x96, DM Safe) |
| `interiors/kp_int_bar_cooler_wide.map` | `72×28×38` | `8b / 1e` | **Yes** | Wide Stainless Under-Counter Bar Beer Cooler (72x28x38, DM Safe) |
| `interiors/kp_int_bar_corner_seat.map` | `50×49×52` | `10b / 0e` | **Yes** | Xatrix Wooden Bar Corner Booth Seat (bar_sy) |
| `interiors/kp_int_bar_counter.map` | `168×100×44` | `5b / 0e` | **Yes** | L-Shaped Noir Bar Counter with Footrail (DM Safe) |
| `interiors/kp_int_bar_fridge_tall.map` | `40×32×84` | `8b / 2e` | **Yes** | Tall Glass-Front Club Beverage Fridge (40x32x84, DM Safe) |
| `interiors/kp_int_bar_sign_frame.map` | `66×5×64` | `3b / 0e` | **Yes** | Xatrix Backlit Bar Wall Sign Frame (bar_rc) |
| `interiors/kp_int_bar_stool.map` | `18×18×33` | `4b / 0e` | **Yes** | Cushioned Noir Barstool with Chrome Footring (DM Safe) |
| `interiors/kp_int_barrel_bar_barpv.map` | `140×256×59` | `24b / 1e` | **Yes** | Xatrix Club Swank Barrel Dive-Bar Counter & 3-Tap Beer Dispenser (bar_pv) |
| `interiors/kp_int_beer_tap_barst.map` | `51×16×32` | `12b / 4e` | **Yes** | Xatrix Boiler Room 3-Tap Chrome Draft Beer Tower (bar_st) |
| `interiors/kp_int_beer_taps_bar_sr.map` | `51×16×32` | `12b / 4e` | **Yes** | Xatrix Triple Draft Beer Tap Tower & Drip Tray (bar_sr) |
| `interiors/kp_int_blueprint_table_syh.map` | `128×128×33` | `28b / 0e` | **Yes** | Xatrix Shipyard Blueprint Drafting Table & Twin Stools (sy_h) |
| `interiors/kp_int_bookshelf_art.map` | `6×128×64` | `5b / 0e` | **Yes** | Xatrix Framed Office Bookshelf & Painting (kpcut1) |
| `interiors/kp_int_bookshelf_pv1.map` | `100×40×126` | `12b / 0e` | **Yes** | Xatrix Loaded 4-Tier Wooden Office Bookshelf (pv_1) |
| `interiors/kp_int_booth_bar_rc.map` | `177×96×48` | `38b / 0e` | **Yes** | Xatrix Club Typhoon Curved Upholstered Lounge Booth (bar_rc) |
| `interiors/kp_int_boss_desk_kpcut4.map` | `104×128×56` | `14b / 0e` | **Yes** | Xatrix Cutscene Boss Executive Desk & Swivel Chair (kpcut4) |
| `interiors/kp_int_ceiling_fan.map` | `128×128×28` | `8b / 1e` | **Yes** | Spinning Bar / Warehouse Ceiling Fan (DM Safe) |
| `interiors/kp_int_cinder_shelf_sr2.map` | `78×19×36` | `26b / 0e` | **Yes** | Xatrix Skid Row Cinderblock & Plank Apartment Shelf (sr2) |
| `interiors/kp_int_club_table.map` | `48×48×34` | `4b / 0e` | **Yes** | Xatrix Metallic Club Cocktail Table (bar_rc) |
| `interiors/kp_int_couch_kpcut4.map` | `50×128×54` | `19b / 0e` | **Yes** | Xatrix Cutscene 19-Brush Upholstered Leather Couch (kpcut4) |
| `interiors/kp_int_deco_balustrade.map` | `192×40×108` | `7b / 0e` | **Yes** | Xatrix Crystal Palace Bowed Art Deco Balcony Balustrade (rcboss1) |
| `interiors/kp_int_deco_elev_portal.map` | `48×192×160` | `23b / 4e` | **Yes** | Xatrix Crystal Palace Working Art Deco Elevator Portal & Doors (rcboss1) |
| `interiors/kp_int_deco_medallion.map` | `64×16×115` | `8b / 0e` | **Yes** | Xatrix Crystal Palace Sculpted Art Deco Wall Medallion (kpdm5) |
| `interiors/kp_int_deco_skylight_dome.map` | `256×256×160` | `16b / 0e` | **Yes** | Xatrix Crystal Palace Art Deco Domed Ceiling Coffer & Skylight (team_towers) |
| `interiors/kp_int_deco_stained_window.map` | `288×64×256` | `10b / 0e` | **Yes** | Xatrix Crystal Palace Arched Art Deco Stained-Glass Window Bay (kpdm5) |
| `interiors/kp_int_diner_booth.map` | `84×96×48` | `7b / 0e` | **Yes** | Upholstered Bar / Diner Booth & Table Set (DM Safe) |
| `interiors/kp_int_diner_table_sr2.map` | `104×104×36` | `17b / 0e` | **Yes** | Xatrix Retro Chrome-Trimmed Round Cafe Table (sr2) |
| `interiors/kp_int_dresser_sr2.map` | `24×52×50` | `20b / 2e` | **Yes** | Xatrix Working Two-Drawer Wooden Dresser w/ Book (sr2) |
| `interiors/kp_int_file_cabinets.map` | `137×64×64` | `3b / 0e` | **Yes** | Xatrix Steel Filing Cabinet Bank (pv_boss) |
| `interiors/kp_int_file_desk_steel1.map` | `56×128×34` | `28b / 4e` | **Yes** | Xatrix Working Steel Office Desk with 4 Sliding Metal Drawers (steel1) |
| `interiors/kp_int_fridge_pvh.map` | `36×48×88` | `14b / 0e` | **Yes** | Xatrix Poisonville 14-Brush Kitchen Refrigerator (pv_h) |
| `interiors/kp_int_fridge_sr2.map` | `48×40×88` | `14b / 0e` | **Yes** | Xatrix Skid Row 14-Brush Open-Shelf Refrigerator (sr2) |
| `interiors/kp_int_high_tank_toilet_sy.map` | `44×40×118` | `24b / 1e` | **Yes** | Xatrix Salty Dog Vintage High-Tank Porcelain Toilet (bar_sy) |
| `interiors/kp_int_liquor_cabinet_barst.map` | `192×48×184` | `15b / 0e` | **Yes** | Xatrix Boiler Room Back-Bar Mahogany Liquor Cabinet & Bottles (bar_st) |
| `interiors/kp_int_liquor_shelf.map` | `128×20×96` | `7b / 1e` | **Yes** | Illuminated Back-Bar Liquor Bottle Shelf (DM Safe) |
| `interiors/kp_int_locker_bank.map` | `96×24×96` | `3b / 0e` | **Yes** | Triple Steel Locker Bank (96x24x96, DM Safe) |
| `interiors/kp_int_lockers_sr3.map` | `160×24×128` | `13b / 0e` | **Yes** | Xatrix Open-Door Industrial Steel Locker Bank (sr3) |
| `interiors/kp_int_office_desk.map` | `80×44×32` | `4b / 0e` | **Yes** | Executive Noir Wood Office Desk (80x44x32, DM Safe) |
| `interiors/kp_int_paint_rack_sr2.map` | `24×132×100` | `29b / 4e` | **Yes** | Xatrix Splintered Wooden Workshop Paint-Can Rack (sr2) |
| `interiors/kp_int_pawn_cage.map` | `136×48×104` | `7b / 0e` | **Yes** | Pawn-O-Matic Security Counter & Teller Grille (DM Safe) |
| `interiors/kp_int_pinball_kpcut4.map` | `48×108×84` | `16b / 0e` | **Yes** | Xatrix Cutscene 16-Brush Pinball Table (kpcut4) |
| `interiors/kp_int_pinball_machine.map` | `32×56×64` | `6b / 0e` | **Yes** | Backlit Bar Arcade Pinball Machine (DM Safe) |
| `interiors/kp_int_pool_table.map` | `104×56×34` | `9b / 0e` | **Yes** | Kingpin Bar Pool / Billiards Table (104x56x34, DM Safe) |
| `interiors/kp_int_restroom_door_bar_sr.map` | `70×16×112` | `6b / 1e` | **Yes** | Xatrix Swinging Bar Restroom Door w/ Men's Plaque (bar_sr) |
| `interiors/kp_int_safe_kpcut1.map` | `74×66×64` | `7b / 1e` | **Yes** | Xatrix Cutscene Working Wall Safe + Swinging Door (kpcut1) |
| `interiors/kp_int_safe_sr1.map` | `92×90×64` | `7b / 1e` | **Yes** | Xatrix Skid Row Free-Standing Steel Safe + Swinging Door (sr1) |
| `interiors/kp_int_salty_dog_bar_sy.map` | `248×272×176` | `82b / 1e` | **Yes** | Xatrix Salty Dog Nautical U-Bar, Canopy, Beer Taps & Gate (bar_sy) |
| `interiors/kp_int_sand_urn_sr1.map` | `16×16×36` | `13b / 0e` | **Yes** | Xatrix Lobby Standing Sand Urn / Ashtray (sr1) |
| `interiors/kp_int_ship_bunks_sy2.map` | `48×304×192` | `31b / 0e` | **Yes** | Xatrix Cargo Ship Crew Quarters Double Bunk Beds & Lockers (sy2) |
| `interiors/kp_int_ship_table.map` | `64×64×15` | `15b / 0e` | **Yes** | Xatrix Round Pipe-and-Wood Bar Table (bar_sy) |
| `interiors/kp_int_sink_bar_sr.map` | `24×40×26` | `17b / 0e` | **Yes** | Xatrix Restroom Porcelain Wall Sink w/ Faucet & P-Trap (bar_sr) |
| `interiors/kp_int_station_luggage.map` | `112×40×34` | `3b / 0e` | **Yes** | Xatrix Stacked Station Trunks & Luggage (rc1) |
| `interiors/kp_int_steel_desk_rival.map` | `128×56×39` | `14b / 0e` | **Yes** | Xatrix Industrial Steel Executive Desk with Twin Pedestals (team_rival) |
| `interiors/kp_int_stool_bar_sr.map` | `40×37×40` | `3b / 0e` | **Yes** | Xatrix Skid Row Classic Wooden Barstool (bar_sr) |
| `interiors/kp_int_stove_sr1.map` | `38×38×56` | `13b / 0e` | **Yes** | Xatrix Skid Row 13-Brush Apartment Gas Stove (sr1) |
| `interiors/kp_int_subway_console_rc1.map` | `64×192×96` | `9b / 0e` | **Yes** | Xatrix Radio City Subway Dispatch & Ticket Console (rc1) |
| `interiors/kp_int_toilet_bar_sr.map` | `40×56×44` | `17b / 1e` | **Yes** | Xatrix Restroom Porcelain Toilet & Cistern Tank (bar_sr) |
| `interiors/kp_int_toilet_pvh.map` | `40×56×36` | `28b / 2e` | **Yes** | Xatrix Poisonville Porcelain Toilet + Working Hinged Lid (pv_h) |
| `interiors/kp_int_typhoon_bar.map` | `384×144×63` | `33b / 2e` | **Yes** | Xatrix Club Typhoon Curved Art Deco Bar Counter & Beer Taps (bar_rc) |
| `interiors/kp_int_urinal_sr2.map` | `32×14×56` | `9b / 0e` | **Yes** | Xatrix Restroom Porcelain Wall Urinal & Drain (sr2) |
| `interiors/kp_int_wall_map_kpcut4.map` | `104×3×104` | `5b / 0e` | **Yes** | Xatrix Framed Kingpin City Strategy Wall Map (kpcut4) |
| `interiors/kp_int_wall_payphone.map` | `8×20×32` | `4b / 0e` | **Yes** | Xatrix Wall-Mounted Steel Payphone Box (bar_rc) |
| `interiors/kp_int_wood_chair_sr1.map` | `29×28×52` | `7b / 0e` | **Yes** | Xatrix Skid Row 7-Brush Wooden Chair (sr1) |
| `interiors/kp_int_wood_table_sr1.map` | `64×136×38` | `10b / 0e` | **Yes** | Xatrix Skid Row Wooden Dining Table w/ Ashtray (sr1) |

### `vehicles/` — Vehicles (74-Brush Cargo Truck, Rail Boxcar, Classic Sedan, Forklift & Flatbed Trailer) (17)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `vehicles/kp_veh_boxcar_walkin_ty1.map` | `388×128×192` | `37b / 0e` | **Yes** | Xatrix Trainyards Walk-In Open-Door Freight Boxcar (ty1) |
| `vehicles/kp_veh_car_sr4_a.map` | `288×152×144` | `3b / 0e` | **Yes** | Xatrix Skid Row Double-Stacked Junkyard Scrap Cars #1 (sr4) |
| `vehicles/kp_veh_car_sr4_b.map` | `272×136×96` | `2b / 0e` | **Yes** | Xatrix Skid Row Crushed Junkyard Scrap Car (sr4) |
| `vehicles/kp_veh_car_sr4_c.map` | `280×136×144` | `3b / 0e` | **Yes** | Xatrix Skid Row Double-Stacked Junkyard Scrap Cars #2 (sr4) |
| `vehicles/kp_veh_cargo_truck_sy1.map` | `112×294×156` | `74b / 0e` | **Yes** | Xatrix 74-Brush Shipyard Cargo Truck (sy1) |
| `vehicles/kp_veh_flatbed_trailer.map` | `192×92×64` | `7b / 0e` | **Yes** | Dock / Yard Flatbed Cargo Trailer (DM Safe) |
| `vehicles/kp_veh_forklift.map` | `104×56×76` | `15b / 0e` | **Yes** | Industrial Warehouse Forklift (DM Safe) |
| `vehicles/kp_veh_locomotive_ty2.map` | `128×472×192` | `20b / 1e` | **Yes** | Xatrix Trainyards 20-Brush Diesel Freight Locomotive (ty2) |
| `vehicles/kp_veh_monorail_rc4.map` | `512×128×256` | `11b / 1e` | **Yes** | Xatrix Radio City Suspended Elevated Monorail Car (rc4) |
| `vehicles/kp_veh_parked_car_rc2.map` | `128×256×48` | `7b / 0e` | **Yes** | Xatrix Radio City Parked Classic Sedan (rc2) |
| `vehicles/kp_veh_rail_flatcar_ty3.map` | `384×128×112` | `7b / 0e` | **Yes** | Xatrix Trainyards Loaded Cargo Rail Flatcar (ty3) |
| `vehicles/kp_veh_semi_trailer_steel4.map` | `360×128×124` | `22b / 0e` | **Yes** | Xatrix 22-Brush Loaded Flatbed Semi-Trailer with Landing Gear (steel4) |
| `vehicles/kp_veh_subway_train_rc1.map` | `128×768×176` | `52b / 0e` | **Yes** | Xatrix Radio City 52-Brush Passenger Subway Train (rc1) |
| `vehicles/kp_veh_train_boxcar_ty4.map` | `384×160×184` | `8b / 0e` | **Yes** | Xatrix Trainyards Steel Freight Railcar (ty4) |
| `vehicles/kp_veh_truck_rc4.map` | `289×112×128` | `60b / 0e` | **Yes** | Xatrix Radio City 60-Brush Delivery Truck (rc4) |
| `vehicles/kp_veh_truck_syh.map` | `126×284×116` | `60b / 0e` | **Yes** | Xatrix Shipyard 60-Brush Flatbed Truck (sy_h) |
| `vehicles/kp_veh_tugboat_syh.map` | `992×320×340` | `58b / 0e` | **Yes** | Xatrix Shipyard Harbor Tugboat / Work Barge (sy_h) |

### `lighting/` — Lighting (Streetlamps, Caged & Chain Pendants, Clipped Fluorescent & All 5 DM 3D Models) (18)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `lighting/kp_lgt_alley_lamp_sr2.map` | `20×20×116` | `11b / 0e` | **Yes** | Xatrix Skid Row Steel Alley Pedestal Lamp (sr2) |
| `lighting/kp_lgt_boulevard_lamp_rc5.map` | `160×16×308` | `5b / 0e` | **Yes** | Xatrix Radio City Double-Arm Boulevard Streetlamp Post (rc5) |
| `lighting/kp_lgt_caged_flood_ty3.map` | `26×20×28` | `22b / 0e` | **Yes** | Xatrix Trainyards 22-Brush Caged Industrial Floodlight (ty3) |
| `lighting/kp_lgt_caged_mill_lamp.map` | `32×32×43` | `11b / 0e` | **Yes** | Xatrix Steeltown Caged Hanging Foundry Light (steel1) |
| `lighting/kp_lgt_caged_sewer_lamp.map` | `32×32×44` | `10b / 0e` | **Yes** | Xatrix Caged Industrial Sewer Pendant Light (sewer) |
| `lighting/kp_lgt_chain_bar_lamp.map` | `32×128×101` | `5b / 0e` | **Yes** | Xatrix Boiler Room Chain-Hung Bar/Pool Light (bar_st) |
| `lighting/kp_lgt_club_pendant_rc.map` | `32×32×96` | `12b / 1e` | **Yes** | Xatrix Club Typhoon Hanging Chrome & Steel Pendant Lamp (bar_rc) |
| `lighting/kp_lgt_deco_sconce_towers.map` | `16×16×32` | `4b / 0e` | **Yes** | Xatrix Crystal Palace Tiered Art Deco Wall Sconce (team_towers) |
| `lighting/kp_lgt_desk_lamp_sr3.map` | `25×10×21` | `8b / 1e` | **Yes** | Xatrix Gooseneck Metal Desk / Workbench Lamp (sr3) |
| `lighting/kp_lgt_dm_models_kit.map` | `320×8×128` | `1b / 5e` | **Yes** | All 5 Vanilla-DM-Safe Stock 3D Light Fixture Models Kit (DM Safe) |
| `lighting/kp_lgt_exit_sign_bar_sr.map` | `32×2×16` | `25b / 0e` | **Yes** | Xatrix 25-Brush 3D Illuminated EXIT Doorway Sign (bar_sr) |
| `lighting/kp_lgt_fluorescent_clipped.map` | `152×40×10` | `2b / 2e` | **Yes** | Ceiling Fluorescent Fixture + Anti-Snag Clip Frustum (DM Safe) |
| `lighting/kp_lgt_gooseneck_dm4.map` | `80×32×33` | `12b / 0e` | **Yes** | Xatrix Industrial Wall-Arm Gooseneck Factory Lamp (kpdm4) |
| `lighting/kp_lgt_office_pendant_kpcut4.map` | `26×26×53` | `12b / 1e` | **Yes** | Xatrix Cutscene Octagonal Metal Pendant Lamp (kpcut4) |
| `lighting/kp_lgt_recessed_ty2.map` | `20×20×14` | `21b / 0e` | **Yes** | Xatrix Recessed Trainyard Ceiling Light Box (ty2) |
| `lighting/kp_lgt_shop_fluorescent_dm2.map` | `128×32×52` | `5b / 0e` | **Yes** | Xatrix Chain-Hung Warehouse Fluorescent Shop Light (kpdm2) |
| `lighting/kp_lgt_streetlamp_post.map` | `68×24×196` | `6b / 3e` | **Yes** | Noir Urban Streetlamp Post + Amber Flare + Junior (DM Safe) |
| `lighting/kp_lgt_track_post_rc4.map` | `24×24×152` | `9b / 0e` | **Yes** | Xatrix Radio City Illuminated Track Light Post (rc4) |

### `gameplay/` — Gameplay & Hazards (Burn Barrel, Electric Fence, Bagman Safe & Hopper, Geyser, Teleporter & SP) (11)

| Prefab | Footprint (`X×Y×Z`) | Brushes / Ents | DM Safe? | Description |
| :--- | :---: | :---: | :---: | :--- |
| `gameplay/kp_gp_bagman_cash_hopper.map` | `96×40×112` | `7b / 2e` | **Yes** | Bagman Enclosed Cashdrop Chute & Hopper (DM Safe) |
| `gameplay/kp_gp_bagman_safe_alcove.map` | `192×112×160` | `7b / 4e` | **Yes** | Bagman Team Safe Alcove + Grounded Safebag & Bracketed Flags (DM Safe) |
| `gameplay/kp_gp_burn_barrel.map` | `30×30×124` | `10b / 4e` | **Yes** | Classic Kingpin Alley Burn Barrel (DM Safe) |
| `gameplay/kp_gp_digital_clock.map` | `8×144×104` | `15b / 10e` | **Yes** | Xatrix Working 8-Digit Digital Counter & Control Panel (clock) |
| `gameplay/kp_gp_electric_fence.map` | `128×12×132` | `5b / 5e` | **Yes** | Electrified Chain-Link Security Fence + Sparks (DM Safe) |
| `gameplay/kp_gp_sp_breakable.map` | `147×53×104` | `7b / 4e` | **NO (SP/Mod)** | SP/Modded Breakable Wood Barricade & Explosive Drum (NOT Vanilla DM!) |
| `gameplay/kp_gp_teleporter_pad.map` | `80×80×6` | `5b / 3e` | **Yes** | Industrial Recessed Teleporter Pad + Destination (DM Safe) |
| `gameplay/kp_gp_trash_bin_steel2.map` | `32×32×16` | `8b / 0e` | **Yes** | Xatrix Open Galvanized Steel Trash / Ash Bin (steel2) |
| `gameplay/kp_gp_trash_fire_sr1.map` | `32×32×124` | `10b / 4e` | **Yes** | Xatrix Skid Row Verbatim Burn-Barrel Trash Can Fire (sr1) |
| `gameplay/kp_gp_turbine_hazard_rc4.map` | `112×112×28` | `10b / 1e` | **Yes** | Xatrix Radio City High-Speed Spinning Vent Turbine Hazard (rc4) |
| `gameplay/kp_gp_two_stage_geyser.map` | `112×112×336` | `14b / 15e` | **Yes** | Two-Stage Hull-Safe Geyser Vent + Mist Collar (DM Safe) |

---

## 2. Official Xatrix District Atmosphere Presets (`worldspawn`)

Exact `worldspawn` sky, OpenGL fog, 3dfx fog, and CD track values used across retail Kingpin:

| District / Theme | `sky` | `fogdensity` | `fogval` (GL RGB) | `fogdensity2` | `fogval2` (3dfx RGB) | `sounds` (CD) | Reference Maps |
| :--- | :---: | :---: | :--- | :---: | :--- | :---: | :--- |
| **Skid Row (cool dusk)** | `sr` | `0.000125`–`0.00025` | `0.20 0.35 0.40` *(or `0.3 0.3 0.35`)* | `0.0001` | `0.15 0.30 0.35` | `3`–`7` | `sr1`–`sr4`, `kpdm3`, `team_sr` |
| **Poisonville (toxic smog)** | `pv` | `0.0008`–`0.001` | `0.16 0.16 0.04` | `0.0005` | `0.20 0.22 0.12` | `2`, `5`–`7` | `pv_1`, `pv_h`, `kpdm2`, `bar_pv` |
| **Shipyard (thick harbor fog)** | `hl` | `0.001`–`0.0015` | `0.17 0.15 0.12` | `0.00055`–`0.00075` | `0.20 0.18 0.16` | `5`–`7` | `sy1`, `sy2`, `sy_h` |
| **Steeltown (foundry orange)** | `st` | `0.00018` | `0.70 0.28 0.16` | `0.00030` | `0.35 0.14 0.08` | `3`, `5`–`7` | `steel1`–`steel4`, `kpdm1` |
| **Trainyards (slate night)** | `ty` | `0.00013`–`0.00018` | `0.40 0.40 0.50` | `0.00015` | `0.40 0.40 0.50` | `2`–`5` | `ty1`–`ty4`, `team_rc` |
| **Radio City / Crystal Palace** | `rc` / `cp` | `0.0003` | `0.20 0.20 0.25` | `0.00005`–`0.00015` | `0.40 0.40 0.50` | `2`, `4`–`7` | `rc1`–`rc5`, `rcboss1`–`2`, `kpdm5` |
| **Smoky Interior Bar** | `bar` / `st` | `0.0005`–`0.001` | `0.25 0.20 0.20` *(or `0.11 0.11 0.11`)* | `0.00055` | `0.11 0.11 0.11` | *(none)* | `bar_sr`, `bar_st`, `bar_sy` |

---

## 3. Xatrix Mapping Tricks & Vanilla DM Entity Survival (SDK-Verified)

### What Survives vs. Gets Stripped in Vanilla `deathmatch 1`
Audit of all `SP_*` functions in the stock Kingpin 1.21 SDK:

- **3D Light Fixture Models — ALL 5 SURVIVE VANILLA DM (and cast real `ericw` lightmaps!):**
  - `light_sconce` (`models/props/sconce/light.md2`) — hidden color-variant spawnflags: **`16`** (`LIGHTB` broken/unlit blue), **`32`** (`LIGHTG` green), **`64`** (`LIGHTR` red), **`128`** (`LIGHTY` yellow). Combine with `spawnflags + 2` (`FLARE`), `dmg 2..5`, `health 64..96`, and `_color`!
  - `light_bulb` (`models/props/light/tris.md2` — hanging bare bulb)
  - `light_deco_sconce` (`models/props/decosconce/tris.md2` — Art Deco wall sconce)
  - `light_pendant` (`models/props/pendant/tris.md2` — hanging club/bar pendant lamp)
  - `light_chandelier` (`models/props/chandelier/tris.md2` — ornate chandelier)
  - All 5 automatically render `RF_FULLBRIGHT | RF2_NOSHADOW`, act as flares (`spawnflags 2`) or directional model lights (`AddLightSource`), **and** emit static light in `ericw-tools light`!
- **Fire & Smoke Particle Emitters — ALL 8 SURVIVE VANILLA DM:**
  - `light_fire_esm` (8), `light_fire_sm` (16), `light_fire_med` (24), `light_fire_lg` (32) — animated fire sprites + directional model lighting + static `ericw` light (used in `kpdm1`/`kpdm3`/`kpdm4` burn barrels!).
  - `smoke_esm` (5), `smoke_sm` (10), `smoke_med` (20), `smoke_lg` (30) — continuous rising smoke (`TE_SFXSMOKE` every `0.5s`, no `func_timer` needed; `alphalevel` clamps to `<= 10`).
- **Functional Brush/Hazard Entities — SURVIVE VANILLA DM:**
  - `props_steam_machine` (the **only** `props_*` entity that survives vanilla DM), `trigger_hurt_fire`, `trigger_hurt_electric`, `trigger_push`, `func_door`, `func_door_rotating`, `func_rotating`, `func_plat`, `func_lift`, `func_train`, `func_conveyor`, `func_button`, `func_wall`, `func_areaportal`, `func_timer`, `target_splash`, `target_speaker`, `misc_teleporter` + `misc_teleporter_dest`.
- **STRIPPED IN VANILLA `deathmatch 1` (`G_FreeEdict`) — CRITICAL DM TRAPS:**
  - **`func_explosive`** — disappears completely in vanilla DM! Never use `func_explosive` for load-bearing floors, walls, or boarded windows in a DM/Bagman map (players will see/fall right through a hole).
  - **`elements_raincloud` & `elements_snowcloud`** — stripped in vanilla DM (SP/co-op/modded only).
  - **`target_lightramp`** — stripped in vanilla DM (re-enabled in MH Patch).
  - **Nearly all `props_*` / `props2_*` / `props3_*` & `misc_explobox`** — stripped in vanilla DM (re-enabled in KPX/MonkeyMod; use the `weapon_blackjack` `"model"` trick in [kingpin-modes-and-tricks.md](kingpin-modes-and-tricks.md) for vanilla-DM static props).
  - **`dm_props_banner`** — only spawns when **both** `deathmatch 1` and `teamplay != 0` are active.

### Xatrix Architecture & Rendering Idioms
- **Faux Environment-Map Sheen (`SURF_WNDW33/66` on Solid Surfaces):** Xatrix applied `wndw33`/`wndw66` not only to glass, but to **painted metal (`metals/mt_sr_v24`), bank safes (`props2/safe_wa`), refrigerators (`props2/fridg1a`), and polished parquet floors (`wood/wd_cp_v5`)** so `<sky>winrefl.tga` projects real-time parallax reflections onto glossy opaque brushwork!
- **Always Add `"_minlight" "0.2"` to Moving Brush Entities:** Xatrix routinely set `_minlight` `0.15`–`0.3` on `func_door_rotating`, `func_door`, and `func_lift` so swinging/sliding brush models never look pitch-black in recessed frames.
- **Exact Door Sound Presets (`func_door` & `func_door_rotating` `"sounds"` key from `G_FUNC.C`):**
  - `1` = Silent | `0` or `2` = Industrial metal (`dr1`) | `3` = Wood / bar swing door (`dr2`) | `4` = Street / office door (`dr3`, Xatrix's #1 choice for swinging doors) | `5` = Light mechanical slide (`dr4`) | `6` = Heavy rolling steel shutter (`dr5`, pair with `speed 70`, `angle -1`) | `7` = Heavy iron / vault (`dr6`) | `8` = Dock / blast door (`dr7`) | `9` = Wood drawer | `10` = Metal drawer.
- **Xatrix Ladder Content Mask (`0x28030000`):** Across 52 stock maps, 83% of ladders (`118/142`) set `CONTENTS_LADDER | CONTENTS_DETAIL | CONTENTS_MONSTERCLIP | CONTENTS_PLAYERCLIP` (`0x28030000`) on `common/0_clip` so ladders never cut VIS leaves and block AI cleanly.
- **`func_areaportal` Sealing:** Make the `func_areaportal` brush `2u` thick using `common/0_trigger` (`contents 32768`, `flags 128` `SURF_NODRAW`), extending `2u` into the structural door jambs/header. Omit `"style"` in `.map` — `qbsp` assigns unique portal IDs automatically. Wire one door leaf's `"target"` to the portal's `"targetname"`.
- **`kprad` vs. `ericw-tools` `SURF_LIGHT` Warning:** Retail stock BSPs contain huge legacy `kprad` emissive values (`5,000`–`50,000`) on small panels (`common/li_mf_v12c`, `li_pv_v7`, `li_sr_ml6`). **Never copy those raw numbers into `ericw-tools 2.0`** — `ericw light` scales surface lights much hotter (`100`–`300` is typical for crisp glowing fixtures).
- **Junior-to-Light Ratio (~0.6:1):** Xatrix placed `4,659` `junior` entities alongside `7,686` `light` entities (`~60%`) so player/weapon models stay vividly shaded in dark alleys without blowing out world lightmaps. Stay under the `512` directional-light and `127` flare caps.

---

## 4. Verified Stock `sound/world/*.wav` Reference

All `125` files in retail `main/sound/world/` audited for header validity, duration, and loop continuity:

### Broken / Non-Looping Traps (NEVER Loop These!)
- **0-byte silent WAVs (124B header-only in retail):** **`world/mov_watr`**, **`world/stp_watr`** (avoid completely!).
- **Non-looping fade-out bursts:** `world/steam2`, `world/steam3`, `world/splashes`, `world/arc2`/`arc3`/`arc4`, `world/lightf_broke`/`broker` (trigger with `func_timer` if desired, never `spawnflags 1`).

### Verified Seamless Loops (Safe with `target_speaker` `spawnflags 1`)
- **City / Exterior Atmosphere:** `world/city` (`3.95s`), `world/city2` (`5.76s`), `world/citybg` (`3.95s`), `world/citybglow` (`3.95s`), `world/citybglow2` (`3.95s`), `world/amb_wind` (`4.93s`), `world/amb_indoor` (`1.07s`), `world/harboramb` (`9.04s`).
- **Water & Rain:** `world/waterfall` (`2.69s`), `world/water1` (`4.00s`), `world/canals1` (`3.92s`), `world/canals2` (`3.99s`), `world/rainout` (`5.08s`), `world/raintin` (`5.09s`), `world/rainwood` (`3.44s`), `world/rainwoodin` (`3.44s`), `world/toiletrunning` (`1.19s`).
- **Industrial / Machinery / Steam:** `world/mach_lt` (`2.28s`), `world/machinry` (`2.28s`), `world/bigfan` (`1.92s`), `world/turbine` (`1.35s`), `world/gen_loop` (`3.04s`), `world/piston_loop` (`0.84s`), `world/aircond` (`0.75s`), `world/aircompress` (`1.67s`), `world/escalator` (`2.27s`), `world/steam` (`2.97s`), `world/pipehiss` (`2.97s`), `world/truckidle` (`3.90s`).
- **Fire, Electric & Lights:** `world/fire` (`1.56s`), `world/fire_sm` (`4.46s`), `world/furnace` (`1.96s`), `world/transformer` (`1.83s`), `world/arc` (`1.02s`), `world/relays` (`2.32s`), `world/lightf_hum` (`1.97s`), `world/lightf_hum2` (`1.97s`), `world/neon` (`3.81s`), `world/sign` (`2.92s`), `world/alarm` (`3.81s`).
- **Bar / Club Music Loops:** `world/cypress2` (`17.29s`), `world/cypress3` (`9.98s`), `world/cypress4` (`15.05s`), `world/cypress5` (`8.56s`).

### Great Periodic One-Shot Accents (Drive via `func_timer` + `attenuation -1` / `volume 0.35`)
- **Urban / Harbor:** `world/foghorn` (`4.57s`), `world/foghornin` (`4.57s`), `world/trainhorn` (`4.35s`), `world/boatcreak` (`4.55s`), `world/pigeons` (`3.83s`), `world/dog1` (`1.00s`), `world/dog2` (`1.14s`), `world/woodcreak` (`2.50s`).
- **Industrial / Sparks / Triggers:** `world/arc2`/`arc3`/`arc4`, `world/drip_dual` (`0.29s`), `world/bigsplash` (`3.73s`), `world/hydraul1` (`4.28s`), `world/telering` (`2.99s`), `world/ding` (`2.69s`), `world/pawnbuzz` (`4.24s`), `world/glasbrk` (`1.02s`), `world/boardbreak` (`1.95s`), `world/metalbreak` (`1.20s`).

---

## 5. Top Verified Stock Textures Quick-Pick

All paths below are verified lowercase retail stock TGAs:

| Category | Verified Stock Textures (Size) | Best Use & Recommended Flags |
| :--- | :--- | :--- |
| **Compiler / Utility** | `common/0_clip`, `0_clip_mon`, `0_trigger`, `0_origin`, `0_hint`, `0_skip`, `0_sky1` (`32×32`) | Standard utility brushes (`func_areaportal` uses `common/0_trigger` + `32768 128 0`) |
| **Water** | `common/water_hl_v2` (`64×64`), `common/water3` (`128×128`) | `SURF_WARP \| SURF_TRANS33/66 \| SURF_TRANSLIGHT` (+ `SURF_FLOWING` for waterfalls) |
| **Emissive Lights** | `common/li_sr_v17` (`64×64`), `common/li_pv_v6` (`128×16` fluorescent!), `common/li_sr_ml6`, `common/li_pv_v7`, `common/li_mf_v12c` (`32×32`) | `SURF_LIGHT` (`100`–`300` in `ericw-tools`); `fit_all` on `li_pv_v6` for 128×16 ceiling tubes |
| **Bricks & Concrete** | `bricks/b_sr_20`, `s_sr_m6`, `s_sr_m7`, `b_rc_v4` (`128×128`), `bricks/c_sr_m2`, `c_sr_mb1v` (`256×128`), `bricks2/c_pv_18y` (`128×256`) | Structural walls, alleys, storm troughs (`SURF_CONCRETE`) |
| **Industrial Metal** | `metals/mt_sr_v24` (`64×64` dark steel trim), `mt_sr_v16` (`128×32` I-beam), `mt_sr_v13`, `mt_pv_m26y`, `m_hl_c10b`, `mt_sr_m2z` (`128×128`) | Trim, jambs, mullions, shutters, beams (`SURF_METAL` / `SURF_METAL_L`) |
| **Doors & Floors** | `floors/dr_st_m1d`, `dr_st_m4`, `dr_pv_vv1`, `dr_pv_vv2`, `fl_st_m2`, `rf_sr_m1` (`128×128`) | Swinging/sliding door leaves (`fit_all`) & concrete/steel decks |
| **Wood** | `wood/wd_st_m2`, `wd_sr_m3a`, `wd_sr_v13` (`128×128`), `wood/wd_cp_v5` (`64×64` glossy floor) | Fan blades, trim, docks, clubs (`SURF_WOOD`; pair `wd_cp_v5` with `SURF_WNDW33`) |
| **Props & Cover** | `props/barrel_v4`/`v2`/`v3t`/`v5` (`64×64`), `box_sr_m5`/`m6`/`m9` (`64×64`), `box_sr_m6s` (`128×128`), `dump_m4`/`m4a` (`64×64`), `safe` (`128×128`), `safe_w` (`64×64`), `fx/break_wd2` (`128×128`) | Barrels, edge-fitted crates, alley dumpsters, Bagman safe pads, breakable boards |
| **Alpha Grates, Rails & Fences** | `sprites/rail_v4`, `rail_c2` (`128×64` 32bpp), `sprites/fenc_md` (`128×128` 32bpp), `sprites/mb_grate_2`, `mb_grate_3` (`64×64` 32bpp) | `CONTENTS_FENCE \| CONTENTS_DETAIL` + `SURF_ALPHA \| SURF_TRANSLIGHT \| SURF_METAL_L` |
| **Windows (`pvglass/`)** | `pvglass/pv_g6` (`64×64`, `2×2` = `32×32` panes), `pvglass/pv_g8` (`64×64`, `2×1` = `32×64` panes), `pvglass/pv_g10` (`64×128`) | `CONTENTS_WINDOW \| CONTENTS_DETAIL` + `SURF_WNDW33/66 \| SURF_TRANSLIGHT`; snap brush sizes to whole pane multiples! |
