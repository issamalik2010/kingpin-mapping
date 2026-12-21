#!/usr/bin/env python3
"""Zero-dependency Kingpin stock/custom asset browser and BSP dependency auditor."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import struct
import sys
import wave
from typing import Dict, List, Optional, Set, Tuple


SKY_SUFFIXES = ("rt", "bk", "lf", "ft", "up", "dn", "winrefl")
STOCK_SKIES = {"sr", "pv", "st", "ty", "rc", "cp", "hl", "bar"}
COMPILER_TEX = {"skip", "hint", "hintskip", "origin", "clip", "trigger"}


def _read_pak_index(gamedir: Path) -> Dict[str, Tuple[Path, int, int]]:
    """Index entries across pak0.pak .. pak9.pak inside gamedir."""
    idx: Dict[str, Tuple[Path, int, int]] = {}
    for pak in sorted(gamedir.glob("pak*.pak")):
        try:
            with pak.open("rb") as f:
                ident, dirofs, dirlen = struct.unpack("<4sii", f.read(12))
                if ident != b"PACK":
                    continue
                f.seek(dirofs)
                for _ in range(dirlen // 64):
                    raw_name, ofs, length = struct.unpack("<56sii", f.read(64))
                    name = raw_name.split(b"\x00", 1)[0].decode("latin1", errors="replace").lower().replace("\\", "/")
                    idx[name] = (pak, ofs, length)
        except OSError:
            continue
    return idx


def _tga_info(hdr: bytes) -> Tuple[int, int, int]:
    if len(hdr) < 18:
        return (0, 0, 0)
    w, h = struct.unpack_from("<HH", hdr, 12)
    return (w, h, hdr[16])


def _wal_info(hdr: bytes) -> Tuple[int, int]:
    if len(hdr) < 40:
        return (0, 0)
    return struct.unpack_from("<II", hdr, 32)


def cmd_textures(args: argparse.Namespace) -> int:
    gamedir = Path(args.gamedir)
    tex_dir = gamedir / "textures"
    q = (args.query or "").lower()
    rows: List[Tuple[str, str, int, int, int, str]] = []

    seen: Set[str] = set()
    if tex_dir.is_dir():
        for p in sorted(tex_dir.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in (".tga", ".wal"):
                continue
            rel = p.relative_to(tex_dir).with_suffix("").as_posix().lower()
            if rel in seen:
                continue
            if q and q not in rel:
                continue
            hdr = p.read_bytes()[:40]
            if p.suffix.lower() == ".tga":
                w, h, bpp = _tga_info(hdr)
                if args.alpha_only and bpp != 32:
                    continue
                meta = "wal" if p.with_suffix(".wal").is_file() else ("wal_json" if p.with_suffix(".wal_json").is_file() else "-")
                rows.append((rel, "TGA", w, h, bpp, meta))
            else:
                if args.alpha_only:
                    continue
                w, h = _wal_info(hdr)
                rows.append((rel, "WAL", w, h, 8, "wal"))
            seen.add(rel)

    pak_idx = _read_pak_index(gamedir)
    for name, (pak, ofs, length) in sorted(pak_idx.items()):
        if not name.startswith("textures/") or not name.endswith((".tga", ".wal")):
            continue
        rel = name[len("textures/"):].rsplit(".", 1)[0]
        if rel in seen or (q and q not in rel):
            continue
        with pak.open("rb") as f:
            f.seek(ofs)
            hdr = f.read(min(40, length))
        if name.endswith(".tga"):
            w, h, bpp = _tga_info(hdr)
            if args.alpha_only and bpp != 32:
                continue
            rows.append((rel, "PAK:TGA", w, h, bpp, "pak"))
        else:
            if args.alpha_only:
                continue
            w, h = _wal_info(hdr)
            rows.append((rel, "PAK:WAL", w, h, 8, "pak"))
        seen.add(rel)

    print(f"Matched {len(rows)} texture(s) in {gamedir} (showing up to {args.limit}):")
    for rel, kind, w, h, bpp, meta in rows[: args.limit]:
        print(f"  {rel:34s}  {kind:7s}  {w:4d}x{h:<4d}  {bpp:2d}bpp  meta={meta}")
    return 0


def _classify_wav(path: Path) -> Tuple[str, float, int]:
    sz = path.stat().st_size
    if sz <= 200:
        return ("BROKEN(0B)", 0.0, 0)
    try:
        with wave.open(str(path), "rb") as w:
            nch, sw, fr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            if nf == 0 or fr == 0:
                return ("BROKEN(0B)", 0.0, fr)
            dur = nf / float(fr)
            raw = w.readframes(nf)
        vals = struct.unpack(f"<{nf * nch}h", raw) if sw == 2 else [(b - 128) * 256 for b in raw]
        wlen = max(1, min(len(vals) // 6, int(fr * 0.1 * nch)))
        rms = lambda seq: (sum(x * x for x in seq) / max(1, len(seq))) ** 0.5
        r_start = rms(vals[:wlen])
        r_mid = rms(vals[len(vals) // 3: 2 * len(vals) // 3])
        r_end = rms(vals[-wlen:])
        is_loop = (r_mid > 50) and (r_start > r_mid * 0.35) and (r_end > r_mid * 0.35)
        return ("LOOP" if is_loop else "ONESHOT", dur, fr)
    except Exception:
        return ("UNREADABLE", 0.0, 0)


def cmd_sounds(args: argparse.Namespace) -> int:
    gamedir = Path(args.gamedir)
    snd_dir = gamedir / "sound" / args.subdir
    if not snd_dir.is_dir():
        print(f"[ERROR] Sound directory not found: {snd_dir}", file=sys.stderr)
        return 1
    q = (args.query or "").lower()
    rows = []
    for p in sorted(snd_dir.rglob("*.wav")):
        rel = p.relative_to(gamedir / "sound").with_suffix("").as_posix().lower()
        if q and q not in rel:
            continue
        kind, dur, fr = _classify_wav(p)
        if args.loops_only and kind != "LOOP":
            continue
        if args.oneshots_only and kind != "ONESHOT":
            continue
        rows.append((rel, kind, dur, fr))
    print(f"Matched {len(rows)} WAV(s) in {snd_dir} (showing up to {args.limit}):")
    for rel, kind, dur, fr in rows[: args.limit]:
        print(f"  {rel:34s}  {kind:10s}  {dur:5.2f}s  {fr}Hz")
    return 0


def _exists_in_dir_or_pak(rel: str, root: Path, pak_idx: Dict[str, Tuple[Path, int, int]]) -> bool:
    rel_l = rel.lower().replace("\\", "/")
    return (root / rel_l).is_file() or (rel_l in pak_idx)


def cmd_audit_bsp(args: argparse.Namespace) -> int:
    bsp_path = Path(args.bsp)
    if not bsp_path.is_file():
        print(f"[ERROR] BSP not found: {bsp_path}", file=sys.stderr)
        return 1
    gamedir = Path(args.gamedir) if args.gamedir else (bsp_path.parent.parent if bsp_path.parent.name.lower() == "maps" else None)
    stock_dir = Path(args.stock_dir) if args.stock_dir else None

    stock_pak = _read_pak_index(stock_dir) if (stock_dir and stock_dir.is_dir()) else {}
    game_pak = _read_pak_index(gamedir) if (gamedir and gamedir.is_dir()) else {}

    data = bsp_path.read_bytes()
    magic, ver = struct.unpack_from("<4si", data, 0)
    if magic not in (b"IBSP", b"QBSP") or ver != 38:
        print(f"[ERROR] Not a Kingpin BSP v38 ({magic!r} v{ver}).", file=sys.stderr)
        return 1
    lumps = [struct.unpack_from("<ii", data, 8 + i * 8) for i in range(19)]

    # 1. Texinfo textures
    tofs, tlen = lumps[5]
    textures: Set[str] = set()
    for i in range(0, tlen, 76):
        tn = data[tofs + i + 40: tofs + i + 72].split(b"\x00", 1)[0].decode("latin1").lower().replace("\\", "/")
        if tn and not tn.startswith("common/0_") and tn not in COMPILER_TEX:
            textures.add(tn)

    # 2. Entities: sky, noise (sounds), model (custom models)
    eofs, elen = lumps[0]
    etext = data[eofs: eofs + elen].split(b"\x00", 1)[0].decode("latin1", errors="replace")
    sky = "sr"
    sounds: Set[str] = set()
    models: Set[str] = set()
    cur: Optional[Dict[str, str]] = None
    for line in etext.splitlines():
        s = line.strip()
        if s == "{":
            cur = {}
        elif s == "}":
            if cur is not None:
                if cur.get("classname") == "worldspawn" and cur.get("sky"):
                    sky = cur["sky"].strip().lower()
                if cur.get("noise"):
                    n = cur["noise"].strip().lower().replace("\\", "/")
                    if not n.endswith(".wav"):
                        n += ".wav"
                    sounds.add(f"sound/{n}")
                if cur.get("model") and not cur["model"].startswith("*"):
                    models.add(cur["model"].strip().lower().replace("\\", "/"))
                cur = None
        elif cur is not None and s.startswith('"'):
            m = re.match(r'^"([^"]+)"\s+"([^"]*)"', s)
            if m:
                cur[m.group(1)] = m.group(2)

    refs: List[Tuple[str, str]] = []
    for t in sorted(textures):
        refs.append(("TEX", f"textures/{t}.tga"))
    for s in sorted(sounds):
        refs.append(("SND", s))
    for md in sorted(models):
        refs.append(("MDL", md))
    if sky not in STOCK_SKIES:
        for suf in SKY_SUFFIXES:
            refs.append(("SKY", f"env/{sky}{suf}.tga"))

    stock_list, custom_ok, custom_missing = [], [], []
    for kind, rel in refs:
        is_stock = bool(stock_dir and _exists_in_dir_or_pak(rel, stock_dir, stock_pak))
        if not is_stock and kind == "TEX" and stock_dir:
            is_stock = _exists_in_dir_or_pak(rel[:-4] + ".wal", stock_dir, stock_pak)
        if is_stock:
            stock_list.append((kind, rel))
            continue
        found = bool(gamedir and _exists_in_dir_or_pak(rel, gamedir, game_pak))
        if not found and kind == "TEX" and gamedir:
            found = _exists_in_dir_or_pak(rel[:-4] + ".wal", gamedir, game_pak)
        if found:
            custom_ok.append((kind, rel))
        else:
            custom_missing.append((kind, rel))

    print(f"BSP Asset Audit: {bsp_path.name} (sky={sky})")
    print(f"  Stock assets   : {len(stock_list)}")
    print(f"  Custom (found) : {len(custom_ok)}")
    print(f"  Missing/unres. : {len(custom_missing)}")
    if custom_ok:
        print("\nCustom assets to package:")
        for kind, rel in custom_ok:
            print(f"  [{kind}] {rel}")
    if custom_missing:
        print("\nMissing / unresolved assets:")
        for kind, rel in custom_missing:
            print(f"  [{kind}] {rel}")
    return 1 if custom_missing and gamedir else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Search Kingpin stock assets and audit BSP asset dependencies.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pt = sub.add_parser("textures", help="Search textures inside a Kingpin main/ directory (loose + pak).")
    pt.add_argument("gamedir", help="Path to Kingpin main/ directory.")
    pt.add_argument("--query", "-q", default="", help="Case-insensitive substring filter.")
    pt.add_argument("--alpha-only", action="store_true", help="Only show 32-bit RGBA alpha TGAs.")
    pt.add_argument("--limit", type=int, default=40, help="Max results to print (default: 40).")
    pt.set_defaults(func=cmd_textures)

    ps = sub.add_parser("sounds", help="Inspect WAV sounds and classify seamless loops vs one-shots vs broken 0B WAVs.")
    ps.add_argument("gamedir", help="Path to Kingpin main/ directory.")
    ps.add_argument("--subdir", default="world", help="Subfolder under sound/ (default: world).")
    ps.add_argument("--query", "-q", default="", help="Case-insensitive substring filter.")
    ps.add_argument("--loops-only", action="store_true", help="Only show seamless loops.")
    ps.add_argument("--oneshots-only", action="store_true", help="Only show one-shot bursts.")
    ps.add_argument("--limit", type=int, default=60, help="Max results to print (default: 60).")
    ps.set_defaults(func=cmd_sounds)

    pa = sub.add_parser("audit-bsp", help="Classify every asset referenced by a BSP as stock vs custom vs missing.")
    pa.add_argument("bsp", help="Path to compiled .bsp file.")
    pa.add_argument("--gamedir", help="Active Kingpin main/ directory (defaults to bsp's parent main/).")
    pa.add_argument("--stock-dir", help="Optional clean stock Kingpin main/ directory to filter out stock assets.")
    pa.set_defaults(func=cmd_audit_bsp)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
