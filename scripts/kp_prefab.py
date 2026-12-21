#!/usr/bin/env python3
"""Zero-dependency CLI to inspect and stamp Valve-220 Kingpin prefabs into a .map."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
import re
import sys
from typing import Dict, List, Optional, Tuple


DEFAULT_PREFAB_DIR = Path(__file__).resolve().parent.parent / "prefabs"
DEFAULT_CATALOG_CSV = Path(__file__).resolve().parent.parent / "references" / "prefab_catalog.csv"

RE_KV = re.compile(r'^\s*"([^"]*)"\s+"([^"]*)"\s*(?://.*)?$')
RE_VALVE_PLANE = re.compile(
    r"^\s*\(\s*([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s*\)\s*"
    r"\(\s*([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s*\)\s*"
    r"\(\s*([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s*\)\s*"
    r'(?:"([^"]+)"|(\S+))\s+'
    r"\[\s*([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s*\]\s*"
    r"\[\s*([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)\s*\]\s*"
    r"([-\d.+eE]+)\s+([-\d.+eE]+)\s+([-\d.+eE]+)(.*)$"
)

LINK_KEYS = ("target", "targetname", "team", "killtarget", "target2")


def _fmt(v: float) -> str:
    if abs(v) < 1e-6:
        return "0"
    if abs(v - round(v)) < 1e-4:
        return str(int(round(v)))
    return f"{v:.4f}".rstrip("0").rstrip(".")


def _rot_xy(x: float, y: float, yaw_deg: int) -> Tuple[float, float]:
    y_norm = yaw_deg % 360
    if y_norm == 0:
        return (x, y)
    if y_norm == 90:
        return (-y, x)
    if y_norm == 180:
        return (-x, -y)
    if y_norm == 270:
        return (y, -x)
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    return (x * c - y * s, x * s + y * c)


def parse_map(text: str) -> Tuple[List[str], List[Dict[str, object]]]:
    """Return (header_comments, entities) where each entity has {'kv': [(k,v)...], 'brushes': [[lines]...]}."""
    header: List[str] = []
    entities: List[Dict[str, object]] = []
    cur: Optional[Dict[str, object]] = None
    in_brush = False
    cur_brush: List[str] = []
    seen_ent = False

    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("//"):
            if not seen_ent:
                header.append(s)
            continue
        if cur is None:
            if s == "{":
                seen_ent = True
                cur = {"kv": [], "brushes": []}
            continue
        if not in_brush:
            if s == "{":
                in_brush = True
                cur_brush = []
            elif s == "}":
                entities.append(cur)
                cur = None
            else:
                m = RE_KV.match(s)
                if m:
                    cur["kv"].append((m.group(1), m.group(2)))  # type: ignore[union-attr]
        else:
            if s == "}":
                cur["brushes"].append(cur_brush)  # type: ignore[union-attr]
                in_brush = False
            else:
                cur_brush.append(s)
    return header, entities


def serialize_map(header: List[str], entities: List[Dict[str, object]]) -> str:
    out: List[str] = list(header)
    for ent in entities:
        out.append("{")
        for k, v in ent["kv"]:  # type: ignore[attr-defined]
            out.append(f'"{k}" "{v}"')
        for brush in ent["brushes"]:  # type: ignore[attr-defined]
            out.append("{")
            out.extend(brush)
            out.append("}")
        out.append("}")
    return "\n".join(out) + "\n"


def transform_brush(lines: List[str], dx: float, dy: float, dz: float, yaw: int) -> List[str]:
    out: List[str] = []
    for line in lines:
        m = RE_VALVE_PLANE.match(line)
        if not m:
            out.append(line)
            continue
        pts = [float(m.group(i)) for i in range(1, 10)]
        tpts: List[float] = []
        for i in range(0, 9, 3):
            rx, ry = _rot_xy(pts[i], pts[i + 1], yaw)
            tpts.extend((rx + dx, ry + dy, pts[i + 2] + dz))
        tex = m.group(10) or m.group(11) or ""
        if " " in tex:
            tex_str = f'"{tex}"'
        else:
            tex_str = tex

        ux, uy, uz, uo = float(m.group(12)), float(m.group(13)), float(m.group(14)), float(m.group(15))
        vx, vy, vz, vo = float(m.group(16)), float(m.group(17)), float(m.group(18)), float(m.group(19))
        rot, su, sv = float(m.group(20)), float(m.group(21)), float(m.group(22))
        tail = m.group(23)

        # Rotate texture projection axes around Z by yaw so Valve-220 projection rotates rigidly with geometry
        rux, ruy = _rot_xy(ux, uy, yaw)
        rvx, rvy = _rot_xy(vx, vy, yaw)
        # Re-lock texture offset under translation d = (dx, dy, dz):
        # u_old = (p . u) / su + uo; p_new = R(p) + d, u_new = R(u) => R(p) . R(u) == p . u!
        # Therefore u_new = (p_new . u_new) / su + uo_new = (p . u + d . u_new) / su + uo_new -> uo_new = uo - (d . u_new) / su
        if abs(su) > 1e-8:
            uo -= (dx * rux + dy * ruy + dz * uz) / su
        if abs(sv) > 1e-8:
            vo -= (dx * rvx + dy * rvy + dz * vz) / sv

        out.append(
            f"( {_fmt(tpts[0])} {_fmt(tpts[1])} {_fmt(tpts[2])} ) "
            f"( {_fmt(tpts[3])} {_fmt(tpts[4])} {_fmt(tpts[5])} ) "
            f"( {_fmt(tpts[6])} {_fmt(tpts[7])} {_fmt(tpts[8])} ) "
            f"{tex_str} "
            f"[ {_fmt(rux)} {_fmt(ruy)} {_fmt(uz)} {_fmt(uo)} ] "
            f"[ {_fmt(rvx)} {_fmt(rvy)} {_fmt(vz)} {_fmt(vo)} ] "
            f"{_fmt(rot)} {_fmt(su)} {_fmt(sv)}{tail}"
        )
    return out


def transform_entity(
    ent: Dict[str, object], dx: float, dy: float, dz: float, yaw: int, suffix: str
) -> Dict[str, object]:
    cls = next((v.lower() for k, v in ent["kv"] if k.lower() == "classname"), "")  # type: ignore[attr-defined]
    new_kv: List[Tuple[str, str]] = []
    for k, v in ent["kv"]:  # type: ignore[attr-defined]
        kl = k.lower()
        if kl == "origin":
            parts = v.split()
            if len(parts) == 3:
                ox, oy, oz = float(parts[0]), float(parts[1]), float(parts[2])
                rx, ry = _rot_xy(ox, oy, yaw)
                v = f"{_fmt(rx + dx)} {_fmt(ry + dy)} {_fmt(oz + dz)}"
        elif kl == "angle" and yaw % 360 != 0:
            try:
                ang = float(v)
                if ang >= 0:  # -1 = UP, -2 = DOWN stay unchanged
                    v = _fmt((ang + yaw) % 360)
            except ValueError:
                pass
        elif kl == "angles" and yaw % 360 != 0:
            parts = v.split()
            if len(parts) == 3:
                try:
                    a0, a1, a2 = float(parts[0]), float(parts[1]), float(parts[2])
                    if cls == "props_steam_machine":
                        # props_steam_machine sends s.angles directly as a unit direction vector (X, Y, Z)!
                        rx, ry = _rot_xy(a0, a1, yaw)
                        v = f"{_fmt(rx)} {_fmt(ry)} {_fmt(a2)}"
                    else:
                        v = f"{_fmt(a0)} {_fmt((a1 + yaw) % 360)} {_fmt(a2)}"
                except ValueError:
                    pass
        elif suffix and kl in LINK_KEYS and v:
            v = f"{v}{suffix}"
        new_kv.append((k, v))

    new_brushes = [transform_brush(b, dx, dy, dz, yaw) for b in ent["brushes"]]  # type: ignore[attr-defined]
    return {"kv": new_kv, "brushes": new_brushes}


def _brush_exact_bounds(lines: List[str]) -> Optional[Tuple[List[float], List[float], List[str]]]:
    """Compute exact AABB of a convex brush via 3-plane vertex intersections (falls back to plane points)."""
    planes: List[Tuple[float, float, float, float]] = []
    texs: List[str] = []
    fallback_pts: List[Tuple[float, float, float]] = []
    for line in lines:
        m = RE_VALVE_PLANE.match(line)
        if not m:
            continue
        tex = (m.group(10) or m.group(11) or "").lower()
        texs.append(tex)
        p1 = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
        p2 = (float(m.group(4)), float(m.group(5)), float(m.group(6)))
        p3 = (float(m.group(7)), float(m.group(8)), float(m.group(9)))
        fallback_pts.extend((p1, p2, p3))
        # Quake right-hand rule: (p2-p1) x (p3-p1) points inward; (p3-p1) x (p2-p1) points outward
        v1 = (p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2])
        v2 = (p3[0] - p1[0], p3[1] - p1[1], p3[2] - p1[2])
        nx = v2[1] * v1[2] - v2[2] * v1[1]
        ny = v2[2] * v1[0] - v2[0] * v1[2]
        nz = v2[0] * v1[1] - v2[1] * v1[0]
        nl = math.sqrt(nx * nx + ny * ny + nz * nz)
        if nl < 1e-8:
            continue
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        d = nx * p1[0] + ny * p1[1] + nz * p1[2]
        planes.append((nx, ny, nz, d))

    mn = [math.inf, math.inf, math.inf]
    mx = [-math.inf, -math.inf, -math.inf]
    npl = len(planes)
    verts_found = 0
    if npl >= 4 and npl <= 48:
        for i in range(npl):
            a1, b1, c1, d1 = planes[i]
            for j in range(i + 1, npl):
                a2, b2, c2, d2 = planes[j]
                for k in range(j + 1, npl):
                    a3, b3, c3, d3 = planes[k]
                    det = (
                        a1 * (b2 * c3 - b3 * c2)
                        - b1 * (a2 * c3 - a3 * c2)
                        + c1 * (a2 * b3 - a3 * b2)
                    )
                    if abs(det) < 1e-5:
                        continue
                    vx = (
                        d1 * (b2 * c3 - b3 * c2)
                        - b1 * (d2 * c3 - d3 * c2)
                        + c1 * (d2 * b3 - d3 * b2)
                    ) / det
                    vy = (
                        a1 * (d2 * c3 - d3 * c2)
                        - d1 * (a2 * c3 - a3 * c2)
                        + c1 * (a2 * d3 - a3 * d2)
                    ) / det
                    vz = (
                        a1 * (b2 * d3 - b3 * d2)
                        - b1 * (a2 * d3 - a3 * d2)
                        + d1 * (a2 * b3 - a3 * b2)
                    ) / det
                    ok = True
                    for pa, pb, pc, pd in planes:
                        if pa * vx + pb * vy + pc * vz > pd + 0.05:
                            ok = False
                            break
                    if ok:
                        verts_found += 1
                        if vx < mn[0]:
                            mn[0] = vx
                        if vy < mn[1]:
                            mn[1] = vy
                        if vz < mn[2]:
                            mn[2] = vz
                        if vx > mx[0]:
                            mx[0] = vx
                        if vy > mx[1]:
                            mx[1] = vy
                        if vz > mx[2]:
                            mx[2] = vz

    if verts_found == 0:
        if not fallback_pts:
            return None
        for x, y, z in fallback_pts:
            mn[0], mn[1], mn[2] = min(mn[0], x), min(mn[1], y), min(mn[2], z)
            mx[0], mx[1], mx[2] = max(mx[0], x), max(mx[1], y), max(mx[2], z)
    return (mn, mx, texs)


def _prefab_summary(path: Path) -> Dict[str, object]:
    text = path.read_text(encoding="utf-8", errors="replace")
    header, ents = parse_map(text)
    title = ""
    for h in header:
        if h.lower().startswith("// prefab:"):
            title = h.split(":", 1)[1].strip()
            break
    mn = [math.inf, math.inf, math.inf]
    mx = [-math.inf, -math.inf, -math.inf]
    brushes = 0
    ent_classes: List[str] = []
    has_origin = False
    for ent in ents:
        kv_map = {k.lower(): v for k, v in ent["kv"]}  # type: ignore[attr-defined]
        cls = kv_map.get("classname", "")
        if cls and cls != "worldspawn":
            ent_classes.append(cls)
        if not ent["brushes"] and "origin" in kv_map:  # type: ignore[attr-defined]
            parts = kv_map["origin"].split()
            if len(parts) == 3:
                try:
                    ox, oy, oz = float(parts[0]), float(parts[1]), float(parts[2])
                    mn[0], mn[1], mn[2] = min(mn[0], ox), min(mn[1], oy), min(mn[2], oz)
                    mx[0], mx[1], mx[2] = max(mx[0], ox), max(mx[1], oy), max(mx[2], oz)
                except ValueError:
                    pass
        for b in ent["brushes"]:  # type: ignore[attr-defined]
            brushes += 1
            bb = _brush_exact_bounds(b)
            if bb is None:
                continue
            bmn, bmx, btexs = bb
            if any("origin" in t for t in btexs):
                has_origin = True
            for axis in range(3):
                if bmn[axis] < mn[axis]:
                    mn[axis] = bmn[axis]
                if bmx[axis] > mx[axis]:
                    mx[axis] = bmx[axis]
    if mn[0] == math.inf:
        mn = [0.0, 0.0, 0.0]
        mx = [0.0, 0.0, 0.0]
    span = (round(mx[0] - mn[0]), round(mx[1] - mn[1]), round(mx[2] - mn[2]))
    hay = f"{path.stem} {title}".lower()
    if any(
        w in hay
        for w in (
            "ceiling",
            "pendant",
            "chandelier",
            "hanging",
            "fluorescent",
            "overhead",
            "skylight",
            "truss",
            "rafter",
            "fan_ceil",
            "ceiling_fan",
        )
    ) or (mn[2] < -8.0 and abs(mx[2]) <= 4.0):
        mount = "ceiling"
    elif any(
        w in hay
        for w in (
            "wall",
            "sconce",
            "poster",
            "sign",
            "switch",
            "panel",
            "fuse",
            "meter",
            "clock",
            "mirror",
            "shelf",
            "bookshelf",
            "cabinet",
            "window",
            "door",
            "shutter",
            "awning",
            "ladder",
            "radiator",
            "pipe",
            "vent",
            "exhaust",
            "neon",
            "banner",
            "alarm",
            "payphone",
            "mailbox",
            "tap",
        )
    ):
        mount = "wall"
    elif any(w in hay for w in ("stair", "ramp", "bridge", "catwalk", "scaffold")):
        mount = "structural"
    else:
        mount = "floor"

    if abs(mn[2]) <= 1.0:
        z_anchor = "bottom_at_0"
    elif abs(mx[2]) <= 1.0:
        z_anchor = "top_at_0"
    elif mn[2] < -1.0 and mx[2] > 1.0:
        z_anchor = f"straddles_0 ({mn[2]:.0f}..{mx[2]:.0f})"
    else:
        z_anchor = f"offset ({mn[2]:.0f}..{mx[2]:.0f})"

    return {
        "name": path.stem,
        "title": title or path.stem,
        "brushes": brushes,
        "entities": max(0, len(ents) - 1),
        "ent_classes": sorted(set(ent_classes)),
        "span": span,
        "min": (round(mn[0], 1), round(mn[1], 1), round(mn[2], 1)),
        "max": (round(mx[0], 1), round(mx[1], 1), round(mx[2], 1)),
        "mount": mount,
        "z_anchor": z_anchor,
        "has_origin": has_origin or any(c in ("func_rotating", "func_door_rotating") for c in ent_classes),
    }


def _iter_prefabs(prefab_dir: Path) -> List[Path]:
    return sorted(p for p in prefab_dir.rglob("*.map") if p.is_file())


def _resolve_prefab(name_or_path: str, prefab_dir: Path) -> Path:
    p = Path(name_or_path)
    if p.is_file():
        return p
    norm = name_or_path.replace("\\", "/")
    cand = prefab_dir / (norm if norm.endswith(".map") else f"{norm}.map")
    if cand.is_file():
        return cand
    stem = Path(norm).stem.lower()
    matches = [mp for mp in _iter_prefabs(prefab_dir) if mp.stem.lower() == stem]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        rels = ", ".join(m.relative_to(prefab_dir).as_posix() for m in matches)
        raise FileNotFoundError(f"Ambiguous prefab '{name_or_path}'; matches: {rels}")
    raise FileNotFoundError(f"Prefab '{name_or_path}' not found in {prefab_dir}")


def cmd_list(args: argparse.Namespace) -> int:
    pdir = Path(args.prefab_dir)
    if not pdir.is_dir():
        print(f"[ERROR] Prefab directory not found: {pdir}", file=sys.stderr)
        return 1
    cat_filter = (args.category or "").strip().lower()
    q_filter = (args.query or "").strip().lower()
    maps = _iter_prefabs(pdir)
    grouped: Dict[str, List[Tuple[str, Dict[str, object]]]] = {}
    total = 0
    for mp in maps:
        rel = mp.relative_to(pdir)
        cat = rel.parent.as_posix() if rel.parent != Path(".") else "(root)"
        if cat_filter and cat.lower() != cat_filter:
            continue
        info = _prefab_summary(mp)
        hay = f"{cat}/{info['name']} {info['title']}".lower()
        if q_filter and q_filter not in hay:
            continue
        grouped.setdefault(cat, []).append((rel.with_suffix("").as_posix(), info))
        total += 1
    print(f"Kingpin Prefabs ({total} matched in {pdir}):")
    for cat in sorted(grouped):
        print(f"\n[{cat}] ({len(grouped[cat])})")
        for rel_name, info in grouped[cat]:
            sx, sy, sz = info["span"]  # type: ignore[misc]
            print(
                f"  {info['name']:30s}  {sx:3d}x{sy:3d}x{sz:<3d}u  "
                f"{info['brushes']:2d}b/{info['entities']:2d}e  {info['title']}"
            )
    return 0


def cmd_stamp(args: argparse.Namespace) -> int:
    pdir = Path(args.prefab_dir)
    prefab_path = _resolve_prefab(args.prefab, pdir)
    target_path = Path(args.into)
    if not target_path.is_file():
        print(f"[ERROR] Target map not found: {target_path}", file=sys.stderr)
        return 1
    out_path = Path(args.out) if args.out else target_path

    dx, dy, dz = args.at
    yaw = args.yaw % 360
    suffix = args.suffix or ""

    _, p_ents = parse_map(prefab_path.read_text(encoding="utf-8", errors="replace"))
    t_hdr, t_ents = parse_map(target_path.read_text(encoding="utf-8", errors="replace"))
    if not t_ents:
        print(f"[ERROR] Target map has no worldspawn entity: {target_path}", file=sys.stderr)
        return 1

    added_world = 0
    added_ents = 0
    for ent in p_ents:
        kv_dict = {k.lower(): v for k, v in ent["kv"]}  # type: ignore[attr-defined]
        if kv_dict.get("classname") == "worldspawn":
            for b in ent["brushes"]:  # type: ignore[attr-defined]
                t_ents[0]["brushes"].append(transform_brush(b, dx, dy, dz, yaw))  # type: ignore[union-attr]
                added_world += 1
        else:
            t_ents.append(transform_entity(ent, dx, dy, dz, yaw, suffix))
            added_ents += 1

    out_path.write_text(serialize_map(t_hdr, t_ents), encoding="utf-8", newline="\n")
    print(
        f"[OK] Stamped '{prefab_path.stem}' at ({_fmt(dx)}, {_fmt(dy)}, {_fmt(dz)}) yaw={yaw}"
        f"{f' suffix={suffix!r}' if suffix else ''} -> {out_path} "
        f"(+{added_world} world brushes, +{added_ents} entities)"
    )
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    pdir = Path(args.prefab_dir)
    prefab_path = _resolve_prefab(args.prefab, pdir)
    info = _prefab_summary(prefab_path)
    mn = info["min"]  # type: ignore[assignment]
    mx = info["max"]  # type: ignore[assignment]
    sx, sy, sz = info["span"]  # type: ignore[misc]
    rel = prefab_path.relative_to(pdir) if prefab_path.is_relative_to(pdir) else prefab_path
    print(f"Prefab:     {info['name']} ({rel.as_posix()})")
    print(f"Title:      {info['title']}")
    print(f"Mount:      {info['mount']}  |  Z anchor: {info['z_anchor']}")
    print(f"Local BBox: X[{mn[0]}..{mx[0]}]  Y[{mn[1]}..{mx[1]}]  Z[{mn[2]}..{mx[2]}]")
    print(f"Dimensions: {sx} x {sy} x {sz} u  ({info['brushes']} brushes, {info['entities']} non-world entities)")
    ecls = info["ent_classes"]  # type: ignore[assignment]
    print(f"Entities:   {', '.join(ecls) if ecls else 'worldspawn_only'}  |  origin_pivot={info['has_origin']}")
    print(f"Placement:  To place bottom flush at floor Z_f, set stamp Z = Z_f - ({mn[2]}).")
    print(f"            To place top flush at ceiling Z_c, set stamp Z = Z_c - ({mx[2]}).")
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    pdir = Path(args.prefab_dir)
    if not pdir.is_dir():
        print(f"[ERROR] Prefab directory not found: {pdir}", file=sys.stderr)
        return 1
    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "category",
        "name",
        "title",
        "mount",
        "z_anchor",
        "min_x",
        "max_x",
        "min_y",
        "max_y",
        "min_z",
        "max_z",
        "span_x",
        "span_y",
        "span_z",
        "brushes",
        "entities",
        "has_origin_pivot",
    ]
    rows = []
    for mp in _iter_prefabs(pdir):
        rel = mp.relative_to(pdir)
        cat = rel.parent.as_posix() if rel.parent != Path(".") else "(root)"
        info = _prefab_summary(mp)
        mn = info["min"]  # type: ignore[assignment]
        mx = info["max"]  # type: ignore[assignment]
        sx, sy, sz = info["span"]  # type: ignore[misc]
        ecls = info["ent_classes"]  # type: ignore[assignment]
        rows.append(
            {
                "category": cat,
                "name": info["name"],
                "title": info["title"],
                "mount": info["mount"],
                "z_anchor": info["z_anchor"],
                "min_x": mn[0],
                "max_x": mx[0],
                "min_y": mn[1],
                "max_y": mx[1],
                "min_z": mn[2],
                "max_z": mx[2],
                "span_x": sx,
                "span_y": sy,
                "span_z": sz,
                "brushes": info["brushes"],
                "entities": ";".join(ecls) if ecls else "worldspawn_only",
                "has_origin_pivot": "yes" if info["has_origin"] else "no",
            }
        )
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] Wrote {len(rows)} prefab bounding-box & anchor entries -> {out_csv}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Inspect and stamp portable Kingpin Valve-220 prefabs.")
    p.add_argument("--prefab-dir", default=str(DEFAULT_PREFAB_DIR), help="Directory containing prefab .map files.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List available prefabs grouped by category with dimensions and counts.")
    p_list.add_argument("--category", "-c", default="", help="Filter by subfolder category (e.g. warehouse, urban, interiors).")
    p_list.add_argument("--query", "-q", default="", help="Case-insensitive substring search across names and titles.")
    p_list.set_defaults(func=cmd_list)

    p_insp = sub.add_parser("inspect", help="Show exact local bounding box, anchor offsets, and entity breakdown for one prefab.")
    p_insp.add_argument("prefab", help="Prefab name (e.g. kp_urb_dumpster_sr1) or path to a .map file.")
    p_insp.set_defaults(func=cmd_inspect)

    p_cat = sub.add_parser("catalog", help="Generate CSV anchor & bounding-box catalog for all prefabs.")
    p_cat.add_argument("--out", default=str(DEFAULT_CATALOG_CSV), help="Output CSV path.")
    p_cat.set_defaults(func=cmd_catalog)

    p_stamp = sub.add_parser("stamp", help="Stamp a prefab into a target Valve-220 .map file.")
    p_stamp.add_argument("prefab", help="Prefab name (e.g. kp_burn_barrel) or path to a .map file.")
    p_stamp.add_argument("--into", required=True, help="Target .map file to stamp into.")
    p_stamp.add_argument("--at", nargs=3, type=float, metavar=("X", "Y", "Z"), required=True, help="World placement origin.")
    p_stamp.add_argument("--yaw", type=int, default=0, choices=(0, 90, 180, 270), help="Counter-clockwise Z rotation in degrees.")
    p_stamp.add_argument("--suffix", default="", help="Optional suffix appended to target/targetname/team keys to avoid collisions.")
    p_stamp.add_argument("--out", help="Output .map path (defaults to updating --into in place).")
    p_stamp.set_defaults(func=cmd_stamp)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
