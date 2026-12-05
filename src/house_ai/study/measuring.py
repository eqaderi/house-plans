"""Measurements taken from a study export's polygons alone."""

from __future__ import annotations

from itertools import combinations

from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry import box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

from house_ai.domain.epistemics import ClaimStatus
from house_ai.domain.study import (
    HARD_OUTDOOR,
    QUANTITY_UNITS,
    Measurement,
    OutdoorKind,
    Quantity,
    SpaceKind,
    StudyExport,
    StudyLevel,
)

#: Areas below this are drawing noise, not an overlap or a crossing (m²).
AREA_NOISE_M2 = 0.01
#: Slack when testing whether a rectangle lies inside a room (m).
FIT_SLACK_M = 1e-6

_SHARES = frozenset({Quantity.BUILT_AND_PAVED_SHARE, Quantity.CIRCULATION_SHARE})


def rounded(quantity: Quantity, value: float) -> float:
    """The value as the report shows it and as limits are compared with it."""
    if quantity in _SHARES:
        return round(value, 4)
    if quantity is Quantity.ROOM_COUNT:
        return float(round(value))
    return round(value, 2)


def plate(level: StudyLevel) -> BaseGeometry:
    """The floor plate of a level: the union of its spaces."""
    return unary_union([s.polygon.to_shapely() for s in level.spaces])


def measure(export: StudyExport) -> dict[Quantity, float]:
    """Every quantity the judge can take from the polygons, unrounded.

    Seen from above: the building and every terrace, paving and stair, at any level,
    cover the ground. Lawn and planted ground count only where nothing of that lies
    on them or hangs over them, and only inside the parcel.
    """
    parcel = export.parcel.to_shapely()
    plates = [plate(lv) for lv in export.levels]
    cover = unary_union(plates)
    outdoor = [o for lv in export.levels for o in lv.outdoor]
    hard_out = [o.polygon.to_shapely() for o in outdoor if o.kind in HARD_OUTDOOR]
    hard = unary_union([cover, *hard_out])
    lawn = _open_ground(outdoor, {OutdoorKind.LAWN}, hard, parcel)
    planted = _open_ground(outdoor, {OutdoorKind.LAWN, OutdoorKind.PLANTED}, hard, parcel)
    spaces = [s for lv in export.levels for s in lv.spaces]
    gross = sum(p.area for p in plates)
    circulation = sum(s.polygon.area_m2 for s in spaces if s.kind is SpaceKind.CIRCULATION)
    built_and_paved = hard.intersection(parcel).area
    return {
        Quantity.GROSS_FLOOR_AREA_M2: gross,
        Quantity.BUILDING_COVER_M2: cover.area,
        Quantity.BUILT_AND_PAVED_M2: built_and_paved,
        Quantity.BUILT_AND_PAVED_SHARE: built_and_paved / parcel.area,
        Quantity.LAWN_M2: lawn,
        Quantity.PLANTED_M2: planted,
        Quantity.CIRCULATION_M2: circulation,
        Quantity.CIRCULATION_SHARE: circulation / gross if gross else 0.0,
        Quantity.ROOM_COUNT: float(sum(1 for s in spaces if s.kind is SpaceKind.ROOM)),
    }


def quantities(export: StudyExport) -> dict[Quantity, float]:
    """Measured quantities and the author's reported ones, rounded as the report shows them."""
    values = {q: rounded(q, v) for q, v in measure(export).items()}
    values.update({r.quantity: rounded(r.quantity, r.value) for r in export.reported})
    return values


def in_range(value: float, lo: float | None, hi: float | None) -> bool:
    return (lo is None or value >= lo) and (hi is None or value <= hi)


def _open_ground(outdoor, kinds, hard: BaseGeometry, parcel: BaseGeometry) -> float:
    ground = unary_union([o.polygon.to_shapely() for o in outdoor if o.kind in kinds])
    return ground.difference(hard).intersection(parcel).area


def measurements(export: StudyExport) -> list[Measurement]:
    """The report's measurement table: measured quantities, then the author's numbers."""
    rows = [
        Measurement(
            quantity=q, value=rounded(q, v), unit=QUANTITY_UNITS[q], method=ClaimStatus.MEASURED
        )
        for q, v in measure(export).items()
    ]
    rows += [
        Measurement(
            quantity=r.quantity,
            value=rounded(r.quantity, r.value),
            unit=QUANTITY_UNITS[r.quantity],
            method=ClaimStatus.INFERRED,
        )
        for r in export.reported
    ]
    return rows


def wall_share(export: StudyExport) -> float | None:
    """Share of the rooms' grid area taken by walls, over the spaces that give a clear polygon."""
    pairs = [
        (s.polygon.area_m2, s.clear_polygon.area_m2)
        for lv in export.levels
        for s in lv.spaces
        if s.clear_polygon is not None
    ]
    grid = sum(g for g, _ in pairs)
    return 1.0 - sum(c for _, c in pairs) / grid if grid else None


def overlaps(level: StudyLevel) -> list[tuple[str, str, float]]:
    """Pairs of spaces on one level that share floor, with the shared area."""
    out = []
    for a, b in combinations(level.spaces, 2):
        shared = a.polygon.to_shapely().intersection(b.polygon.to_shapely()).area
        if shared > AREA_NOISE_M2:
            out.append((a.id, b.id, shared))
    return out


def outside_parcel(export: StudyExport) -> list[tuple[str, float]]:
    """Spaces and outdoor surfaces that reach past the parcel, with the area outside."""
    parcel = export.parcel.to_shapely()
    out = []
    for lv in export.levels:
        for item in (*lv.spaces, *lv.outdoor):
            beyond = item.polygon.to_shapely().difference(parcel).area
            if beyond > AREA_NOISE_M2:
                out.append((item.id, beyond))
    return out


def clear_outside_grid(export: StudyExport) -> list[tuple[str, float]]:
    """Spaces whose clear polygon reaches past their own grid polygon."""
    out = []
    for lv in export.levels:
        for s in lv.spaces:
            if s.clear_polygon is None:
                continue
            beyond = s.clear_polygon.to_shapely().difference(s.polygon.to_shapely()).area
            if beyond > AREA_NOISE_M2:
                out.append((s.id, beyond))
    return out


def fits_rectangle(polygon: ShapelyPolygon, a: float, b: float) -> bool:
    """Whether an ``a`` x ``b`` rectangle, sides along the frame's axes, fits in the polygon.

    Exact for polygons whose sides run along the axes: a rectangle that fits can be
    slid until its low sides meet the polygon's sides, so only positions that start at
    a vertex coordinate need testing. For a slanted polygon a fit may be missed, never invented.
    """
    room = polygon.buffer(FIT_SLACK_M)
    rings = [polygon.exterior, *polygon.interiors]
    xs = sorted({x for ring in rings for x, _ in ring.coords})
    ys = sorted({y for ring in rings for _, y in ring.coords})
    for w, h in {(a, b), (b, a)}:
        for x0 in xs:
            for y0 in ys:
                if room.covers(box(x0, y0, x0 + w, y0 + h)):
                    return True
    return False
