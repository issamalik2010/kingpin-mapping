#!/usr/bin/env python3
"""Pre-compile .map linter, skybox wrapper, and post-compile .bsp validator for Kingpin."""

from __future__ import annotations

import argparse
import array
from collections import defaultdict
import math
import os
from pathlib import Path
import re
import struct
import sys
from typing import Dict, List, Optional, Tuple


# --- Kingpin Bitmasks (verified against qfiles.h & TrenchBroom GameConfig.cfg) ---
CONTENTS_SOLID = 0x00000001
CONTENTS_WINDOW = 0x00000002
CONTENTS_MIST = 0x00000040
CONTENTS_FENCE = 0x00000080
CONTENTS_PROJECTILECLIP = 0x00004000
CONTENTS_AREAPORTAL = 0x00008000
CONTENTS_PLAYERCLIP = 0x00010000
CONTENTS_MONSTERCLIP = 0x00020000
CONTENTS_ORIGIN = 0x01000000
CONTENTS_DETAIL = 0x08000000
CONTENTS_TRANSLUCENT = 0x10000000
CONTENTS_LADDER = 0x20000000

SURF_LIGHT = 0x00000001
SURF_SLICK = 0x00000002
SURF_SKY = 0x00000004
SURF_WARP = 0x00000008
SURF_TRANS33 = 0x00000010
SURF_TRANS66 = 0x00000020
SURF_FLOWING = 0x00000040
SURF_NODRAW = 0x00000080
SURF_HINT = 0x00000100
SURF_SKIP = 0x00000200
SURF_ALPHA = 0x00001000
SURF_WNDW33 = 0x00004000
SURF_WNDW66 = 0x00008000
SURF_TRANSLIGHT = 0x00010000
SURF_TIN = 0x02000000  # SURF_SNOW in Kingpin; collides with Q2 SURF_ALPHATEST in ericw-tools

STOCK_SKIES = {"sr", "pv", "st", "ty", "rc", "cp", "hl"}
SKY_FACES = ("rt", "bk", "lf", "ft", "up", "dn")
COMPILER_ONLY_PREFIXES = ("common/", "skip", "hint", "hintskip", "origin", "clip", "trigger")

MAX_TOKEN_BYTES = 127
MAX_LIGHTFLARES = 127
MAX_DIRECTIONAL_LIGHTS = 512
MAX_BLOCKLIGHTS_SAMPLES = 867
MAX_SKY_CLIP_VERTS = 62
STOCK_FAR_CLIP = 4096.0

# --- BSP Lump IDs & Limits ---
HEADER_LUMPS = 19
LUMP_ENTITIES = 0
LUMP_PLANES = 1
LUMP_VERTEXES = 2
LUMP_VISIBILITY = 3
LUMP_NODES = 4
LUMP_TEXINFO = 5
LUMP_FACES = 6
LUMP_LIGHTING = 7
LUMP_LEAFS = 8
LUMP_LEAFFACES = 9
LUMP_LEAFBRUSHES = 10
LUMP_EDGES = 11
LUMP_SURFEDGES = 12
LUMP_MODELS = 13
LUMP_BRUSHES = 14
LUMP_BRUSHSIDES = 15
LUMP_POP = 16
LUMP_AREAS = 17
LUMP_AREAPORTALS = 18

LUMP_NAMES = (
    "ENTITIES",
    "PLANES",
    "VERTEXES",
    "VISIBILITY",
    "NODES",
    "TEXINFO",
    "FACES",
    "LIGHTING",
    "LEAFS",
    "LEAFFACES",
    "LEAFBRUSHES",
    "EDGES",
    "SURFEDGES",
    "MODELS",
    "BRUSHES",
    "BRUSHSIDES",
    "POP",
    "AREAS",
    "AREAPORTALS",
)

VANILLA_COUNT_LIMITS = {
    LUMP_PLANES: 65536,
    LUMP_VERTEXES: 65536,
    LUMP_NODES: 65536,
    LUMP_TEXINFO: 8192,
    LUMP_FACES: 65536,
    LUMP_LEAFS: 65536,
    LUMP_LEAFFACES: 65536,
    LUMP_LEAFBRUSHES: 65536,
    LUMP_EDGES: 128000,
    LUMP_SURFEDGES: 256000,
    LUMP_MODELS: 1024,
    LUMP_BRUSHES: 8192,
    LUMP_BRUSHSIDES: 65536,
    LUMP_AREAS: 256,
    LUMP_AREAPORTALS: 1024,
}
VANILLA_BYTE_LIMITS = {
    LUMP_ENTITIES: 0x40000,      # 256 KiB
    LUMP_VISIBILITY: 0x100000,   # 1 MiB
    LUMP_LIGHTING: 0x200000,     # 2 MiB
}
KPX_MAX_LUMP_ELEMS = 1 << 24     # 16,777,216
KPX_BYTE_LIMITS = {
    LUMP_ENTITIES: 64 * 1024 * 1024,
    LUMP_VISIBILITY: 256 * 1024 * 1024,
    LUMP_LIGHTING: 256 * 1024 * 1024,
}

# Precompiled regexes for fast streaming .map parsing
RE_KV = re.compile(r'^\s*"([^"]*)"\s+"([^"]*)"\s*(?://.*)?$')
RE_PLANE_PREFIX = re.compile(
    r'^\s*\(\s*([^\s)]+)\s+([^\s)]+)\s+([^\s)]+)\s*\)\s*'
    r'\(\s*([^\s)]+)\s+([^\s)]+)\s+([^\s)]+)\s*\)\s*'
    r'\(\s*([^\s)]+)\s+([^\s)]+)\s+([^\s)]+)\s*\)\s*'
    r'(?:"([^"]+)"|(\S+))\s+(.*)$'
)
RE_VALVE_TEX = re.compile(
    r'^\[\s*([^\]]+)\s*\]\s*\[\s*([^\]]+)\s*\]\s*'
    r'([^\s]+)\s+([^\s]+)\s+([^\s]+)'
    r'(?:\s+(-?\d+)\s+(-?\d+)\s+(-?\d+))?'
)
RE_Q2_TEX = re.compile(
    r'^([^\s\[]+)\s+([^\s]+)\s+([^\s]+)\s+([^\s]+)\s+([^\s]+)'
    r'(?:\s+(-?\d+)\s+(-?\d+)\s+(-?\d+))?'
)


class Diagnostics:
    """Collects ERROR / WARN / INFO messages grouped by severity."""

    def __init__(self) -> None:
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.infos: List[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def info(self, msg: str) -> None:
        self.infos.append(msg)

    def emit(self) -> int:
        for msg in self.infos:
            print(f"[INFO]  {msg}")
        for msg in self.warnings:
            print(f"[WARN]  {msg}")
        for msg in self.errors:
            print(f"[ERROR] {msg}")
        print(
            f"\nSummary: {len(self.errors)} error(s), "
            f"{len(self.warnings)} warning(s), {len(self.infos)} info notice(s)."
        )
        return 1 if self.errors else 0


def _strip_quotes(s: str) -> str:
    return s[1:-1] if len(s) >= 2 and s[0] == '"' and s[-1] == '"' else s


def _parse_int(val: Optional[str], default: int = 0) -> int:
    if val is None or val == "":
        return default
    try:
        return int(float(val))
    except ValueError:
        return default


def _parse_float(val: Optional[str], default: Optional[float] = None) -> Optional[float]:
    if val is None or val == "":
        return default
    try:
        return float(val)
    except ValueError:
        return default


def _resolve_gamedir(map_path: Path, explicit: Optional[str]) -> Optional[Path]:
    if explicit:
        p = Path(explicit)
        if (p / "main").is_dir() and not ((p / "maps").is_dir() or (p / "textures").is_dir() or (p / "env").is_dir()):
            return p / "main"
        return p
    if map_path.parent.name.lower() == "maps":
        return map_path.parent.parent
    return None


def _is_compiler_tex(tex_lower: str) -> bool:
    base = tex_lower.rsplit("/", 1)[-1]
    return tex_lower.startswith("common/") or base in COMPILER_ONLY_PREFIXES or tex_lower in COMPILER_ONLY_PREFIXES


def _inspect_tga(path: Path, check_brightness: bool = True) -> Tuple[Optional[str], Optional[int], Optional[int]]:
    """Return (error_message, bpp, sampled_max_rgb_of_opaque_pixels)."""
    try:
        with path.open("rb") as f:
            hdr = f.read(18)
            if len(hdr) < 18:
                return ("truncated TGA header (<18 bytes)", None, None)
            id_len, cmap_type, img_type = hdr[0], hdr[1], hdr[2]
            width, height = struct.unpack_from("<HH", hdr, 12)
            bpp, desc = hdr[16], hdr[17]
            if img_type not in (2, 10):
                return (f"unsupported TGA image type {img_type} (expected 2 uncompressed or 10 RLE)", bpp, None)
            if bpp not in (24, 32):
                return (f"unsupported TGA bpp={bpp} (expected 24 or 32)", bpp, None)
            if width == 0 or height == 0:
                return ("zero-dimension TGA", bpp, None)
            if (desc & 0x20) != 0:
                # Top-left origin can load upside-down or glitch depending on tool
                pass
            if not check_brightness or img_type != 2 or width * height > 2048 * 2048:
                return (None, bpp, None)

            f.seek(18 + id_len)
            px_bytes = bpp // 8
            row_bytes = width * px_bytes
            row_step = max(1, height // 64)
            col_step = max(1, width // 64)
            max_rgb = 0
            for y in range(0, height, row_step):
                f.seek(18 + id_len + y * row_bytes)
                row = f.read(row_bytes)
                if len(row) < row_bytes:
                    break
                for x in range(0, width, col_step):
                    off = x * px_bytes
                    b, g, r = row[off], row[off + 1], row[off + 2]
                    if bpp == 32 and row[off + 3] == 0:
                        continue
                    hi = max(r, g, b)
                    if hi > max_rgb:
                        max_rgb = hi
            return (None, bpp, max_rgb)
    except OSError as exc:
        return (f"unreadable TGA ({exc})", None, None)


def _check_entities_common(
    entities: List[Dict[str, str]],
    diag: Diagnostics,
    strict_vanilla: bool,
    from_bsp: bool = False,
) -> Dict[str, object]:
    """Validate worldspawn keys, token lengths, spawns, flares, dynamic lights, and Bagman/Crash."""
    worldspawn: Optional[Dict[str, str]] = None
    tb_entities = 0
    long_tokens: List[str] = []
    sp_spawns = 0
    dm_spawns = 0
    cashspawns = 0
    cashspawn_missing_type = 0
    safebags = 0
    crash_spawns = 0
    gang_spawns = 0
    bomb_zones = 0
    vip_zones = 0
    flare_count = 0
    flare_warnings = 0
    dir_light_count = 0
    ramp_warnings = 0
    steam_range_warnings = 0
    smoke_life_warnings = 0
    silent_wav_warnings = 0
    nonloop_wav_warnings = 0
    loop_attn_warnings = 0
    dm_stripped_ents = 0
    zero_cashbags = 0
    unnamed_friendlies = 0
    hostile_casts = 0
    hostile_triggered_casts = 0
    hostile_territories = 0
    long_centerprints: List[str] = []
    missing_bmodel_ents: List[str] = []
    bmodel_required_classes = {
        "elements_raincloud", "elements_snowcloud",
        "ai_territory", "ai_event_hostile", "ai_event_follow",
        "func_door", "func_door_rotating", "func_button", "func_plat", "func_explosive",
        "trigger_multiple", "trigger_once", "trigger_push", "trigger_unlock",
        "trigger_hurt", "trigger_hurt_fire", "trigger_gravity", "misc_cutscene_trigger",
    }

    for idx, ent in enumerate(entities):
        cls = ent.get("classname", "")
        if idx == 0 and cls == "worldspawn":
            worldspawn = ent
        has_tb = any(k.startswith("_tb_") for k in ent)
        if has_tb:
            tb_entities += 1

        for k, v in ent.items():
            kb = len(k.encode("utf-8", errors="replace"))
            vb = len(v.encode("utf-8", errors="replace"))
            if kb > MAX_TOKEN_BYTES or vb > MAX_TOKEN_BYTES:
                if len(long_tokens) < 5:
                    long_tokens.append(f"{cls or f'entity#{idx}'}.{k} ({max(kb, vb)}B)")

        if cls == "info_player_start":
            sp_spawns += 1
        elif cls == "info_player_deathmatch":
            dm_spawns += 1
        elif cls == "dm_cashspawn":
            cashspawns += 1
            ctype = ent.get("type", "").strip()
            if ctype not in ("cashroll", "cashbag"):
                cashspawn_missing_type += 1
        elif cls == "dm_safebag":
            safebags += 1
        elif cls == "info_crash_start":
            crash_spawns += 1
        elif cls == "info_gang_start":
            gang_spawns += 1
        elif cls == "trigger_bomb":
            bomb_zones += 1
        elif cls == "trigger_vip":
            vip_zones += 1

        if cls == "lightflare":
            flare_count += 1
            sf = _parse_int(ent.get("spawnflags"), 0)
            if (sf & 2) == 0:
                flare_warnings += 1
            dmg = _parse_int(ent.get("dmg"), 0)
            if dmg < 0 or dmg > 5:
                diag.warn(f"lightflare has dmg={dmg}; SDK rejects values outside 0..5.")
        elif cls == "light":
            sf = _parse_int(ent.get("spawnflags"), 0)
            if sf & 2:
                flare_count += 1
            elif sf & 8:
                strength = _parse_float(ent.get("light"), 300.0) or 300.0
                if strength > 100.0:
                    dir_light_count += 1
        elif cls == "junior":
            dir_light_count += 1
        elif cls == "target_lightramp":
            msg = ent.get("message", "")
            spd = _parse_float(ent.get("speed"), 0.0) or 0.0
            if not ent.get("target") or len(msg) != 2 or not msg.islower() or msg[0] == msg[1] or spd <= 0:
                ramp_warnings += 1
        elif cls == "props_steam_machine":
            for skey in ("thudsurf", "thudsnd"):
                if skey in ent:
                    sv = _parse_int(ent.get(skey), 5)
                    if sv < 1 or sv > 10:
                        steam_range_warnings += 1
        elif cls == "target_splash":
            if _parse_int(ent.get("sounds"), 0) == 8 and "deadticks" in ent:
                dt = _parse_int(ent.get("deadticks"), 6)
                if dt < 2:
                    smoke_life_warnings += 1
        elif cls == "target_speaker":
            noise_norm = ent.get("noise", "").strip().lower().replace("\\", "/")
            if noise_norm.endswith(".wav"):
                noise_norm = noise_norm[:-4]
            if noise_norm in ("world/mov_watr", "world/stp_watr"):
                silent_wav_warnings += 1
            sf = _parse_int(ent.get("spawnflags"), 0)
            if sf & 1:
                if noise_norm in ("world/steam2", "world/steam3", "world/splashes"):
                    nonloop_wav_warnings += 1
                attn_raw = ent.get("attenuation", "").strip()
                if attn_raw and attn_raw != "3":
                    loop_attn_warnings += 1
        elif cls in ("func_explosive", "elements_raincloud", "elements_snowcloud"):
            dm_stripped_ents += 1
        elif cls in ("item_cashbagsmall", "item_cashbaglarge"):
            cc = _parse_int(ent.get("currentcash"), 0)
            if cc <= 0:
                zero_cashbags += 1
        elif cls in ("ai_territory", "ai_event_hostile"):
            hostile_territories += 1
        elif cls.startswith("cast_"):
            cg = _parse_int(ent.get("cast_group"), 0)
            if cg == 1 and not ent.get("name", "").strip():
                unnamed_friendlies += 1
            elif cg >= 2:
                hostile_casts += 1
                sf = _parse_int(ent.get("spawnflags"), 0)
                if ent.get("targetname", "").strip() or (sf & 2):
                    hostile_triggered_casts += 1

        if cls != "worldspawn" and cls != "target_lightramp" and "message" in ent:
            raw_msg = ent.get("message", "")
            # Split on literal two-char \n escape or actual newline
            for seg in raw_msg.replace("\\n", "\n").split("\n"):
                if len(seg) > 38:
                    if len(long_centerprints) < 4:
                        long_centerprints.append(f"{cls}#{idx} ({len(seg)}ch)")
                    break

        if cls in bmodel_required_classes:
            has_bmodel = ("model" in ent) if from_bsp else (ent.get("__brush_count", "0") != "0")
            if not has_bmodel and len(missing_bmodel_ents) < 6:
                missing_bmodel_ents.append(f"{cls}#{idx}")

    if worldspawn is None:
        diag.error("Missing worldspawn entity (entity #0 must have classname 'worldspawn').")
        sky = "sr"
    else:
        sky = worldspawn.get("sky", "").strip()
        if not sky:
            diag.warn("worldspawn is missing 'sky' key (engine defaults to 'sr').")
            sky = "sr"
        if "skyrotate" in worldspawn or "skyaxis" in worldspawn:
            diag.warn("worldspawn sets Q2 'skyrotate'/'skyaxis', which Kingpin ignores.")

        bouncestyled = worldspawn.get("_bouncestyled")
        if bouncestyled is None:
            diag.warn("worldspawn omits '_bouncestyled'; set '\"_bouncestyled\" \"0\"' for ericw light to avoid FPS drops.")
        elif bouncestyled.strip() != "0":
            diag.warn(f"worldspawn '_bouncestyled' is '{bouncestyled}'; recommend '0' for Kingpin performance.")

        for mkey in ("_minlight", "light"):
            if mkey in worldspawn:
                mv = _parse_float(worldspawn[mkey])
                if mv is not None and mv > 1.0:
                    diag.error(
                        f"worldspawn '{mkey}' is '{worldspawn[mkey]}' (> 1.0); "
                        "ericw-tools Q2/Kingpin mode expects 0..1 (e.g. 0.05..0.20), so >1 washes out the map."
                    )

        ws_msg = worldspawn.get("message", "")
        if ws_msg:
            if "\r" in ws_msg or "\n" in ws_msg:
                diag.warn(
                    "worldspawn 'message' contains a raw CR/LF newline inside quotes "
                    "(overwrites line 1 in console; use the two-character '\\n' escape instead)."
                )
            elif (hostile_casts > 0 or unnamed_friendlies > 0) and dm_spawns == 0 and len(ws_msg.encode("utf-8", errors="replace")) > 22:
                diag.warn(
                    f"SP worldspawn 'message' is {len(ws_msg)}B (> 22B budget for autosave 'ENTERING %s' in comment[32]; "
                    "may print 'Com_sprintf: overflow in 32' on map load)."
                )

    if tb_entities > 0:
        msg = (
            f"Found unstripped TrenchBroom '_tb_*' properties on {tb_entities} entity/entities; "
            "enable 'Strip TrenchBroom specific entity properties' on export for stock Kingpin / Crash / CTF."
        )
        if strict_vanilla:
            diag.error(msg)
        else:
            diag.warn(msg)

    if long_tokens:
        diag.error(
            f"Entity key/value exceeds Kingpin COM_Parse {MAX_TOKEN_BYTES}-byte buffer limit: "
            + ", ".join(long_tokens)
        )

    if (sp_spawns + dm_spawns + crash_spawns + gang_spawns) == 0:
        diag.error("No player spawns found (need info_player_start, info_player_deathmatch, or Crash spawns).")
    elif sp_spawns == 0:
        diag.warn("No 'info_player_start' found (add one so 'map <name>' works in solo/listen testing).")

    if missing_bmodel_ents:
        diag.error(
            f"Brush-required entity/entities have no brush geometry / model (*N) — will crash with 'PF_setmodel: NULL' on load: "
            + ", ".join(missing_bmodel_ents)
        )
    if cashspawn_missing_type > 0:
        diag.error(
            f"{cashspawn_missing_type} 'dm_cashspawn' entity/entities missing valid 'type' ('cashroll' or 'cashbag') "
            "— stock SDK passes NULL and crashes on map load!"
        )
    if cashspawns > 0 and safebags < 2:
        diag.warn(f"Bagman map has {cashspawns} dm_cashspawn(s) but only {safebags} dm_safebag(s) (normally >= 2).")
    if (crash_spawns > 0 or gang_spawns > 0) and (bomb_zones < 2 and vip_zones < 1):
        diag.warn("Crash spawns present without >= 2 trigger_bomb or >= 1 trigger_vip objective zones.")

    if flare_warnings > 0:
        diag.warn(f"{flare_warnings} lightflare entity/entities missing spawnflags bit 2 (FLARE).")
    if flare_count > MAX_LIGHTFLARES:
        diag.error(f"Found {flare_count} flare entities (exceeds SDK limit of {MAX_LIGHTFLARES}).")
    if dir_light_count > MAX_DIRECTIONAL_LIGHTS:
        diag.error(
            f"Found {dir_light_count} directional model lights (junior + dynamic lights > 100); "
            f"SDK limit is {MAX_DIRECTIONAL_LIGHTS}."
        )
    if ramp_warnings > 0:
        diag.warn(
            f"{ramp_warnings} target_lightramp entity/entities have invalid target, 2-letter message, or speed <= 0."
        )
    if steam_range_warnings > 0:
        diag.warn(
            f"{steam_range_warnings} props_steam_machine key(s) (thudsurf/thudsnd) outside 1..10 "
            "(SDK silently clamps > 10 back to 5)."
        )
    if smoke_life_warnings > 0:
        diag.warn(
            f"{smoke_life_warnings} target_splash (sounds 8 / TE_SFXSMOKE2) entity/entities have deadticks < 2 "
            "(below 1.8s fade-in; renderer past_life branch suppresses early draw)."
        )
    if silent_wav_warnings > 0:
        diag.warn(
            f"{silent_wav_warnings} target_speaker entity/entities reference broken 0-byte stock WAV "
            "('world/mov_watr' or 'world/stp_watr' — silent in retail Kingpin)."
        )
    if nonloop_wav_warnings > 0:
        diag.warn(
            f"{nonloop_wav_warnings} looped target_speaker entity/entities use non-looping stock burst WAV "
            "(steam2/steam3/splashes)."
        )
    if loop_attn_warnings > 0:
        diag.warn(
            f"{loop_attn_warnings} looped target_speaker entity/entities (spawnflags 1) set attenuation != 3 "
            "(snd_dma.c ignores attenuation on loops and hardcodes 0.003 / ~413u; use staggered triggered speakers for far reach)."
        )
    if dm_stripped_ents > 0 and (dm_spawns > 0 or safebags > 0 or cashspawns > 0):
        diag.warn(
            f"{dm_stripped_ents} entity/entities (func_explosive / elements_raincloud / elements_snowcloud) "
            "are stripped by vanilla Kingpin 1.21 in deathmatch 1 (SP/co-op/modded only)."
        )
    if zero_cashbags > 0:
        diag.warn(
            f"{zero_cashbags} item_cashbagsmall/item_cashbaglarge entity/entities have missing or <= 0 'currentcash' "
            "(prints 'Counterfeit money! 0 dollars found' in SP)."
        )
    if unnamed_friendlies > 0:
        diag.warn(
            f"{unnamed_friendlies} friendly cast_* entity/entities (cast_group 1) lack a 'name' key "
            "(SDK logs warning: all friendly characters MUST have a name)."
        )
    if (hostile_casts - hostile_triggered_casts) > 0 and hostile_territories == 0:
        untriggered = hostile_casts - hostile_triggered_casts
        diag.warn(
            f"{untriggered}/{hostile_casts} untriggered hostile cast_* entity/entities (cast_group >= 2) have no "
            "ai_territory or ai_event_hostile brush (cast_group >= 2 alone will stand passively unless approached with a raised weapon)."
        )
    if long_centerprints:
        diag.warn(
            "Trigger/door 'message' has unwrapped line(s) > 38 chars (Kingpin SCR_DrawCenterString does not wrap "
            f"and truncates at 40 stock / 64 KPX chars; add explicit '\\n' breaks): {', '.join(long_centerprints)}"
        )

    diag.info(
        f"Entities: {len(entities)} total | spawns: {sp_spawns} SP, {dm_spawns} DM, "
        f"{crash_spawns}/{gang_spawns} Crash | Bagman: {cashspawns} cashspawn, {safebags} safebag | "
        f"flares: {flare_count}, dir_lights: {dir_light_count}"
    )
    return {"sky": sky, "worldspawn_present": worldspawn is not None}


def _inspect_pcx_thumb(pcx_path: Path, diag: Diagnostics) -> None:
    """Validate a Kingpin post-game voting thumbnail (192x128 8-bit PCX v5, index 255 unused)."""
    try:
        raw = pcx_path.read_bytes()
    except OSError as exc:
        diag.warn(f"Thumbnail '{pcx_path.name}': cannot read ({exc}).")
        return
    if len(raw) < 128 + 769:
        diag.warn(f"Thumbnail '{pcx_path.name}': file too small to be an 8-bit PCX with 256-color palette.")
        return
    mfg, ver, enc, bpp, xmin, ymin, xmax, ymax = struct.unpack("<BBBBHHHH", raw[:12])
    planes = raw[65]
    bpl = struct.unpack("<H", raw[66:68])[0]
    w = xmax - xmin + 1
    h = ymax - ymin + 1
    if (mfg, ver, enc, bpp, planes) != (10, 5, 1, 8, 1):
        diag.warn(
            f"Thumbnail '{pcx_path.name}': expected 8-bit RLE PCX v5 (10,5,1,8,1), got {(mfg, ver, enc, bpp, planes)}."
        )
        return
    if (w, h) != (192, 128):
        diag.warn(f"Thumbnail '{pcx_path.name}': size is {w}x{h} (standard Kingpin voting thumbnail is 192x128).")
    if raw[-769] != 0x0C:
        diag.warn(f"Thumbnail '{pcx_path.name}': missing trailing 0x0C VGA 256-color palette marker.")
        return
    pal255 = (raw[-3], raw[-2], raw[-1])
    # Decode RLE scanlines (pure stdlib) to ensure transparent index 255 is never drawn
    body = raw[128:-769]
    pos = 0
    blen = len(body)
    uses_255 = False
    for _ in range(h):
        x = 0
        while x < bpl and pos < blen:
            b = body[pos]
            pos += 1
            if (b & 0xC0) == 0xC0:
                run = b & 0x3F
                if pos >= blen:
                    break
                val = body[pos]
                pos += 1
            else:
                run = 1
                val = b
            if val == 255 and x < w:
                uses_255 = True
            x += run
    if uses_255:
        diag.warn(
            f"Thumbnail '{pcx_path.name}': pixel data uses palette index 255 (transparent in Kingpin; keep 0..254 only)."
        )
    else:
        diag.info(
            f"Thumbnail '{pcx_path.name}': valid {w}x{h} 8-bit PCX v5 (index 255 unused, pal[255]={pal255})."
        )


def _check_skybox_assets(
    sky: str,
    gamedir: Path,
    uses_wndw: bool,
    diag: Diagnostics,
) -> None:
    if sky.lower() in STOCK_SKIES:
        return
    env_dir = gamedir / "env"
    missing_faces = [s for s in SKY_FACES if not (env_dir / f"{sky}{s}.tga").is_file()]
    if missing_faces:
        diag.error(
            f"Custom sky '{sky}' missing TGA face(s) in {env_dir}: "
            + ", ".join(f"{sky}{s}.tga" for s in missing_faces)
        )
    refl = env_dir / f"{sky}winrefl.tga"
    if not refl.is_file():
        if uses_wndw:
            diag.error(f"Map uses wndw33/wndw66 but custom sky '{sky}' lacks reflection map: {refl}")
        else:
            diag.warn(f"Custom sky '{sky}' lacks reflection map '{sky}winrefl.tga' in {env_dir}.")


def cmd_check_map(args: argparse.Namespace) -> int:
    map_path = Path(args.map)
    if not map_path.is_file():
        print(f"[ERROR] Map file not found: {map_path}", file=sys.stderr)
        return 1

    diag = Diagnostics()
    stem = map_path.stem
    if any(c.isupper() for c in stem) or " " in stem or ("-" in stem and not stem.startswith("kpq2-")):
        diag.warn(f"Map filename '{map_path.name}' should be strictly lowercase with underscores (no spaces/hyphens).")
    if stem.startswith(("bar_", "office_")):
        diag.info(f"Map prefix '{stem.split('_', 1)[0]}_' disables weapons in Kingpin.")
    elif stem.startswith("pawn_"):
        diag.info("Map prefix 'pawn_' forces Pawn-o-matic UI and returns players to the previous map.")

    header_game: Optional[str] = None
    header_format: Optional[str] = None
    entities: List[Dict[str, str]] = []
    current_ent: Optional[Dict[str, str]] = None
    in_brush = False
    worldspawn_brushes = 0
    total_brushes = 0
    structural_faces = 0
    structural_sky_faces = 0
    tin_structural_faces = 0
    projclip_brushes = 0
    ladder_missing_clip_brushes = 0
    unlit_trans_faces = 0
    uses_wndw = False

    tex_usage: Dict[str, int] = {}  # bit 1 = opaque, bit 2 = SURF_ALPHA
    bad_case_tex: set[str] = set()
    min_pt = [math.inf, math.inf, math.inf]
    max_pt = [-math.inf, -math.inf, -math.inf]

    # Spatial geometry tracking for movement, safebag grounding, clip overhang, water-jump, and alpha-grate checks
    solid_world_boxes: List[Tuple[float, float, float, float, float, float]] = []
    sky_world_boxes: List[Tuple[float, float, float, float, float, float]] = []
    water_world_boxes: List[Tuple[float, float, float, float, float, float]] = []
    pure_playerclip_boxes: List[Tuple[float, float, float, float, float, float]] = []
    alpha_grate_boxes: List[Tuple[float, float, float, float, float, float, str]] = []
    wall_bevel_clips: List[Tuple[float, float, float, float, float, float]] = []
    push_boxes: List[Tuple[Dict[str, str], Tuple[float, float, float, float, float, float]]] = []
    structural_phong_groups = 0
    ent_structural_brushes = 0

    brush_contents_or = 0
    brush_is_structural_world = False
    brush_min = [math.inf, math.inf, math.inf]
    brush_max = [-math.inf, -math.inf, -math.inf]
    brush_has_sky = False
    brush_has_alpha_grate = ""
    brush_has_xy_bevel = False
    brush_face_count = 0

    unclosed_kv_lines = 0

    with map_path.open("r", encoding="utf-8", errors="replace") as f:
        for line_no, raw in enumerate(f, 1):
            s = raw.strip()
            if not s:
                continue
            if s.startswith("//"):
                if s.lower().startswith("// game:"):
                    header_game = s.split(":", 1)[1].strip()
                elif s.lower().startswith("// format:"):
                    header_format = s.split(":", 1)[1].strip()
                continue

            if current_ent is None:
                if s == "{":
                    current_ent = {}
                    ent_brush_count = 0
                    ent_structural_brushes = 0
                continue

            if not in_brush:
                if s == "{":
                    in_brush = True
                    ent_brush_count += 1
                    total_brushes += 1
                    brush_contents_or = 0
                    brush_is_structural_world = False
                    brush_min = [math.inf, math.inf, math.inf]
                    brush_max = [-math.inf, -math.inf, -math.inf]
                    brush_has_sky = False
                    brush_has_alpha_grate = ""
                    brush_has_xy_bevel = False
                    brush_face_count = 0
                    if len(entities) == 0 and current_ent.get("classname", "") == "worldspawn":
                        worldspawn_brushes += 1
                        brush_is_structural_world = True
                    continue
                if s == "}":
                    if ent_brush_count > 0:
                        current_ent["__brush_count"] = str(ent_brush_count)
                    if (
                        current_ent.get("classname") == "func_group"
                        and _parse_float(current_ent.get("_phong"), 0.0)
                        and ent_structural_brushes >= 12
                    ):
                        structural_phong_groups += 1
                    entities.append(current_ent)
                    current_ent = None
                    continue
                mkv = RE_KV.match(s)
                if mkv:
                    current_ent[mkv.group(1)] = mkv.group(2)
                elif s.count('"') % 2 == 1:
                    unclosed_kv_lines += 1
                continue

            # Inside a brush
            if s == "}":
                in_brush = False
                if brush_contents_or & CONTENTS_PROJECTILECLIP:
                    projclip_brushes += 1
                if (brush_contents_or & CONTENTS_LADDER) and not (
                    brush_contents_or & (CONTENTS_PLAYERCLIP | CONTENTS_SOLID | CONTENTS_MIST)
                ):
                    ladder_missing_clip_brushes += 1
                if brush_min[0] < math.inf:
                    bbox = (brush_min[0], brush_min[1], brush_min[2], brush_max[0], brush_max[1], brush_max[2])
                    ent_cls = current_ent.get("classname", "") if current_ent else ""
                    non_solid_mask = (
                        CONTENTS_MIST | 0x20 | CONTENTS_PLAYERCLIP | CONTENTS_MONSTERCLIP
                        | CONTENTS_AREAPORTAL | CONTENTS_ORIGIN | CONTENTS_LADDER
                    )
                    if (brush_contents_or & 0x20) and not (brush_contents_or & CONTENTS_MIST):
                        water_world_boxes.append(bbox)
                    if (
                        (brush_contents_or & CONTENTS_PLAYERCLIP)
                        and not (brush_contents_or & (CONTENTS_SOLID | CONTENTS_LADDER))
                    ):
                        pure_playerclip_boxes.append(bbox)
                    if brush_is_structural_world:
                        if brush_has_sky:
                            sky_world_boxes.append(bbox)
                        elif (brush_contents_or & non_solid_mask) == 0:
                            solid_world_boxes.append(bbox)
                        if brush_has_alpha_grate and (bbox[5] - bbox[2]) <= 16.0:
                            alpha_grate_boxes.append((*bbox, brush_has_alpha_grate))
                        if (
                            (brush_contents_or & CONTENTS_PLAYERCLIP)
                            and not (brush_contents_or & CONTENTS_LADDER)
                            and brush_has_xy_bevel
                        ):
                            wall_bevel_clips.append(bbox)
                    elif ent_cls in ("func_group", "func_detail", "func_detail_wall", "func_detail_fence"):
                        if ent_cls == "func_group" and not (brush_contents_or & (CONTENTS_DETAIL | CONTENTS_TRANSLUCENT | non_solid_mask)):
                            ent_structural_brushes += 1
                        if not brush_has_sky and (brush_contents_or & non_solid_mask) == 0:
                            solid_world_boxes.append(bbox)
                    elif ent_cls == "trigger_push" and current_ent is not None:
                        push_boxes.append((current_ent, bbox))
                continue

            mp = RE_PLANE_PREFIX.match(s)
            if not mp:
                continue

            brush_face_count += 1
            coords = [float(mp.group(i)) for i in range(1, 10)]
            for idx in range(0, 9, 3):
                for axis in range(3):
                    val = coords[idx + axis]
                    if val < min_pt[axis]:
                        min_pt[axis] = val
                    if val > max_pt[axis]:
                        max_pt[axis] = val
                    if val < brush_min[axis]:
                        brush_min[axis] = val
                    if val > brush_max[axis]:
                        brush_max[axis] = val

            # Compute plane normal to detect vertical XY bevels (wall clip ramps) and horizontal grates
            v1x, v1y, v1z = coords[0] - coords[3], coords[1] - coords[4], coords[2] - coords[5]
            v2x, v2y, v2z = coords[6] - coords[3], coords[7] - coords[4], coords[8] - coords[5]
            nx = v1y * v2z - v1z * v2y
            ny = v1z * v2x - v1x * v2z
            nz = v1x * v2y - v1y * v2x
            nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nx, ny, nz = nx / nlen, ny / nlen, nz / nlen
            if abs(nz) < 0.15 and abs(nx) > 0.15 and abs(ny) > 0.15:
                brush_has_xy_bevel = True

            tex = mp.group(10) or mp.group(11) or ""
            tail = mp.group(12)
            mv = RE_VALVE_TEX.match(tail)
            if mv:
                contents = _parse_int(mv.group(6), 0)
                flags = _parse_int(mv.group(7), 0)
            else:
                mq = RE_Q2_TEX.match(tail)
                if mq:
                    contents = _parse_int(mq.group(6), 0)
                    flags = _parse_int(mq.group(7), 0)
                else:
                    contents = 0
                    flags = 0

            brush_contents_or |= contents
            if flags & SURF_SKY:
                brush_has_sky = True
            if (flags & SURF_ALPHA) and abs(nz) > 0.85 and "grate" in tex.lower():
                brush_has_alpha_grate = tex.lower()
            is_detail = (contents & (CONTENTS_DETAIL | CONTENTS_TRANSLUCENT)) != 0
            if brush_is_structural_world and not is_detail:
                structural_faces += 1
                if flags & SURF_SKY:
                    structural_sky_faces += 1
                if flags & SURF_TIN:
                    tin_structural_faces += 1

            if flags & (SURF_WNDW33 | SURF_WNDW66):
                uses_wndw = True
            if (flags & (SURF_ALPHA | SURF_TRANS33 | SURF_TRANS66 | SURF_WNDW33 | SURF_WNDW66)) and not (
                flags & SURF_TRANSLIGHT
            ):
                unlit_trans_faces += 1

            tex_norm = tex.replace("\\", "/")
            if any(c.isupper() for c in tex) or " " in tex or "\\" in tex:
                bad_case_tex.add(tex)
            usage_bit = 2 if (flags & SURF_ALPHA) else 1
            tex_key = tex_norm.lower()
            tex_usage[tex_key] = tex_usage.get(tex_key, 0) | usage_bit

    if header_game or header_format:
        diag.info(f"Header: Game={header_game or '?'} | Format={header_format or '?'}")
    else:
        diag.info("No TrenchBroom header comments found (not an error, just plain .map text).")

    if unclosed_kv_lines > 0:
        diag.warn(
            f"Found {unclosed_kv_lines} entity key/value line(s) split across raw line breaks inside quotes "
            "(raw CR/LF inside 'message' overwrites line 1 in Kingpin console; use literal '\\n' escape on one line)."
        )

    ent_summary = _check_entities_common(entities, diag, args.strict_vanilla, from_bsp=False)

    if worldspawn_brushes == 0:
        diag.error("worldspawn has 0 brushes (map cannot seal or compile).")
    elif structural_sky_faces == 0:
        diag.warn(
            "No structural worldspawn faces have SURF_SKY (0x4). "
            "Required if open-air (indoor-only sealed maps can ignore)."
        )

    if tin_structural_faces > 0:
        diag.error(
            f"{tin_structural_faces} structural worldspawn face(s) have 'tin' / SURF_SNOW (0x02000000). "
            "ericw-tools 2.0 alpha 8+ reads 0x02000000 as Q2 SURF_ALPHATEST, causing hull LEAKS and broken portals!"
        )
    if projclip_brushes > 0:
        diag.error(
            f"{projclip_brushes} brush(es) use broken CONTENTS_PROJECTILECLIP (0x4000); causes solid HOM in Kingpin."
        )
    if ladder_missing_clip_brushes > 0:
        diag.warn(
            f"{ladder_missing_clip_brushes} ladder brush(es) set CONTENTS_LADDER (0x20000000) without "
            "playerclip (0x10000), solid (0x1), or mist (0x40) — players will fall through!"
        )
    if unlit_trans_faces > 0:
        diag.info(
            f"{unlit_trans_faces} alpha/trans/wndw face(s) lack 'trans light' (0x10000); "
            "they will render fullbright unless intentional or running stock 1.21."
        )

    if bad_case_tex:
        msg = (
            f"{len(bad_case_tex)} texture reference(s) contain uppercase/spaces/backslashes "
            f"(risks MAX_GLTEXTURES kicks on stock Kingpin): {', '.join(sorted(bad_case_tex)[:6])}"
        )
        if args.strict_vanilla:
            diag.error(msg)
        else:
            diag.warn(msg)

    mixed_alpha_tex = [t for t, bits in sorted(tex_usage.items()) if bits == 3 and not _is_compiler_tex(t)]
    if mixed_alpha_tex:
        diag.warn(
            f"{len(mixed_alpha_tex)} texture(s) used BOTH opaque and with SURF_ALPHA (0x1000) "
            f"(renderer texture-cache collision): {', '.join(mixed_alpha_tex[:6])}"
        )

    # --- Spatial Geometry Lints (Safebag Grounding, Push Hull, Clip Overhang, Alpha Grates) ---
    # 1. Floating or sunken dm_safebag (MOVETYPE_NONE, money_lg.md2 min_z = -14.96 -> exact Z = floor_z + 15)
    for ent in entities:
        if ent.get("classname") != "dm_safebag":
            continue
        parts = ent.get("origin", "").split()
        if len(parts) != 3:
            continue
        try:
            sx, sy, sz = float(parts[0]), float(parts[1]), float(parts[2])
        except ValueError:
            continue
        floors_below = [
            b[5]
            for b in solid_world_boxes
            if (b[0] - 4.0 <= sx <= b[3] + 4.0) and (b[1] - 4.0 <= sy <= b[4] + 4.0) and (b[5] <= sz + 2.0)
        ]
        if floors_below:
            z_floor = max(floors_below)
            dz = sz - z_floor
            if abs(dz - 15.0) > 3.5:
                diag.warn(
                    f"dm_safebag at ({sx:.0f}, {sy:.0f}, {sz:.0f}) is {dz:.1f}u above floor z={z_floor:.0f} "
                    f"(MOVETYPE_NONE; set origin Z={z_floor + 15.0:.0f} = floor_z + 15 so it doesn't float/sink)."
                )

    # 2. Horizontal trigger_push 72u player-hull ceiling-bonk check
    vert_pushes = [
        bb for pe, bb in push_boxes if _parse_float(pe.get("angle"), 0.0) == -1.0
    ]
    for pe, bb in push_boxes:
        ang = _parse_float(pe.get("angle"), 0.0)
        if ang is None or ang < 0:
            continue
        px0, py0, pz0, px1, py1, pz1 = bb
        # Check if a solid ceiling/lip overlaps the horizontal push within the standing 72u hull above pz0
        for sb in solid_world_boxes:
            if sb[3] <= px0 + 4.0 or sb[0] >= px1 - 4.0 or sb[4] <= py0 + 4.0 or sb[1] >= py1 - 4.0:
                continue
            # Solid underside sitting inside (pz0 + 16, pz0 + 68) can catch a rising 72u player's head!
            if (pz0 + 16.0) < sb[2] < (pz0 + 68.0) and sb[5] > sb[2]:
                # Only warn if this horizontal push is paired with a vertical push shaft or low overhead deck
                overlaps_vert = any(
                    not (vb[3] <= px0 or vb[0] >= px1 or vb[4] <= py0 or vb[1] >= py1)
                    and vb[5] >= pz0 - 8.0
                    for vb in vert_pushes
                )
                if overlaps_vert:
                    diag.warn(
                        f"Horizontal trigger_push (z={pz0:.0f}..{pz1:.0f}) paired with vertical lift overlaps "
                        f"ceiling underside at z={sb[2]:.0f} within 72u player hull (start lateral push higher to avoid head bonks)."
                    )
                    break

    # 3. Overhanging beveled wall PLAYERCLIP ramp corner-snag check
    overhang_clips = 0
    for cb in wall_bevel_clips:
        cx0, cy0, cz0, cx1, cy1, cz1 = cb
        # Find solid wall brushes touching/backing this clip ramp in Z and XY
        touching_walls = [
            sb for sb in solid_world_boxes
            if (sb[5] > cz0 + 4.0 and sb[2] < cz1 - 4.0)
            and (sb[3] >= cx0 - 2.0 and sb[0] <= cx1 + 2.0)
            and (sb[4] >= cy0 - 2.0 and sb[1] <= cy1 + 2.0)
            and max(sb[3] - sb[0], sb[4] - sb[1]) >= max(cx1 - cx0, cy1 - cy0)
        ]
        if not touching_walls:
            continue
        # If the clip ramp's wider span sticks past ALL backing walls on an end by 1..24u, flag corner overhang!
        w_min_x = min(w[0] for w in touching_walls)
        w_max_x = max(w[3] for w in touching_walls)
        w_min_y = min(w[1] for w in touching_walls)
        w_max_y = max(w[4] for w in touching_walls)
        span_x = cx1 - cx0
        span_y = cy1 - cy0
        if span_x >= span_y and ((cx0 < w_min_x - 1.0 and cx1 > w_min_x + 4.0) or (cx1 > w_max_x + 1.0 and cx0 < w_max_x - 4.0)):
            overhang_clips += 1
        elif span_y > span_x and ((cy0 < w_min_y - 1.0 and cy1 > w_min_y + 4.0) or (cy1 > w_max_y + 1.0 and cy0 < w_max_y - 4.0)):
            overhang_clips += 1
    if overhang_clips > 0:
        diag.warn(
            f"{overhang_clips} beveled wall PLAYERCLIP ramp(s) extend past their backing wall corner "
            "(can snag wall-hugging players in open air; trim clip ramps strictly inside wall corners)."
        )

    # 4. Horizontal SURF_ALPHA grate over skybox/void (HOM smear / skybox bleed check)
    sky_grates = 0
    for gx0, gy0, gz0, gx1, gy1, gz1, gtex in alpha_grate_boxes:
        gcx, gcy = 0.5 * (gx0 + gx1), 0.5 * (gy0 + gy1)
        has_solid_below = any(
            (sb[0] <= gcx <= sb[3]) and (sb[1] <= gcy <= sb[4]) and (sb[5] <= gz0 + 1.0)
            for sb in solid_world_boxes
        )
        if not has_solid_below:
            sky_grates += 1
    if sky_grates > 0:
        diag.warn(
            f"{sky_grates} horizontal SURF_ALPHA grate brush(es) have no opaque solid floor beneath them "
            "(exposes skybox/void and causes camera-pan HOM smear; use solid recessed channels or non-alpha grates)."
        )

    # 5. ai_combat_spot inside solid world geometry check
    solid_combat_spots = 0
    for ent in entities:
        if ent.get("classname") != "ai_combat_spot":
            continue
        parts = ent.get("origin", "").split()
        if len(parts) != 3:
            continue
        try:
            cx, cy, cz = float(parts[0]), float(parts[1]), float(parts[2])
        except ValueError:
            continue
        # SDK tests actor standing hull (-16..16, -16..16, -24..48) around origin; check strict interior overlap
        if any(
            (sb[3] > cx - 15.0 and sb[0] < cx + 15.0)
            and (sb[4] > cy - 15.0 and sb[1] < cy + 15.0)
            and (sb[5] > cz - 23.0 and sb[2] < cz + 47.0)
            for sb in solid_world_boxes
        ):
            solid_combat_spots += 1
    if solid_combat_spots > 0:
        diag.warn(
            f"{solid_combat_spots} ai_combat_spot entity/entities overlap solid world brushes "
            "(SDK prints 'Warning: ai_combat_spot in solid' and ignores them)."
        )

    # 6. Waterline PLAYERCLIP water-jump blocker check (Kingpin pmove.c viewheight=36 -> max trigger lip Z_water+13)
    waterjump_clip_blockers = 0
    swimmable_waters = [wb for wb in water_world_boxes if (wb[5] - wb[2]) >= 36.0]
    if swimmable_waters and pure_playerclip_boxes:
        for cb in pure_playerclip_boxes:
            cx0, cy0, cz0, cx1, cy1, cz1 = cb
            for wb in swimmable_waters:
                # Overlaps water surface in XY, crosses near waterline, protrudes past Z_water+13.5u (but not sky-wall clip)
                if (
                    cx1 > wb[0] - 2.0 and cx0 < wb[3] + 2.0
                    and cy1 > wb[1] - 2.0 and cy0 < wb[4] + 2.0
                    and cz0 < wb[5] + 4.0
                    and (wb[5] + 13.5) < cz1 < (wb[5] + 96.0)
                ):
                    waterjump_clip_blockers += 1
                    break
    if waterjump_clip_blockers > 0:
        diag.warn(
            f"{waterjump_clip_blockers} PLAYERCLIP brush(es) cross a swimmable water surface and rise past Z_water + 13u "
            "(Kingpin PMF_TIME_WATERJUMP requires a CONTENTS_SOLID lip <= Z_water + 13u with clear air above; tall "
            "waterline PLAYERCLIP aborts the pop-out — keep waterline lips solid <= +12u and place clip ramps behind them)."
        )

    if structural_phong_groups > 0:
        diag.info(
            f"{structural_phong_groups} large func_group entity/entities (>=12 brushes) use _phong without CONTENTS_DETAIL "
            "(func_group merges into worldspawn as structural and can slow vis; prefer func_detail or CONTENTS_DETAIL)."
        )

    if min_pt[0] < math.inf:
        diag.info(
            f"Face-point bbox: ({min_pt[0]:.0f}, {min_pt[1]:.0f}, {min_pt[2]:.0f}) .. "
            f"({max_pt[0]:.0f}, {max_pt[1]:.0f}, {max_pt[2]:.0f}) across {total_brushes} brush(es) "
            f"({structural_faces} structural worldspawn faces)"
        )
        max_abs = max(abs(v) for v in (*min_pt, *max_pt))
        if max_abs > STOCK_FAR_CLIP:
            diag.info(
                f"Map extends to ±{max_abs:.0f} (beyond stock ±{int(STOCK_FAR_CLIP)} softBounds / far clip plane; "
                "expect fog/vis culling or KPX extended limits)."
            )

    gamedir = _resolve_gamedir(map_path, args.gamedir)
    if gamedir and gamedir.is_dir():
        _check_skybox_assets(str(ent_summary["sky"]), gamedir, uses_wndw, diag)
        tex_dir = gamedir / "textures"
        if tex_dir.is_dir():
            loose_checked = 0
            bright_tgas: List[str] = []
            no_bounce_meta: List[str] = []
            bad_alpha_24bit: List[str] = []
            for tkey, usage_bits in sorted(tex_usage.items()):
                if _is_compiler_tex(tkey):
                    continue
                tga = tex_dir / f"{tkey}.tga"
                if not tga.is_file():
                    continue
                loose_checked += 1
                err, bpp, max_rgb = _inspect_tga(tga)
                if err:
                    diag.warn(f"Texture '{tkey}.tga': {err}")
                    continue
                if (usage_bits & 2) and bpp == 24:
                    bad_alpha_24bit.append(tkey)
                if max_rgb is not None and max_rgb > 160:
                    bright_tgas.append(f"{tkey} ({max_rgb})")
                if not ((tex_dir / f"{tkey}.wal").is_file() or (tex_dir / f"{tkey}.wal_json").is_file()):
                    no_bounce_meta.append(tkey)
            if bad_alpha_24bit:
                diag.warn(
                    f"{len(bad_alpha_24bit)} SURF_ALPHA face texture(s) point to 24-bit TGAs (no alpha channel): "
                    + ", ".join(bad_alpha_24bit[:6])
                )
            if bright_tgas:
                diag.warn(
                    f"{len(bright_tgas)} loose world TGA(s) exceed Kingpin's ~0-127 50% darkening target: "
                    + ", ".join(bright_tgas[:6])
                )
            if no_bounce_meta:
                diag.info(
                    f"{len(no_bounce_meta)}/{loose_checked} loose TGA(s) lack .wal / .wal_json sidecars "
                    "(radiosity bounce will be white)."
                )
        pcx_thumb = gamedir / "pics" / f"{map_path.stem}.pcx"
        if pcx_thumb.is_file():
            _inspect_pcx_thumb(pcx_thumb, diag)
    elif args.gamedir:
        diag.warn(f"Specified gamedir not found: {args.gamedir}")

    return diag.emit()


def _parse_entstring(ent_text: str) -> List[Dict[str, str]]:
    """Parse LUMP_ENTITIES text into a list of entity key/value dictionaries (preserving multiline values)."""
    entities: List[Dict[str, str]] = []
    re_tok = re.compile(r'"([^"]*)"|(\{|\})')
    cur: Optional[Dict[str, str]] = None
    pending_key: Optional[str] = None
    for m in re_tok.finditer(ent_text):
        qval, brace = m.group(1), m.group(2)
        if brace == "{":
            cur = {}
            pending_key = None
        elif brace == "}":
            if cur is not None:
                entities.append(cur)
                cur = None
            pending_key = None
        elif qval is not None and cur is not None:
            if pending_key is None:
                pending_key = qval
            else:
                cur[pending_key] = qval
                pending_key = None
    return entities


def cmd_check_bsp(args: argparse.Namespace) -> int:
    bsp_path = Path(args.bsp)
    if not bsp_path.is_file():
        print(f"[ERROR] BSP file not found: {bsp_path}", file=sys.stderr)
        return 1

    diag = Diagnostics()
    fsize = bsp_path.stat().st_size
    if fsize < 8 + HEADER_LUMPS * 8:
        diag.error(f"BSP file too small ({fsize} bytes).")
        return diag.emit()

    with bsp_path.open("rb") as f:
        hdr = f.read(8 + HEADER_LUMPS * 8)
        magic = hdr[:4]
        version = struct.unpack_from("<i", hdr, 4)[0]
        lumps = [struct.unpack_from("<ii", hdr, 8 + i * 8) for i in range(HEADER_LUMPS)]

        if magic not in (b"IBSP", b"QBSP") or version != 38:
            diag.error(f"Unsupported BSP header: magic={magic!r}, version={version} (expected IBSP/QBSP v38).")
            return diag.emit()

        is_qbsp = magic == b"QBSP"
        elem_sizes = {
            LUMP_PLANES: 20,
            LUMP_VERTEXES: 12,
            LUMP_TEXINFO: 76,
            LUMP_SURFEDGES: 4,
            LUMP_MODELS: 48,
            LUMP_BRUSHES: 12,
            LUMP_AREAS: 8,
            LUMP_AREAPORTALS: 8,
            LUMP_NODES: 44 if is_qbsp else 28,
            LUMP_FACES: 28 if is_qbsp else 20,
            LUMP_LEAFS: 52 if is_qbsp else 28,
            LUMP_LEAFFACES: 4 if is_qbsp else 2,
            LUMP_LEAFBRUSHES: 4 if is_qbsp else 2,
            LUMP_EDGES: 8 if is_qbsp else 4,
            LUMP_BRUSHSIDES: 8 if is_qbsp else 4,
        }

        diag.info(f"BSP Header: {magic.decode()} v{version} ({fsize:,} bytes)")
        if is_qbsp and not args.kpx:
            diag.warn("QBSP v38 requires KPX (kp_extlimits_world 1); vanilla Kingpin 1.21 / MH cannot load it.")

        counts: Dict[int, int] = {}
        for i, (off, length) in enumerate(lumps):
            if off < 0 or length < 0 or off + length > fsize:
                diag.error(f"Lump {LUMP_NAMES[i]} out of file bounds (off={off}, len={length}, file={fsize}).")
                continue
            esz = elem_sizes.get(i)
            if esz and length % esz != 0:
                diag.error(f"Lump {LUMP_NAMES[i]} length {length} is not a multiple of element size {esz}.")
            if esz:
                counts[i] = length // esz

            if i in VANILLA_COUNT_LIMITS:
                cnt = counts.get(i, 0)
                vcap = VANILLA_COUNT_LIMITS[i]
                if cnt > vcap:
                    msg = f"Lump {LUMP_NAMES[i]} count {cnt:,} exceeds vanilla IBSP limit {vcap:,}."
                    if is_qbsp and args.kpx:
                        if cnt > KPX_MAX_LUMP_ELEMS:
                            diag.error(f"Lump {LUMP_NAMES[i]} count {cnt:,} exceeds KPX cap {KPX_MAX_LUMP_ELEMS:,}.")
                        else:
                            diag.info(msg + " (within KPX limit)")
                    else:
                        diag.error(msg)
            elif i in VANILLA_BYTE_LIMITS:
                vcap = VANILLA_BYTE_LIMITS[i]
                if length > vcap:
                    msg = f"Lump {LUMP_NAMES[i]} size {length:,} B exceeds vanilla limit {vcap:,} B."
                    kcap = KPX_BYTE_LIMITS.get(i)
                    if is_qbsp and args.kpx and kcap is not None:
                        if length > kcap:
                            diag.error(f"Lump {LUMP_NAMES[i]} size {length:,} B exceeds KPX cap {kcap:,} B.")
                        else:
                            diag.info(msg + " (within KPX limit)")
                    else:
                        diag.error(msg)

        if lumps[LUMP_VISIBILITY][1] == 0:
            diag.warn("VISIBILITY lump is empty (map is unvised or leaked during compile).")
        if lumps[LUMP_LIGHTING][1] == 0:
            diag.warn("LIGHTING lump is empty (map has no baked lightmaps and will render fullbright).")

        # World model bounding box
        if lumps[LUMP_MODELS][1] >= 48:
            f.seek(lumps[LUMP_MODELS][0])
            m0 = struct.unpack("<6f3f3i", f.read(48))
            span = (m0[3] - m0[0], m0[4] - m0[1], m0[5] - m0[2])
            diag.info(
                f"World bbox: ({m0[0]:.0f}, {m0[1]:.0f}, {m0[2]:.0f}) .. "
                f"({m0[3]:.0f}, {m0[4]:.0f}, {m0[5]:.0f}) | span {span[0]:.0f}x{span[1]:.0f}x{span[2]:.0f}"
            )
            if max(span) > STOCK_FAR_CLIP:
                diag.info(f"World span exceeds stock OpenGL far clip plane ({int(STOCK_FAR_CLIP)} units).")

        # Entities
        ent_off, ent_len = lumps[LUMP_ENTITIES]
        if ent_len > 0:
            f.seek(ent_off)
            ent_raw = f.read(ent_len).rstrip(b"\x00").decode("utf-8", errors="replace")
            entities = _parse_entstring(ent_raw)
            _check_entities_common(entities, diag, strict_vanilla=not args.kpx, from_bsp=True)

        # Texinfo
        ti_off, ti_len = lumps[LUMP_TEXINFO]
        tex_flags: List[int] = []
        tex_vecs: List[Tuple[float, ...]] = []
        upper_tex: set[str] = set()
        sky_ti = 0
        tin_ti = 0
        trans_unlit_ti = 0
        if ti_len > 0:
            f.seek(ti_off)
            ti_buf = f.read(ti_len)
            ti_struct = struct.Struct("<8fii32si")
            for vec0, vec1, vec2, vec3, vec4, vec5, vec6, vec7, fl, _val, name_b, _next in ti_struct.iter_unpack(ti_buf):
                tname = name_b.split(b"\x00", 1)[0].decode("ascii", errors="replace")
                tex_flags.append(fl)
                tex_vecs.append((vec0, vec1, vec2, vec3, vec4, vec5, vec6, vec7))
                if any(c.isupper() for c in tname):
                    upper_tex.add(tname)
                if fl & SURF_SKY:
                    sky_ti += 1
                if fl & SURF_TIN:
                    tin_ti += 1
                if (fl & (SURF_ALPHA | SURF_TRANS33 | SURF_TRANS66 | SURF_WNDW33 | SURF_WNDW66)) and not (
                    fl & SURF_TRANSLIGHT
                ):
                    trans_unlit_ti += 1
            if upper_tex:
                msg = f"{len(upper_tex)} BSP texinfo name(s) contain uppercase chars: {', '.join(sorted(upper_tex)[:6])}"
                if args.kpx:
                    diag.warn(msg)
                else:
                    diag.error(msg)
            if tin_ti > 0:
                diag.warn(f"{tin_ti} texinfo entry/entries use SURF_TIN (0x02000000).")
            diag.info(f"Texinfo: {len(tex_flags):,} entries ({sky_ti} SURF_SKY, {trans_unlit_ti} unlit alpha/trans)")

        # Exact surface lightmap extent & sky polygon vertex checks
        if not args.skip_extents and lumps[LUMP_FACES][1] > 0:
            f.seek(lumps[LUMP_VERTEXES][0])
            verts = array.array("f")
            verts.frombytes(f.read(lumps[LUMP_VERTEXES][1]))

            f.seek(lumps[LUMP_SURFEDGES][0])
            surfedges = array.array("i")
            surfedges.frombytes(f.read(lumps[LUMP_SURFEDGES][1]))

            f.seek(lumps[LUMP_EDGES][0])
            edges = array.array("I" if is_qbsp else "H")
            edges.frombytes(f.read(lumps[LUMP_EDGES][1]))

            f.seek(lumps[LUMP_FACES][0])
            face_buf = f.read(lumps[LUMP_FACES][1])
            face_struct = struct.Struct("<Iiiii4Bi" if is_qbsp else "<Hhihh4Bi")

            max_samples = 0
            bad_blocklights = 0
            bad_examples: List[str] = []
            sky_poly_overflow = 0
            num_texinfo = len(tex_flags)

            for _p, _s, firstedge, numedges, texinfo_idx, *_styles, lightofs in face_struct.iter_unpack(face_buf):
                if texinfo_idx < 0 or texinfo_idx >= num_texinfo or numedges <= 0:
                    continue
                fl = tex_flags[texinfo_idx]
                if (fl & SURF_SKY) and numedges > MAX_SKY_CLIP_VERTS:
                    sky_poly_overflow += 1
                if fl & (SURF_SKY | SURF_WARP | SURF_NODRAW):
                    continue
                if lightofs < 0 and (fl & (SURF_TRANS33 | SURF_TRANS66 | SURF_ALPHA | SURF_WNDW33 | SURF_WNDW66)):
                    continue

                v0, v1, v2, v3, v4, v5, v6, v7 = tex_vecs[texinfo_idx]
                s_min = math.inf
                s_max = -math.inf
                t_min = math.inf
                t_max = -math.inf
                for k in range(firstedge, firstedge + numedges):
                    se = surfedges[k]
                    vidx = edges[se * 2] if se >= 0 else edges[(-se) * 2 + 1]
                    vo = vidx * 3
                    vx, vy, vz = verts[vo], verts[vo + 1], verts[vo + 2]
                    sv = vx * v0 + vy * v1 + vz * v2 + v3
                    tv = vx * v4 + vy * v5 + vz * v6 + v7
                    if sv < s_min:
                        s_min = sv
                    if sv > s_max:
                        s_max = sv
                    if tv < t_min:
                        t_min = tv
                    if tv > t_max:
                        t_max = tv

                w = math.ceil(s_max / 16.0) - math.floor(s_min / 16.0) + 1
                h = math.ceil(t_max / 16.0) - math.floor(t_min / 16.0) + 1
                samples = w * h
                if samples > max_samples:
                    max_samples = samples
                if samples > MAX_BLOCKLIGHTS_SAMPLES:
                    bad_blocklights += 1
                    if len(bad_examples) < 5:
                        bad_examples.append(f"{w}x{h}={samples}")

            diag.info(
                f"Checked {len(face_buf) // face_struct.size:,} faces | "
                f"max lightmap samples={max_samples} (limit {MAX_BLOCKLIGHTS_SAMPLES})"
            )
            if bad_blocklights > 0:
                msg = (
                    f"{bad_blocklights} lit face(s) exceed {MAX_BLOCKLIGHTS_SAMPLES} lightmap samples "
                    f"(Error: Bad s_blocklights size in stock renderer): {', '.join(bad_examples)}"
                )
                if args.kpx:
                    diag.warn(msg)
                else:
                    diag.error(msg)
            if sky_poly_overflow > 0:
                diag.warn(
                    f"{sky_poly_overflow} SURF_SKY face(s) have > {MAX_SKY_CLIP_VERTS} edges "
                    "(risks renderer sky clipping polygon overflow)."
                )

    return diag.emit()


def _format_box_brush(
    x0: float,
    y0: float,
    z0: float,
    x1: float,
    y1: float,
    z1: float,
    inward_side: str,
    sky_tex: str,
    nodraw_tex: str,
    valve220: bool,
) -> str:
    """Return a 6-plane box brush with verified inward normals (Quake right-hand rule)."""
    # Each tuple: (p1, p2, p3, u_axis, v_axis, side_name)
    # Verified: (p2 - p1) x (p3 - p1) points into the brush interior on every face.
    planes = [
        ((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), "0 1 0 0", "0 0 -1 0", "+x"),
        ((x0, y1, z0), (x0, y1, z1), (x0, y0, z1), "0 1 0 0", "0 0 -1 0", "-x"),
        ((x1, y1, z0), (x1, y1, z1), (x0, y1, z1), "1 0 0 0", "0 0 -1 0", "+y"),
        ((x0, y0, z0), (x0, y0, z1), (x1, y0, z1), "1 0 0 0", "0 0 -1 0", "-y"),
        ((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), "1 0 0 0", "0 -1 0 0", "+z"),
        ((x0, y1, z0), (x0, y0, z0), (x1, y0, z0), "1 0 0 0", "0 -1 0 0", "-z"),
    ]
    out = ["{"]
    for p1, p2, p3, uax, vax, side_name in planes:
        is_sky = side_name == inward_side
        tex = sky_tex if is_sky else nodraw_tex
        flags = SURF_SKY if is_sky else SURF_NODRAW
        pts = f"( {p1[0]:.0f} {p1[1]:.0f} {p1[2]:.0f} ) ( {p2[0]:.0f} {p2[1]:.0f} {p2[2]:.0f} ) ( {p3[0]:.0f} {p3[1]:.0f} {p3[2]:.0f} )"
        if valve220:
            out.append(f"{pts} {tex} [ {uax} ] [ {vax} ] 0 1 1 {CONTENTS_SOLID} {flags} 0")
        else:
            out.append(f"{pts} {tex} 0 0 0 1 1 {CONTENTS_SOLID} {flags} 0")
    out.append("}")
    return "\n".join(out)


def cmd_wrap_skybox(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    out_path = Path(args.output)
    if not in_path.is_file():
        print(f"[ERROR] Input map not found: {in_path}", file=sys.stderr)
        return 1
    if out_path.resolve() == in_path.resolve() and not args.force:
        print("[ERROR] Refusing to overwrite input map in place without --force.", file=sys.stderr)
        return 1

    raw_text = in_path.read_text(encoding="utf-8", errors="replace")
    lines = raw_text.splitlines()
    valve220 = any("quake2 (valve)" in ln.lower() for ln in lines[:10])
    min_pt = [math.inf, math.inf, math.inf]
    max_pt = [-math.inf, -math.inf, -math.inf]
    has_sp_spawn = False
    has_sky_key = False
    has_bouncestyled = False

    ent_depth = 0
    in_worldspawn = False
    ws_first_brush_idx: Optional[int] = None
    ws_close_idx: Optional[int] = None
    ws_last_kv_idx: Optional[int] = None

    for idx, ln in enumerate(lines):
        s = ln.strip()
        if not s or s.startswith("//"):
            continue
        if s == "{":
            ent_depth += 1
            if ent_depth == 2 and in_worldspawn and ws_first_brush_idx is None:
                ws_first_brush_idx = idx
            continue
        if s == "}":
            if ent_depth == 1 and in_worldspawn and ws_close_idx is None:
                ws_close_idx = idx
                in_worldspawn = False
            ent_depth = max(0, ent_depth - 1)
            continue

        if ent_depth == 1:
            m = RE_KV.match(s)
            if m:
                k, v = m.group(1), m.group(2)
                if k == "classname" and v == "worldspawn" and ws_close_idx is None:
                    in_worldspawn = True
                elif k == "classname" and v == "info_player_start":
                    has_sp_spawn = True
                if in_worldspawn:
                    ws_last_kv_idx = idx
                    if k == "sky":
                        has_sky_key = True
                    elif k == "_bouncestyled":
                        has_bouncestyled = True
        elif ent_depth == 2:
            if not valve220 and "[" in s and "]" in s:
                valve220 = True
            mp = RE_PLANE_PREFIX.match(s)
            if mp:
                coords = [float(mp.group(i)) for i in range(1, 10)]
                for p in range(0, 9, 3):
                    for axis in range(3):
                        val = coords[p + axis]
                        if val < min_pt[axis]:
                            min_pt[axis] = val
                        if val > max_pt[axis]:
                            max_pt[axis] = val

    if min_pt[0] == math.inf or ws_close_idx is None:
        print("[ERROR] Could not locate worldspawn brushes/bounds in input map.", file=sys.stderr)
        return 1

    pad = float(args.pad)
    th = float(args.thickness)
    ix0, iy0, iz0 = math.floor(min_pt[0] - pad), math.floor(min_pt[1] - pad), math.floor(min_pt[2] - pad)
    ix1, iy1, iz1 = math.ceil(max_pt[0] + pad), math.ceil(max_pt[1] + pad), math.ceil(max_pt[2] + pad)
    ox0, oy0, oz0 = ix0 - th, iy0 - th, iz0 - th
    ox1, oy1, oz1 = ix1 + th, iy1 + th, iz1 + th

    shells = [
        _format_box_brush(ox0, oy0, oz0, ix0, oy1, oz1, "+x", args.sky_tex, args.nodraw_tex, valve220),  # West
        _format_box_brush(ix1, oy0, oz0, ox1, oy1, oz1, "-x", args.sky_tex, args.nodraw_tex, valve220),  # East
        _format_box_brush(ix0, oy0, oz0, ix1, iy0, oz1, "+y", args.sky_tex, args.nodraw_tex, valve220),  # South
        _format_box_brush(ix0, iy1, oz0, ix1, oy1, oz1, "-y", args.sky_tex, args.nodraw_tex, valve220),  # North
        _format_box_brush(ix0, iy0, oz0, ix1, iy1, iz0, "+z", args.sky_tex, args.nodraw_tex, valve220),  # Floor
        _format_box_brush(ix0, iy0, iz1, ix1, iy1, oz1, "-z", args.sky_tex, args.nodraw_tex, valve220),  # Ceiling
    ]

    kv_insert: List[str] = []
    if not has_sky_key:
        kv_insert.append(f'"sky" "{args.sky}"')
    if not has_bouncestyled:
        kv_insert.append('"_bouncestyled" "0"')

    kv_pos = (ws_last_kv_idx + 1) if ws_last_kv_idx is not None else (ws_first_brush_idx or ws_close_idx)
    out_lines = list(lines[:kv_pos]) + kv_insert + list(lines[kv_pos:ws_close_idx]) + shells + list(lines[ws_close_idx:])

    if args.add_spawn and not has_sp_spawn:
        cx = 0.5 * (min_pt[0] + max_pt[0])
        cy = 0.5 * (min_pt[1] + max_pt[1])
        cz = max_pt[2] + 32.0
        out_lines.extend(["{", '"classname" "info_player_start"', f'"origin" "{cx:.0f} {cy:.0f} {cz:.0f}"', "}"])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(
        f"Wrapped {in_path} -> {out_path} with 6 skybox brushes "
        f"(inner {ix0:.0f}..{ix1:.0f}, {iy0:.0f}..{iy1:.0f}, {iz0:.0f}..{iz1:.0f}; sky='{args.sky}')."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Kingpin mapping validator & skybox shell helper (TrenchBroom + ericw-tools + KPX)."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_map = sub.add_parser("check-map", help="Lint a Kingpin .map file and referenced assets before compiling.")
    p_map.add_argument("map", help="Path to .map file.")
    p_map.add_argument("--gamedir", help="Kingpin game data dir (e.g. main/). Auto-detected from maps/ parent.")
    p_map.add_argument(
        "--strict-vanilla",
        action="store_true",
        help="Promote uppercase texture names and unstripped _tb_* keys from WARN to ERROR.",
    )

    p_bsp = sub.add_parser("check-bsp", help="Verify IBSP/QBSP v38 limits, lumps, and lightmap extents.")
    p_bsp.add_argument("bsp", help="Path to compiled .bsp file.")
    p_bsp.add_argument("--kpx", action="store_true", help="Allow KPX QBSP v38 extended limits.")
    p_bsp.add_argument(
        "--skip-extents",
        action="store_true",
        help="Skip per-face lightmap sample (<= 867) and sky-edge checks for instant lump inspection.",
    )

    p_wrap = sub.add_parser("wrap-skybox", help="Enclose an unsealed .map in 6 non-overlapping skybox walls.")
    p_wrap.add_argument("input", help="Source .map file.")
    p_wrap.add_argument("output", help="Destination .map file.")
    p_wrap.add_argument("--sky", default="sr", help="worldspawn 'sky' value if missing (default: sr).")
    p_wrap.add_argument("--sky-tex", default="sky/sr", help="Texture name on inward sky faces (default: sky/sr).")
    p_wrap.add_argument(
        "--nodraw-tex", default="common/nodraw", help="Texture name on outward/side faces (default: common/nodraw)."
    )
    p_wrap.add_argument("--pad", type=float, default=256.0, help="Padding outside geometry bbox (default: 256).")
    p_wrap.add_argument("--thickness", type=float, default=64.0, help="Skybox wall thickness (default: 64).")
    p_wrap.add_argument(
        "--add-spawn",
        action="store_true",
        help="Append an info_player_start above bbox top if none exists.",
    )
    p_wrap.add_argument("--force", action="store_true", help="Allow overwriting input path in place.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.cmd == "check-map":
        return cmd_check_map(args)
    if args.cmd == "check-bsp":
        return cmd_check_bsp(args)
    if args.cmd == "wrap-skybox":
        return cmd_wrap_skybox(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
