#!/usr/bin/env python3
"""Release preparation helpers for Kingpin maps: PCX thumbnails, .wal_json bounce colors, and txt readmes."""

from __future__ import annotations

import argparse
import collections
from datetime import date
import json
from pathlib import Path
import re
import struct
import sys
from typing import Dict, List, Optional, Tuple


# ------------------------------------------------------------------------------
# 1. Kingpin 192x128 8-bit RLE PCX v5 voting thumbnail generator
# ------------------------------------------------------------------------------
def _encode_pcx_v5(width: int, height: int, indices: bytes, palette_rgb: bytes) -> bytes:
    """Pure-stdlib 8-bit RLE PCX v5 encoder (mfg=10, ver=5, enc=1, bpp=8, planes=1)."""
    if len(palette_rgb) != 768:
        raise ValueError("Palette must be 768 bytes (256 RGB triplets).")
    if len(indices) != width * height:
        raise ValueError("Index buffer length must equal width * height.")
    bpl = width + (width % 2)
    hdr = struct.pack(
        "<BBBBHHHHHH48sBBHHHH54s",
        10, 5, 1, 8,
        0, 0, width - 1, height - 1,
        72, 72,
        b"\x00" * 48,
        0, 1,
        bpl, 1,
        width, height,
        b"\x00" * 54,
    )
    out = bytearray(hdr)
    for y in range(height):
        row = indices[y * width:(y + 1) * width]
        if bpl > width:
            row = row + b"\x00"
        x = 0
        while x < bpl:
            val = row[x]
            run = 1
            while x + run < bpl and run < 63 and row[x + run] == val:
                run += 1
            if run > 1 or (val & 0xC0) == 0xC0:
                out.append(0xC0 | run)
                out.append(val)
            else:
                out.append(val)
            x += run
    out.append(0x0C)
    out.extend(palette_rgb)
    return bytes(out)


def cmd_make_pcx(args: argparse.Namespace) -> int:
    try:
        from PIL import Image, ImageOps  # type: ignore
    except ImportError:
        print("[ERROR] Pillow (PIL) is required for 'make-pcx' image resizing/quantization.", file=sys.stderr)
        return 1

    src = Path(args.input)
    dst = Path(args.output)
    if not src.is_file():
        print(f"[ERROR] Input image not found: {src}", file=sys.stderr)
        return 1

    outer_rgb = (255, 255, 255) if args.border == "white" else (221, 221, 221)
    inner_rgb = (167, 170, 167)  # Standard Kingpin voting-thumbnail inner border (#A7AAA7)
    trans_rgb = (255, 0, 255)    # Index 255 = transparent in Kingpin (strictly unused in pixels!)

    im = Image.open(src).convert("RGB")
    # Center-crop/fit cleanly to 188x124 interior (leaving 2px border on all sides -> exact 192x128)
    interior = ImageOps.fit(im, (188, 124), method=Image.Resampling.LANCZOS)
    q = interior.quantize(colors=253, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    raw_pal = q.getpalette() or []
    # Guarantee 253 colors in indices 0..252, outer border in 253, inner border in 254, transparent magenta in 255
    pal = bytearray(768)
    pal[: min(len(raw_pal), 253 * 3)] = bytes(raw_pal[: 253 * 3])
    pal[253 * 3: 254 * 3] = bytes(outer_rgb)
    pal[254 * 3: 255 * 3] = bytes(inner_rgb)
    pal[255 * 3: 256 * 3] = bytes(trans_rgb)

    int_bytes = q.tobytes()
    W, H = 192, 128
    canvas = bytearray(W * H)
    for y in range(H):
        for x in range(W):
            if x == 0 or y == 0 or x == W - 1 or y == H - 1:
                canvas[y * W + x] = 253
            elif x == 1 or y == 1 or x == W - 2 or y == H - 2:
                canvas[y * W + x] = 254
            else:
                v = int_bytes[(y - 2) * 188 + (x - 2)]
                canvas[y * W + x] = min(v, 252)

    if 255 in canvas:
        raise RuntimeError("Internal error: index 255 appeared in output pixels.")

    dst.parent.mkdir(parents=True, exist_ok=True)
    pcx_bytes = _encode_pcx_v5(W, H, bytes(canvas), bytes(pal))
    dst.write_bytes(pcx_bytes)
    print(
        f"[OK] Wrote {dst} ({len(pcx_bytes):,} B) | 192x128 8-bit RLE PCX v5 | "
        f"outer={outer_rgb} inner={inner_rgb} pal[255]={trans_rgb} (0 pixels use index 255)"
    )
    return 0


# ------------------------------------------------------------------------------
# 2. Pure-stdlib .wal_json radiosity bounce-color sidecar generator for TGAs
# ------------------------------------------------------------------------------
def _decode_tga_avg_rgb(path: Path) -> Tuple[int, int, Tuple[int, int, int]]:
    """Decode uncompressed (type 2) or RLE (type 10) 24/32-bit TGA and return (w, h, avg_opaque_rgb)."""
    raw = path.read_bytes()
    if len(raw) < 18:
        raise ValueError("truncated TGA header")
    id_len, cmap_type, img_type = raw[0], raw[1], raw[2]
    w, h = struct.unpack_from("<HH", raw, 12)
    bpp = raw[16]
    if cmap_type != 0 or img_type not in (2, 10) or bpp not in (24, 32):
        raise ValueError(f"unsupported TGA (type={img_type}, bpp={bpp})")
    px_bytes = bpp // 8
    total_px = w * h
    pos = 18 + id_len
    r_sum = g_sum = b_sum = count = 0

    if img_type == 2:
        end = min(len(raw), pos + total_px * px_bytes)
        stride = max(1, total_px // 16384) * px_bytes
        for off in range(pos, end - px_bytes + 1, stride):
            if bpp == 32 and raw[off + 3] < 16:
                continue
            b_sum += raw[off]
            g_sum += raw[off + 1]
            r_sum += raw[off + 2]
            count += 1
    else:
        seen = 0
        while seen < total_px and pos < len(raw):
            hdr = raw[pos]
            pos += 1
            run = (hdr & 0x7F) + 1
            if hdr & 0x80:
                if pos + px_bytes > len(raw):
                    break
                b, g, r = raw[pos], raw[pos + 1], raw[pos + 2]
                a = raw[pos + 3] if bpp == 32 else 255
                pos += px_bytes
                if a >= 16:
                    r_sum += r * run
                    g_sum += g * run
                    b_sum += b * run
                    count += run
                seen += run
            else:
                for _ in range(run):
                    if pos + px_bytes > len(raw):
                        break
                    b, g, r = raw[pos], raw[pos + 1], raw[pos + 2]
                    a = raw[pos + 3] if bpp == 32 else 255
                    pos += px_bytes
                    if a >= 16:
                        r_sum += r
                        g_sum += g
                        b_sum += b
                        count += 1
                    seen += 1

    if count == 0:
        return (w, h, (128, 128, 128))
    # Kingpin world TGAs are darkened ~50%; scale bounce slightly (up to 255) only if requested, default = true pixel avg
    return (w, h, (round(r_sum / count), round(g_sum / count), round(b_sum / count)))


def cmd_make_wal_json(args: argparse.Namespace) -> int:
    root = Path(args.tex_dir)
    if not root.is_dir():
        print(f"[ERROR] Texture directory not found: {root}", file=sys.stderr)
        return 1
    written = skipped = failed = 0
    for tga in sorted(root.rglob("*.tga")):
        wj = tga.with_suffix(".wal_json")
        if wj.exists() and not args.overwrite:
            skipped += 1
            continue
        try:
            w, h, (r, g, b) = _decode_tga_avg_rgb(tga)
            # Optional boost for Kingpin's 50%-darkened world TGAs if requested
            if args.boost != 1.0:
                r = min(255, round(r * args.boost))
                g = min(255, round(g * args.boost))
                b = min(255, round(b * args.boost))
            payload = {"width": w, "height": h, "color": [r, g, b]}
            wj.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
            written += 1
        except Exception as exc:
            print(f"[WARN] Skipped {tga.name}: {exc}")
            failed += 1
    print(f"[OK] .wal_json sidecars: {written} written, {skipped} already existed, {failed} skipped/failed.")
    return 0


# ------------------------------------------------------------------------------
# 3. Community main/txt/<map>.txt README scaffolder from compiled BSP
# ------------------------------------------------------------------------------
def cmd_scaffold_txt(args: argparse.Namespace) -> int:
    bsp_path = Path(args.bsp)
    if not bsp_path.is_file():
        print(f"[ERROR] BSP not found: {bsp_path}", file=sys.stderr)
        return 1
    data = bsp_path.read_bytes()
    magic, ver = struct.unpack_from("<4si", data, 0)
    if magic not in (b"IBSP", b"QBSP") or ver != 38:
        print(f"[ERROR] Not a Kingpin BSP v38 ({magic!r} v{ver}).", file=sys.stderr)
        return 1

    lumps = [struct.unpack_from("<ii", data, 8 + i * 8) for i in range(19)]
    eofs, elen = lumps[0]
    etext = data[eofs: eofs + elen].split(b"\x00", 1)[0].decode("latin1", errors="replace")

    counts: Dict[str, int] = collections.Counter()
    world_msg = ""
    sky = "sr"
    cur: Optional[Dict[str, str]] = None
    for line in etext.splitlines():
        s = line.strip()
        if s == "{":
            cur = {}
        elif s == "}":
            if cur is not None:
                cls = cur.get("classname", "")
                counts[cls] += 1
                if cls == "worldspawn":
                    world_msg = cur.get("message", "")
                    sky = cur.get("sky", "sr")
                cur = None
        elif cur is not None and s.startswith('"'):
            m = re.match(r'^"([^"]+)"\s+"([^"]*)"', s)
            if m:
                cur[m.group(1)] = m.group(2)

    msg_lines = [p.strip() for p in world_msg.replace("\\n", "\n").splitlines() if p.strip()]
    title = args.title or (msg_lines[0] if msg_lines else bsp_path.stem)
    author = args.author or (msg_lines[1] if len(msg_lines) > 1 else "AuthorName")

    modes = []
    if counts["dm_safebag"] >= 2 and counts["dm_cashspawn"] >= 1:
        modes.append("Bagman")
    if counts["info_player_deathmatch"] > 0:
        modes.append("Deathmatch / Team Deathmatch")
    if counts["trigger_bomb"] >= 2 or counts["trigger_vip"] >= 1:
        modes.append("Crash")
    if not modes:
        modes.append("Singleplayer")

    weapons = sorted(f"{k.replace('weapon_', '')} ({v})" for k, v in counts.items() if k.startswith("weapon_"))
    items = sorted(f"{k.replace('item_', '')} ({v})" for k, v in counts.items() if k.startswith("item_") and not k.startswith("item_cash"))

    stem = bsp_path.stem
    bsp_fmt = "Vanilla Kingpin IBSP v38" if magic == b"IBSP" else "KPX Extended QBSP v38"
    out_text = (
        f"================================================================\n"
        f"Title                   : {title}\n"
        f"Filename                : {stem}.bsp\n"
        f"Author                  : {author}\n"
        f"Release Date            : {date.today().isoformat()}\n"
        f"Game Modes              : {', '.join(modes)}\n"
        f"BSP Format              : {bsp_fmt}\n"
        f"Skybox                  : {sky}\n"
        f"================================================================\n\n"
        f"* Description & Inspiration *\n"
        f"<Write a short paragraph on the theme, inspiration, and gameplay flow here.>\n\n"
        f"* Map Features *\n"
        f"- <Feature 1>\n"
        f"- <Feature 2>\n\n"
        f"* Play Information *\n"
        f"DM Spawns               : {counts['info_player_deathmatch']}\n"
        f"Bagman Safes / Cash     : {counts['dm_safebag']} safebags / {counts['dm_cashspawn']} cashspawns\n"
        f"Weapons                 : {', '.join(weapons) or 'None'}\n"
        f"Armor / Health / Items  : {', '.join(items) or 'None'}\n\n"
        f"* Construction *\n"
        f"Editor                  : TrenchBroom\n"
        f"Compilers               : ericw-tools 2.0 (qbsp / vis / light)\n\n"
        f"* Installation *\n"
        f"Extract the zip archive directly into your Kingpin directory so that:\n"
        f"  main/maps/{stem}.bsp\n"
        f"  main/pics/{stem}.pcx\n"
        f"  main/txt/{stem}.txt\n"
        f"land in their respective folders. Load via console: map {stem}\n\n"
        f"* Credits *\n"
        f"- Xatrix Entertainment for Kingpin: Life of Crime.\n"
        f"- The Boiler Room & Kingpin mapping community.\n"
    )
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"[OK] Scaffolded community readme -> {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Kingpin map release prep: PCX thumbnails, .wal_json sidecars, txt readmes.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_pcx = sub.add_parser("make-pcx", help="Generate a 192x128 8-bit RLE PCX v5 voting thumbnail.")
    p_pcx.add_argument("input", help="Source screenshot (.png/.jpg/.tga).")
    p_pcx.add_argument("output", help="Destination .pcx path (e.g. main/pics/<map>.pcx).")
    p_pcx.add_argument("--border", choices=("white", "gray"), default="white", help="Outer 1px border color (default: white).")
    p_pcx.set_defaults(func=cmd_make_pcx)

    p_wj = sub.add_parser("make-wal-json", help="Generate ericw-tools .wal_json bounce-color sidecars for custom TGAs.")
    p_wj.add_argument("tex_dir", help="Directory containing custom .tga textures.")
    p_wj.add_argument("--overwrite", action="store_true", help="Overwrite existing .wal_json files.")
    p_wj.add_argument("--boost", type=float, default=1.0, help="Optional brightness multiplier for bounce RGB (default: 1.0).")
    p_wj.set_defaults(func=cmd_make_wal_json)

    p_txt = sub.add_parser("scaffold-txt", help="Scaffold a community main/txt/<map>.txt readme from a compiled BSP.")
    p_txt.add_argument("bsp", help="Path to compiled .bsp file.")
    p_txt.add_argument("output", help="Output .txt path.")
    p_txt.add_argument("--title", help="Override map title (defaults to worldspawn message line 1).")
    p_txt.add_argument("--author", help="Override author name (defaults to worldspawn message line 2).")
    p_txt.set_defaults(func=cmd_scaffold_txt)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
