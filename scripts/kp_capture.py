#!/usr/bin/env python3
"""Config-safe live screenshot harness for Kingpin / KPX maps (converts TGA captures to PNG)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from typing import Dict, List, Optional, Set, Tuple


BACKUP_NAMES = ("kpx_config.cfg", "kpx_config.cfg.bak", "config.cfg", "kpx_mapplays.dat", "qconsole.log")


def _patch_bsp_spawn(
    src_bsp: Path,
    dst_bsp: Path,
    origin: str,
    angle: str,
    deathmatch: int,
) -> None:
    """Copy BSP and patch LUMP_ENTITIES in pure Python (no external bsputil needed)."""
    raw = bytearray(src_bsp.read_bytes())
    magic, ver = struct.unpack_from("<4si", raw, 0)
    if magic not in (b"IBSP", b"QBSP") or ver != 38:
        raise ValueError(f"Unsupported BSP format in {src_bsp}: {magic!r} v{ver}")
    eofs, elen = struct.unpack_from("<ii", raw, 8)
    ent_text = raw[eofs: eofs + elen].split(b"\x00", 1)[0].decode("latin1", errors="replace")

    if deathmatch == 0:
        pat = re.compile(r'\{\s*"classname"\s+"info_player_start"[^}]*\}', re.S)
        repl = f'{{\n"classname" "info_player_start"\n"origin" "{origin}"\n"angle" "{angle}"\n}}'
        new_text, n = pat.subn(repl, ent_text, count=1)
        if n == 0:
            new_text = ent_text.rstrip() + "\n" + repl + "\n"
    else:
        pat = re.compile(r'\{\s*"classname"\s+"info_player_deathmatch"[^}]*\}', re.S)
        repl = f'{{\n"classname" "info_player_deathmatch"\n"style" "1"\n"origin" "{origin}"\n"angle" "{angle}"\n}}'
        new_text, n = pat.subn(repl, ent_text)
        if n == 0:
            new_text = ent_text.rstrip() + "\n" + repl + "\n"

    new_bytes = new_text.encode("latin1", errors="replace") + b"\x00"
    # Pad to 4-byte boundary and append at end of file; point LUMP_ENTITIES header to it
    while len(raw) % 4 != 0:
        raw.append(0)
    new_ofs = len(raw)
    raw.extend(new_bytes)
    while len(raw) % 4 != 0:
        raw.append(0)
    struct.pack_into("<ii", raw, 8, new_ofs, len(new_bytes))
    dst_bsp.write_bytes(bytes(raw))


def _convert_tga_to_png(tga_path: Path, png_path: Path) -> bool:
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return False
    im = Image.open(tga_path)
    im.save(png_path, format="PNG")
    return True


def _pitch_cmds(pitch: Optional[str]) -> List[str]:
    if not pitch:
        return ["centerview", "w5"]
    p = pitch.strip().lower()
    if p == "lookup_slight":
        return ["centerview", "w5", "+lookup", "w8", "-lookup", "w5"]
    if p == "lookup":
        return ["centerview", "w5", "+lookup", "w15", "-lookup", "w5"]
    if p == "lookup_high":
        return ["centerview", "w5", "+lookup", "w30", "-lookup", "w5"]
    if p == "lookdown_slight":
        return ["centerview", "w5", "+lookdown", "w8", "-lookdown", "w5"]
    if p == "lookdown":
        return ["centerview", "w5", "+lookdown", "w15", "-lookdown", "w5"]
    if p == "lookdown_deep":
        return ["centerview", "w5", "+lookdown", "w30", "-lookdown", "w5"]
    return ["centerview", "w5"]


def run_capture(args: argparse.Namespace) -> int:
    exe = Path(args.exe).resolve()
    gamedir = Path(args.gamedir).resolve()
    bsp_src = Path(args.bsp).resolve()
    shots_file = Path(args.shots).resolve()
    out_dir = Path(args.out).resolve()

    if not exe.is_file():
        print(f"[ERROR] Engine executable not found: {exe}", file=sys.stderr)
        return 1
    if not gamedir.is_dir():
        print(f"[ERROR] Game directory not found: {gamedir}", file=sys.stderr)
        return 1
    if not bsp_src.is_file():
        print(f"[ERROR] Source BSP not found: {bsp_src}", file=sys.stderr)
        return 1
    if not shots_file.is_file():
        print(f"[ERROR] Shots JSON not found: {shots_file}", file=sys.stderr)
        return 1

    shots = json.loads(shots_file.read_text(encoding="utf-8"))
    if not isinstance(shots, list) or not shots:
        print("[ERROR] Shots JSON must be a non-empty list of shot objects.", file=sys.stderr)
        return 1

    maps_dir = gamedir / "maps"
    scrn_dir = gamedir / "scrnshot"
    demos_dir = gamedir / "demos"
    maps_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Build temporary cfg commands
    cfg_name = "_kpcap_run.cfg"
    cfg_path = gamedir / cfg_name
    settle_blocks = max(1, int(args.settle_blocks))

    cfg_lines = [
        "set vid_fullscreen 0",
        "set s_volume 0",
        "set gl_swapinterval 1",
        "set cl_maxfps 60",
        "set cl_pitchspeed 80",
        "set cheats 1",
        "set crosshair 0",
        "set cl_gun 0",
        "set scr_hud 0",
        "set cl_hud 0",
        'alias w5 "wait;wait;wait;wait;wait"',
        'alias w8 "wait;wait;wait;wait;wait;wait;wait;wait"',
        'alias w15 "w5;w5;w5"',
        'alias w30 "w15;w15"',
        'alias w60 "w30;w30"',
        'alias w180 "w60;w60;w60"',
    ]

    temp_bsps: List[Tuple[str, Path, Dict[str, object]]] = []
    for idx, shot in enumerate(shots):
        name = re.sub(r"[^a-z0-9_]", "_", str(shot.get("name", f"shot_{idx:02d}")).lower())
        tmp_map = f"_kpcap_{idx:02d}_{name}"[:28]
        tmp_bsp = maps_dir / f"{tmp_map}.bsp"
        temp_bsps.append((tmp_map, tmp_bsp, shot))
        dm = int(shot.get("deathmatch", args.deathmatch))
        tp = int(shot.get("teamplay", args.teamplay))
        cfg_lines += [f"set deathmatch {dm}", f"set teamplay {tp}", f"map {tmp_map}"]
        # Run noclip / pre_cmds immediately after map load (before settle waits) so elevated cameras stay fixed!
        if args.noclip or shot.get("noclip"):
            cfg_lines += ["w5", "noclip"]
        for pcmd in shot.get("pre_cmds", []):
            cfg_lines += ["w15", str(pcmd)]
        # Wait for level & particle systems (steam/smoke/fire) to settle
        cfg_lines += ["w180"] * settle_blocks
        cfg_lines += _pitch_cmds(shot.get("pitch"))
        cfg_lines += [f"echo KPCAP_{name}", "screenshot", "w15"]
    cfg_lines += ["w5", "quit"]

    if args.dry_run:
        print(f"[DRY-RUN] Would capture {len(shots)} shot(s) via {exe.name} in {gamedir}:")
        for tmp_map, _, shot in temp_bsps:
            print(f"  {shot.get('name')} -> {tmp_map}.bsp @ origin=({shot.get('origin')}) angle={shot.get('angle')} pitch={shot.get('pitch')}")
        print("\nGenerated cfg preview:\n" + "\n".join(cfg_lines[:24]) + "\n  ...")
        return 0

    bak_dir = Path(tempfile.mkdtemp(prefix="kpcap_bak_"))
    before_scrn: Set[Path] = set(scrn_dir.glob("*")) if scrn_dir.is_dir() else set()
    before_demos: Set[Path] = set(demos_dir.glob("*")) if demos_dir.is_dir() else set()

    # Back up user configs BEFORE touching anything
    for bname in BACKUP_NAMES:
        bp = gamedir / bname
        if bp.is_file():
            shutil.copy2(bp, bak_dir / bname)

    try:
        for _, tmp_bsp, shot in temp_bsps:
            dm = int(shot.get("deathmatch", args.deathmatch))
            _patch_bsp_spawn(
                bsp_src,
                tmp_bsp,
                str(shot["origin"]),
                str(shot.get("angle", 0)),
                dm,
            )
        cfg_path.write_text("\n".join(cfg_lines) + "\n", encoding="utf-8", newline="\n")

        cmd = [str(exe), "+set", "vid_fullscreen", "0", "+set", "s_initsound", "0", "+set", "s_volume", "0", "+exec", cfg_name]
        popen_kwargs: Dict[str, object] = {"cwd": str(exe.parent)}
        if sys.platform == "win32":
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 4  # SW_SHOWNOACTIVATE — avoid stealing foreground focus
            popen_kwargs["startupinfo"] = si
        proc = subprocess.Popen(cmd, **popen_kwargs)
        try:
            proc.wait(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            proc.terminate()
            time.sleep(1.0)
            proc.kill()
            print(f"[WARN] {exe.name} timed out after {args.timeout}s and was terminated.", file=sys.stderr)

        after_scrn = set(scrn_dir.glob("*")) if scrn_dir.is_dir() else set()
        new_shots = sorted(after_scrn - before_scrn, key=lambda p: p.stat().st_mtime)
        print(f"[OK] Captured {len(new_shots)}/{len(shots)} screenshot(s) from {exe.name}:")
        for i, sp in enumerate(new_shots):
            lbl = str(shots[i].get("name", f"shot_{i:02d}")) if i < len(shots) else f"extra_{i:02d}"
            png_dst = out_dir / f"{lbl}.png"
            if sp.suffix.lower() == ".tga" and not args.keep_tga:
                if _convert_tga_to_png(sp, png_dst):
                    sp.unlink(missing_ok=True)
                    print(f"  {png_dst.name} (converted from TGA)")
                    continue
            raw_dst = out_dir / f"{lbl}{sp.suffix.lower()}"
            shutil.move(str(sp), str(raw_dst))
            print(f"  {raw_dst.name}")
        return 0 if len(new_shots) == len(shots) else 1
    finally:
        # Remove every temporary BSP and CFG
        for _, tmp_bsp, _ in temp_bsps:
            tmp_bsp.unlink(missing_ok=True)
        cfg_path.unlink(missing_ok=True)
        # Remove any new auto-recorded demos created during capture
        if demos_dir.is_dir():
            for d in set(demos_dir.glob("*")) - before_demos:
                d.unlink(missing_ok=True)
        # Restore user configs byte-for-byte
        for bname in BACKUP_NAMES:
            orig = gamedir / bname
            bak = bak_dir / bname
            if bak.is_file():
                shutil.copy2(bak, orig)
            elif orig.is_file():
                orig.unlink(missing_ok=True)
        shutil.rmtree(bak_dir, ignore_errors=True)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Config-safe live Kingpin/KPX screenshot runner with automatic TGA->PNG conversion."
    )
    p.add_argument("--exe", required=True, help="Path to kingpin_kpx.exe or kingpin.exe.")
    p.add_argument("--gamedir", required=True, help="Path to Kingpin main/ directory.")
    p.add_argument("--bsp", required=True, help="Path to compiled .bsp to photograph.")
    p.add_argument("--shots", required=True, help="JSON list of {name, origin, angle, pitch?, deathmatch?, teamplay?}.")
    p.add_argument("--out", required=True, help="Output directory for captured PNG screenshots.")
    p.add_argument("--deathmatch", type=int, default=0, help="Default deathmatch value (0=SP clean HUD, 1=DM).")
    p.add_argument("--teamplay", type=int, default=0, help="Default teamplay value (0 avoids Bagman spectator overlay).")
    p.add_argument("--settle-blocks", type=int, default=4, help="Wait blocks (180 frames each) per shot for particle bloom (default: 4).")
    p.add_argument("--noclip", action="store_true", help="Enable noclip on each shot (useful for floating/elevated cameras).")
    p.add_argument("--keep-tga", action="store_true", help="Keep raw .tga instead of converting to .png.")
    p.add_argument("--timeout", type=int, default=120, help="Max seconds to wait for capture batch (default: 120).")
    p.add_argument("--dry-run", action="store_true", help="Validate inputs and print planned batch without launching the engine.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run_capture(args)


if __name__ == "__main__":
    raise SystemExit(main())
