"""Write the study export of one stored design study, read with that study's own code (ADR 0036).

Run from the repository root, one process per study so that no two engines meet:

    .venv/bin/python projects/my-house/design/replay/export_study.py <study-folder> <out.json>
        [--option N] [--mapping rooms.yaml] [--id c11] [--revises c10]

The study's rooms and outdoor surfaces are taken as they are drawn. Nothing is judged here:
`house-ai study check` reads the file this writes. A new study can use this script as it is,
as long as its `design.py` or `options.py` builds the same kind of `Option`.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

ROOM_KINDS = {"hall": "circulation", "stair": "circulation", "lift": "circulation",
              "core": "circulation", "riser": "shaft"}  # every other kind is a room
OUTDOOR_KINDS = {"terrace": "terrace", "deck": "terrace", "pergola": "terrace",
                 "court": "paved", "paved": "paved", "landing": "paved", "stair": "stair",
                 "lawn": "lawn", "bank": "planted", "path": "planted", "green": "green_roof"}


def ring(coords) -> list[list[float]]:
    pts = [[round(x, 3), round(y, 3)] for x, y in coords]
    return pts[:-1] if pts[0] == pts[-1] else pts


def polygon(geom) -> dict:
    return {"outer": ring(geom.exterior.coords), "holes": [ring(i.coords) for i in geom.interiors]}


def parts(geom) -> list:
    """The polygons of a geometry, ignoring slivers."""
    geoms = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    return [g for g in geoms if g.geom_type == "Polygon" and g.area > 0.01]


def load_option(study: Path, index: int):
    sys.path.insert(0, str(study))
    if (study / "options.py").exists():
        from options import OPTIONS

        return OPTIONS[index]()
    import design

    return design.option() if hasattr(design, "option") else design.build()


def reported(study: Path, code: str) -> list[dict]:
    """Numbers from the study's own stored checks.json: its author's, not the judge's."""
    path = next((p for p in (study / "checks.json", study / code.lower() / "checks.json") if p.exists()), None)
    if path is None:
        return []
    checks = json.loads(path.read_text(encoding="utf-8"))
    where = f"{study.name}/{path.relative_to(study)}"
    out = []
    ew = checks.get("earthworks", {})
    for key, quantity in (("total_cut_m3", "cut_m3"), ("total_fill_m3", "fill_m3")):
        if key in ew:
            out.append({"quantity": quantity, "value": ew[key], "note": f"{where}: earthworks.{key}"})
    if "site_walls" in checks:
        metres = sum(math.dist(w["from"], w["to"]) for w in checks["site_walls"] if w["height"] >= 1.0)
        out.append({"quantity": "retaining_wall_m", "value": round(metres, 1),
                    "note": f"{where}: site_walls 1.0 m or higher, plan length"})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("study")
    ap.add_argument("out")
    ap.add_argument("--option", type=int, default=0, help="index into OPTIONS for a study with options.py")
    ap.add_argument("--mapping", help="YAML: room or outdoor id -> target id")
    ap.add_argument("--id", help="study id written to the export (default: the option's code)")
    ap.add_argument("--revises", help="id of the study this one revises; the judge then wants its export")
    args = ap.parse_args()
    study = Path(args.study).resolve()
    opt = load_option(study, args.option)
    import engine  # the study's own engine, found first on sys.path

    mapping = {}
    if args.mapping:
        import yaml

        mapping = yaml.safe_load(Path(args.mapping).read_text(encoding="utf-8")) or {}
    seen = Counter(x.id for lv in opt.levels.values() for x in lv.rooms + lv.terraces)
    used: set[str] = set()

    def ident(level_key: str, raw: str) -> str:
        return f"{level_key}-{raw}" if seen[raw] > 1 else raw

    def target(level_key: str, raw: str) -> str | None:
        key = ident(level_key, raw)
        if key in mapping:
            used.add(key)
        return mapping.get(key)

    levels = []
    for key, lv in opt.levels.items():
        spaces, outdoor = [], []
        for r in lv.rooms:
            (grid,) = parts(r.geom)
            item = {"id": ident(key, r.id), "name": r.name or r.id, "kind": ROOM_KINDS.get(r.kind, "room"),
                    "polygon": polygon(grid), "target": target(key, r.id)}
            if hasattr(engine, "clear_geom"):
                clear = parts(engine.clear_geom(r))
                if len(clear) == 1:
                    item["clear_polygon"] = polygon(clear[0])
            spaces.append(item)
        for t in lv.terraces:
            pieces = parts(t.geom)
            for n, piece in enumerate(pieces, start=1):
                base = ident(key, t.id)
                outdoor.append({"id": base if len(pieces) == 1 else f"{base}-{n}", "name": t.name or t.id,
                                "kind": OUTDOOR_KINDS[t.kind], "polygon": polygon(piece), "level_m": t.z,
                                "target": target(key, t.id)})
        levels.append({"key": key, "name": lv.title, "floor_level_m": lv.z, "spaces": spaces, "outdoor": outdoor})
    unknown = sorted(set(mapping) - used)
    if unknown:
        raise SystemExit(f"mapping names ids the study does not have: {unknown}")
    doc = {
        "study_id": args.id or opt.code.lower(),
        "title": f"{opt.code}: {opt.title}",
        "source": f"projects/my-house/design/replay/export_study.py on {study.name}",
        "frame": "u = metres east along the north boundary (downhill), v = metres south; origin at the NW parcel corner",
        "revises": args.revises,
        "parcel": polygon(engine.PARCEL),
        "levels": levels,
        "reported": reported(study, opt.code),
    }
    from house_ai.domain.study import StudyExport

    export = StudyExport.model_validate(doc)  # refuse to write a file the judge would refuse
    Path(args.out).write_text(json.dumps(export.model_dump(mode="json"), indent=1, ensure_ascii=False) + "\n",
                              encoding="utf-8")
    print(f"wrote {args.out}: {sum(len(lv.spaces) for lv in export.levels)} spaces, "
          f"{sum(len(lv.outdoor) for lv in export.levels)} outdoor surfaces, {len(used)} mapped to targets")


if __name__ == "__main__":
    main()
