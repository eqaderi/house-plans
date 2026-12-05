"""A synthetic design study for the study tests: one clean export and its targets.

All numbers are invented. Parcel 25 x 20 m = 500 m². Two levels:

ground (plate 10 x 8 = 80 m²)             upper (plate 10 x 6 = 60 m²)
  living   (2,2)-(8,7)    30 grid 25.76 clear   bed-1   (2,2)-(7,6)   20 grid 16.56 clear
  kitchen  (8,2)-(12,7)   20 grid 16.56 clear   bed-2   (7,2)-(12,6)  20 grid 16.56 clear
  hall     (2,7)-(12,10)  30 circulation        landing (2,6)-(12,8)  20 circulation

Outdoor: terrace 15, path 8 (paved), lawn 10 x 10 = 100 with a 2 x 2 balcony over it,
bed 16 (planted). So: gross 140, cover 80, built and paved 80 + 15 + 8 + 4 = 107
(21.4 %), lawn 96, planted 112, circulation 50 (35.71 %), 4 rooms.

Walls: every room's clear polygon is 0.2 m inside its outline, so the walls take
(30 - 25.76) / 22 = 0.193 m per metre of outline in the living room and
(20 - 16.56) / 18 = 0.191 m in the others. The targets believe 0.15 to 0.25 m.
"""

from __future__ import annotations

from house_ai.domain.study import DesignTargets, StudyExport


def rect(x0: float, y0: float, x1: float, y1: float) -> dict:
    return {"outer": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]}


def room(id_: str, box: tuple, target: str | None, inset: float = 0.2, **extra) -> dict:
    x0, y0, x1, y1 = box
    return {
        "id": id_,
        "name": id_,
        "polygon": rect(*box),
        "clear_polygon": rect(x0 + inset, y0 + inset, x1 - inset, y1 - inset),
        "target": target,
        **extra,
    }


def hall(id_: str, box: tuple) -> dict:
    return {"id": id_, "name": id_, "kind": "circulation", "polygon": rect(*box)}


def outdoor(id_: str, kind: str, box: tuple, target: str | None = None, level_m=0.0) -> dict:
    return {"id": id_, "name": id_, "kind": kind, "polygon": rect(*box), "level_m": level_m,
            "target": target}  # fmt: skip


def export_doc() -> dict:
    """The clean study as a plain document; tests change a copy to seed one defect."""
    return {
        "study_id": "twin",
        "title": "Synthetic twin",
        "source": "tests/study_twins.py",
        "frame": "x east, y north, metres",
        "parcel": rect(0, 0, 25, 20),
        "levels": [
            {
                "key": "ground",
                "name": "Ground",
                "floor_level_m": 0.0,
                "spaces": [
                    room("living", (2, 2, 8, 7), "living"),
                    room("kitchen", (8, 2, 12, 7), "kitchen"),
                    hall("hall", (2, 7, 12, 10)),
                ],
                "outdoor": [
                    outdoor("terrace", "terrace", (12, 2, 15, 7), "terrace"),
                    outdoor("path", "paved", (2, 10, 4, 14)),
                    outdoor("lawn", "lawn", (12, 7, 22, 17)),
                    outdoor("bed", "planted", (4, 10, 12, 12)),
                ],
            },
            {
                "key": "upper",
                "name": "Upper",
                "floor_level_m": 3.0,
                "spaces": [
                    room("bed-1", (2, 2, 7, 6), "bedroom"),
                    room("bed-2", (7, 2, 12, 6), "bedroom"),
                    hall("landing", (2, 6, 12, 8)),
                ],
                "outdoor": [outdoor("balcony", "terrace", (12, 7, 14, 9), level_m=3.0)],
            },
        ],
        "reported": [
            {"quantity": "cut_m3", "value": 120.0},
            {"quantity": "retaining_wall_m", "value": 30.0},
        ],
    }


def inferred(source: str) -> dict:
    return {"source": source}


def owner(source: str, statement: str) -> dict:
    return {"source": source, "status": "preference", "confirmed_by": statement}


def targets_doc() -> dict:
    """Targets the clean study meets on every line."""
    return {
        "project_id": "twin-house",
        "parcel_area_m2": {"value": 500.0, "basis": inferred("drawn parcel")},
        "parcel": {"polygon": rect(0, 0, 25, 20), "frame": "x east, y north, metres",
                   "basis": inferred("site record")},
        "wall_take": {"min_m": 0.15, "max_m": 0.25, "basis": inferred("twin walls")},
        "site_limits": [
            {"quantity": "gross_floor_area_m2", "max": 150.0, "basis": inferred("rule a")},
            {"quantity": "lawn_m2", "min": 90.0, "basis": inferred("rule b")},
            {"quantity": "built_and_paved_share", "max": 0.25, "basis": inferred("rule c")},
            {"quantity": "circulation_share", "max": 0.36, "basis": inferred("rule d")},
            {"quantity": "cut_m3", "max": 150.0, "basis": inferred("rule e")},
        ],
        "spaces": [
            {"id": "living", "name": "Living room", "level": "ground", "min_area_m2": 24.0,
             "max_area_m2": 28.0, "min_rectangle_m": (4.5, 5.5), "basis": inferred("rule f")},
            {"id": "kitchen", "name": "Kitchen", "level": "ground", "min_area_m2": 16.0,
             "max_area_m2": 17.0, "basis": inferred("rule g")},
            {"id": "bedroom", "name": "Bedrooms", "level": "upper", "max_count": 2,
             "min_area_m2": 30.0, "max_area_m2": 34.0, "basis": inferred("rule h")},
            {"id": "terrace", "name": "Terrace", "place": "outdoor", "min_area_m2": 12.0,
             "min_rectangle_m": (2.0, 2.0), "basis": inferred("rule i")},
        ],
        "assumptions": {
            "wall_share": {"value": 0.2, "basis": inferred("twin studies")},
            "circulation_share_min": {"value": 0.25, "basis": inferred("twin studies")},
            "unusable_land_m2": {"value": 50.0, "basis": inferred("boundary strips")},
        },
    }  # fmt: skip


def export(doc: dict | None = None) -> StudyExport:
    return StudyExport.model_validate(doc or export_doc())


def targets(doc: dict | None = None) -> DesignTargets:
    return DesignTargets.model_validate(doc or targets_doc())


def space(doc: dict, id_: str) -> dict:
    """The space or outdoor surface ``id_`` inside an export document."""
    for lv in doc["levels"]:
        for x in (*lv["spaces"], *lv["outdoor"]):
            if x["id"] == id_:
                return x
    raise KeyError(id_)
