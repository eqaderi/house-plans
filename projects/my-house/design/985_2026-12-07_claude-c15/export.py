"""Write C15's study export, study.json, from the geometry the drawings use (design-study skill, step 4; ADR 0036).

Run from the repository root, after build.py has written checks.json:

    .venv/bin/python projects/my-house/design/985_2026-12-07_claude-c15/export.py

It follows the project's reference script (design/replay/export_study.py) and differs from it in four places, each one a finding
of C14's export audit (reviews/c14-review-2026-12-06/02-export-audit.md):

- A-02: a lawn is exported to the faces of the garden walls that stand on its edges, so the judge counts grass, not wall.
- A-04: the open slats over the garden steps are not a surface and are left out.
- A-05: the planting bed under the lounge window is `planted`, not `lawn`.
- A-15: every outdoor surface is listed under the level whose floor is nearest to its own height (`level_m` is its own height).

Nothing is judged here: `house-ai study check` reads the file this writes.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import design as D  # noqa: E402
import engine as E  # noqa: E402
import structure as S  # noqa: E402
import yaml  # noqa: E402

ROOM_KINDS = {"hall": "circulation", "stair": "circulation", "lift": "circulation", "core": "circulation", "riser": "shaft"}
OUTDOOR_KINDS = {"terrace": "terrace", "deck": "terrace", "court": "paved", "paved": "paved", "landing": "paved", "stair": "stair",
                 "lawn": "lawn", "bank": "planted", "path": "planted", "green": "green_roof"}
NOT_A_SURFACE = ("pergola",)  # open slats: nothing to stand on (A-04)
STUDY_ID, REVISES = "c15", "c14"


def ring(coords) -> list[list[float]]:
    pts = [[round(x, 3), round(y, 3)] for x, y in coords]
    return pts[:-1] if pts[0] == pts[-1] else pts


def polygon(geom) -> dict:
    return {"outer": ring(geom.exterior.coords), "holes": [ring(i.coords) for i in geom.interiors]}


def parts(geom) -> list:
    geoms = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    return [g for g in geoms if g.geom_type == "Polygon" and g.area > 0.01]


def reported() -> list[dict]:
    """Numbers from the study's own checks.json: its author's, not the judge's."""
    checks = json.loads((HERE / "checks.json").read_text(encoding="utf-8"))
    where = f"{HERE.name}/checks.json"
    ew = checks["earthworks"]
    metres = sum(math.dist(w["from"], w["to"]) for w in checks["site_walls"] if w["height"] >= 1.0)
    return [{"quantity": "cut_m3", "value": ew["total_cut_m3"], "note": f"{where}: earthworks.total_cut_m3"},
            {"quantity": "fill_m3", "value": ew["total_fill_m3"], "note": f"{where}: earthworks.total_fill_m3"},
            {"quantity": "retaining_wall_m", "value": round(metres, 1), "note": f"{where}: site_walls 1.0 m or higher, plan length"}]


def main() -> None:
    opt = D.build()
    gm = E.GroundModel(opt)
    els = D.structure()
    swalls = S.site_walls(gm, els)
    # the bodies of the garden walls, by the rule the page and the plan's labels use (checks.wall_lines_of): each typed retaining wall
    # at its own thickness, each wall derived from the ground model 0.30 m thick, and no wall twice (round 1's audit, A-04)
    import checks as C

    wall_bodies = C.wall_bodies(els, swalls, opt)
    mapping = yaml.safe_load((HERE / "mapping.yaml").read_text(encoding="utf-8")) or {}
    used: set[str] = set()
    floors = {key: lv.z for key, lv in opt.levels.items()}
    levels = {key: {"key": key, "name": lv.title, "floor_level_m": lv.z, "spaces": [], "outdoor": []} for key, lv in opt.levels.items()}
    for key, lv in opt.levels.items():
        for r in lv.rooms:
            (grid,) = parts(r.geom)
            item = {"id": r.id if sum(r.id == x.id for l2 in opt.levels.values() for x in l2.rooms) == 1 else f"{key}-{r.id}",
                    "name": r.name or r.id, "kind": ROOM_KINDS.get(r.kind, "room"), "polygon": polygon(grid), "target": mapping.get(r.id)}
            if r.id in mapping:
                used.add(r.id)
            clear = parts(E.clear_geom(r))
            if len(clear) == 1:
                item["clear_polygon"] = polygon(clear[0])
            levels[key]["spaces"].append(item)
        for t in lv.terraces:
            if t.kind in NOT_A_SURFACE:
                continue
            kind = OUTDOOR_KINDS[t.finish if t.finish == "bank" else t.kind]
            geom = t.geom.difference(wall_bodies) if kind in ("lawn", "planted") else t.geom  # A-02, A-05: grass and beds to the wall faces
            home = min(floors, key=lambda k: abs(floors[k] - t.z))  # A-15: the level it stands on
            pieces = parts(geom)
            for n, piece in enumerate(pieces, start=1):
                levels[home]["outdoor"].append({"id": t.id if len(pieces) == 1 else f"{t.id}-{n}", "name": t.name or t.id, "kind": kind,
                                                "polygon": polygon(piece), "level_m": t.z, "target": mapping.get(t.id)})
            if t.id in mapping:
                used.add(t.id)
    unknown = sorted(set(mapping) - used)
    if unknown:
        raise SystemExit(f"mapping names ids the study does not have: {unknown}")
    doc = {"study_id": STUDY_ID, "title": f"{opt.code}: {opt.title}",
           "source": f"projects/my-house/design/{HERE.name}/export.py",
           "frame": "u = metres east along the north boundary (downhill), v = metres south; origin at the NW parcel corner",
           "revises": REVISES, "parcel": polygon(E.PARCEL), "levels": list(levels.values()), "reported": reported()}
    from house_ai.domain.study import StudyExport

    export = StudyExport.model_validate(doc)  # refuse to write a file the judge would refuse
    (HERE / "study.json").write_text(json.dumps(export.model_dump(mode="json"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote study.json: {sum(len(lv.spaces) for lv in export.levels)} spaces, {sum(len(lv.outdoor) for lv in export.levels)} outdoor surfaces, "
          f"{len(used)} mapped to targets; digest {export.digest()}")


if __name__ == "__main__":
    main()
