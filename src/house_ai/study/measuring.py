"""Measurements taken from a study export's polygons alone."""

from __future__ import annotations

from itertools import combinations

from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry import box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

from house_ai.domain.epistemics import ClaimStatus
from house_ai.domain.geometry import Polygon2D
from house_ai.domain.study import (
    HARD_OUTDOOR,
    PARCEL_AREA_TOLERANCE,
    QUANTITY_UNITS,
    SHAFT_MAX_M2,
    DesignTargets,
    Measurement,
    OutdoorKind,
    Quantity,
    SpaceKind,
    StudyExport,
    StudyLevel,
    StudyOutdoor,
    StudySpace,
)

#: Areas below this are drawing noise, not an overlap or a crossing (m²).
AREA_NOISE_M2 = 0.01
#: Slack when testing whether a rectangle lies inside a room (m).
FIT_SLACK_M = 1e-6
#: A slit or notch narrower than twice this is closed before a grid polygon is shrunk (m).
OUTLINE_DETAIL_M = 0.25
#: Levels whose floor levels differ by less than this share one floor (m).
SAME_FLOOR_M = 0.01
#: An outdoor surface nearer than this, up or down, to the indoor floor of a level it lies
#: over or under is inside a room or has no headroom under it (m): less than any storey.
HEADROOM_M = 2.0
#: Outdoor kinds that are ground, not something laid on it: a terrace or paving drawn on
#: them takes their area away, so the two may share a drawing.
SOFT_GROUND = frozenset({OutdoorKind.LAWN, OutdoorKind.PLANTED})

_SHARES = frozenset({Quantity.BUILT_AND_PAVED_SHARE, Quantity.CIRCULATION_SHARE})


def rounded(quantity: Quantity, value: float) -> float:
    """The value as the report shows it and as limits are compared with it.

    Compared as shown: 0.01 m² is drawing noise (``AREA_NOISE_M2``), so a value that
    rounds to its limit meets it.
    """
    if quantity in _SHARES:
        return round(value, 4)
    if quantity is Quantity.ROOM_COUNT:
        return float(round(value))
    return round(value, 2)


def plate(level: StudyLevel) -> BaseGeometry:
    """The floor plate of a level: the union of its spaces."""
    return unary_union([s.polygon.to_shapely() for s in level.spaces])


def room_ids(export: StudyExport) -> frozenset[str]:
    """Ids of the spaces judged as rooms, whatever their labels say.

    Shafts of a level that touch are one piece; a piece above ``SHAFT_MAX_M2``, compared
    as the report shows areas (to 0.01 m²), is a room, so a room cut into small shafts
    stays a room.
    """
    out = set()
    for lv in export.levels:
        out.update(s.id for s in lv.spaces if s.kind is SpaceKind.ROOM)
        shafts = [(s.id, s.polygon.to_shapely()) for s in lv.spaces if s.kind is SpaceKind.SHAFT]
        merged = unary_union([g.buffer(FIT_SLACK_M) for _, g in shafts])
        for piece in getattr(merged, "geoms", [merged]):
            if round(piece.area, 2) > SHAFT_MAX_M2:
                out.update(i for i, g in shafts if piece.intersects(g))
    return frozenset(out)


def site_parcel(export: StudyExport, targets: DesignTargets | None) -> Polygon2D:
    """The parcel land is measured on: the targets' when they hold one, else the export's."""
    if targets is not None and targets.parcel is not None:
        return targets.parcel.polygon
    return export.parcel


def parcel_difference(a: Polygon2D, b: Polygon2D) -> float:
    """Area that lies in one parcel and not in the other, m²."""
    return a.to_shapely().symmetric_difference(b.to_shapely()).area


def parcel_matches(export: StudyExport, targets: DesignTargets) -> bool | None:
    """Whether the export draws the targets' parcel; ``None`` when the targets hold none."""
    if targets.parcel is not None:  # compared as the report shows it
        return round(parcel_difference(export.parcel, targets.parcel.polygon), 2) <= AREA_NOISE_M2
    if targets.parcel_area_m2 is not None:
        area = targets.parcel_area_m2.value
        return abs(export.parcel.area_m2 - area) <= PARCEL_AREA_TOLERANCE * area
    return None


def measure(export: StudyExport, parcel: Polygon2D | None = None) -> dict[Quantity, float]:
    """Every quantity the judge can take from the polygons, unrounded.

    Seen from above: the building and every terrace, paving and stair, at any level,
    cover the ground. Lawn and planted ground count only where nothing of that lies
    on them or hangs over them, and only inside the parcel. ``parcel`` is the land to
    measure on; without it the export's own parcel is used.
    """
    parcel = (parcel or export.parcel).to_shapely()
    plates = [plate(lv) for lv in export.levels]
    cover = unary_union(plates)
    outdoor = [o for lv in export.levels for o in lv.outdoor]
    hard = hard_cover(export)
    lawn = _open_ground(outdoor, {OutdoorKind.LAWN}, hard, parcel)
    planted = _open_ground(outdoor, {OutdoorKind.LAWN, OutdoorKind.PLANTED}, hard, parcel)
    spaces = [s for lv in export.levels for s in lv.spaces]
    rooms = room_ids(export)
    gross = sum(p.area for p in plates)
    circulation = sum(s.polygon.area_m2 for s in spaces if s.id not in rooms)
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
        Quantity.ROOM_COUNT: float(len(rooms)),
    }


def floor_area_by_level(export: StudyExport) -> dict[str, float]:
    """Floor area of each level to the grid lines, m², rounded as the report shows it."""
    return {lv.key: round(plate(lv).area, 2) for lv in export.levels}


def quantities(export: StudyExport, parcel: Polygon2D | None = None) -> dict[Quantity, float]:
    """Measured quantities and the author's reported ones, rounded as the report shows them."""
    values = {q: rounded(q, v) for q, v in measure(export, parcel).items()}
    values.update({r.quantity: rounded(r.quantity, r.value) for r in export.reported})
    return values


def in_range(value: float, lo: float | None, hi: float | None) -> bool:
    return (lo is None or value >= lo) and (hi is None or value <= hi)


def _open_ground(outdoor, kinds, hard: BaseGeometry, parcel: BaseGeometry) -> float:
    ground = unary_union([o.polygon.to_shapely() for o in outdoor if o.kind in kinds])
    return ground.difference(hard).intersection(parcel).area


def hard_cover(export: StudyExport) -> BaseGeometry:
    """Everything hard seen from above: every level's floor plate and every terrace,
    paving and stair, at any level."""
    hard_out = [
        o.polygon.to_shapely() for lv in export.levels for o in lv.outdoor if o.kind in HARD_OUTDOOR
    ]
    return unary_union([*(plate(lv) for lv in export.levels), *hard_out])


def outdoor_floor(
    items: list[StudyOutdoor], export: StudyExport, parcel: Polygon2D
) -> BaseGeometry:
    """The ground outdoor surfaces give the target they answer: their union inside the
    parcel, lawn and planted ground only where nothing hard lies on or over it, as the
    site's lawn is measured. A surface drawn twice counts once."""
    land = parcel.to_shapely()
    shapes = [o.polygon.to_shapely().intersection(land) for o in items]
    parts = [s for o, s in zip(items, shapes, strict=True) if o.kind not in SOFT_GROUND]
    soft = [s for o, s in zip(items, shapes, strict=True) if o.kind in SOFT_GROUND]
    if soft:
        parts.append(unary_union(soft).difference(hard_cover(export)))
    return unary_union(parts)


def measurements(export: StudyExport, parcel: Polygon2D | None = None) -> list[Measurement]:
    """The report's measurement table: measured quantities, then the author's numbers."""
    rows = [
        Measurement(
            quantity=q, value=rounded(q, v), unit=QUANTITY_UNITS[q], method=ClaimStatus.MEASURED
        )
        for q, v in measure(export, parcel).items()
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
    """Share of the rooms' grid area taken by walls, over the rooms that give a clear polygon."""
    rooms = room_ids(export)
    pairs = [
        (s.polygon.area_m2, s.clear_polygon.area_m2)
        for lv in export.levels
        for s in lv.spaces
        if s.clear_polygon is not None and s.id in rooms
    ]
    grid = sum(g for g, _ in pairs)
    return 1.0 - sum(c for _, c in pairs) / grid if grid else None


def height_gap(upper: float, lower: float) -> float:
    """How far ``upper`` lies above ``lower`` (m, below when negative), as the report shows
    it (to 0.01 m) and as it is compared with ``SAME_FLOOR_M`` and ``HEADROOM_M``."""
    return round(upper - lower, 2)


def overlaps(
    level: StudyLevel, export: StudyExport | None = None
) -> list[tuple[str, str, float, float]]:
    """Pairs of spaces that share floor, as (id, id, shared area, height between them): on
    this level and, given the export, between this level and each later level less than
    ``HEADROOM_M`` above or below it. One room over another that close leaves no room to
    stand in the lower one, so the pair is one place drawn twice.

    A stair, lift or shaft serves every level it passes, so on levels at different
    heights two spaces that are both no room (``room_ids``) may share floor: a flight
    between split levels is drawn on each. At one height they may not."""
    pairs = [(a, b, 0.0) for a, b in combinations(level.spaces, 2)]
    if export is not None:
        rooms = room_ids(export)
        for lv in export.levels[export.levels.index(level) + 1 :]:
            gap = abs(height_gap(lv.floor_level_m, level.floor_level_m))
            if gap >= HEADROOM_M:
                continue
            pairs += [
                (a, b, gap)
                for a in level.spaces
                for b in lv.spaces
                if gap < SAME_FLOOR_M or a.id in rooms or b.id in rooms
            ]
    out = []
    for a, b, gap in pairs:
        shared = a.polygon.to_shapely().intersection(b.polygon.to_shapely()).area
        if shared > AREA_NOISE_M2:
            out.append((a.id, b.id, shared, gap))
    return out


def outdoor_height(level: StudyLevel, item: StudyOutdoor) -> float:
    """Height of an outdoor surface: its own ``level_m``, else that of the level it is
    listed under."""
    return level.floor_level_m if item.level_m is None else item.level_m


def outdoor_overlaps(export: StudyExport) -> list[tuple[str, str, str, float, float]]:
    """Outdoor surfaces drawn on one another less than ``HEADROOM_M`` apart in height, as
    (level key of the first, id, id, shared area, height between them): one place drawn
    twice, as no one can stand on the lower one. A terrace, paving or stair laid on lawn or
    planted ground is not one: the ground counts only around and under nothing hard."""
    items = [(lv.key, o, outdoor_height(lv, o)) for lv in export.levels for o in lv.outdoor]
    out = []
    for (key, a, ha), (_, b, hb) in combinations(items, 2):
        gap = abs(height_gap(ha, hb))
        if gap >= HEADROOM_M or (a.kind in SOFT_GROUND) != (b.kind in SOFT_GROUND):
            continue
        shared = a.polygon.to_shapely().intersection(b.polygon.to_shapely()).area
        if shared > AREA_NOISE_M2:
            out.append((key, a.id, b.id, shared, gap))
    return out


def _height_words(gap: float, key: str) -> str:
    if abs(gap) < SAME_FLOOR_M:
        return f"on indoor floor of level {key}"
    if gap > 0:
        return f"{gap:.2f} m under the indoor floor of level {key}, with no headroom"
    return f"{-gap:.2f} m above the indoor floor of level {key}, inside its rooms"


def misplaced_outdoor(export: StudyExport) -> list[tuple[str, str, float]]:
    """Outdoor surfaces drawn where they cannot be, with the reason and the area: over or
    under the indoor floor of a level less than ``HEADROOM_M`` from their height
    (``outdoor_height``), so inside a room or with no room to stand under it; or, for a
    green roof, off the building."""
    cover = unary_union([plate(lv) for lv in export.levels])
    out = []
    for lv in export.levels:
        for o in lv.outdoor:
            shape, height = o.polygon.to_shapely(), outdoor_height(lv, o)
            for other in export.levels:
                gap = height_gap(other.floor_level_m, height)
                if abs(gap) >= HEADROOM_M:
                    continue
                indoors = shape.intersection(plate(other)).area
                if indoors > AREA_NOISE_M2:
                    out.append((o.id, _height_words(gap, other.key), indoors))
            off = shape.difference(cover).area if o.kind is OutdoorKind.GREEN_ROOF else 0.0
            if off > AREA_NOISE_M2:
                out.append((o.id, "a green roof with no building under it", off))
    return out


def outside_parcel(export: StudyExport, parcel: Polygon2D | None = None) -> list[tuple[str, float]]:
    """Spaces and outdoor surfaces that reach past the parcel, with the area outside."""
    parcel = (parcel or export.parcel).to_shapely()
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


def _shrunk(grid: BaseGeometry, take: float) -> BaseGeometry:
    """The grid polygon shrunk by ``take`` on every side, mitred corners kept square."""
    return grid.buffer(-take, join_style=2) if take > 0 else grid


def floor_at_least(space: StudySpace, take_max: float) -> BaseGeometry:
    """The clear floor a room has at the least: its clear polygon, plus all of the grid
    polygon that lies deeper than ``take_max`` inside the outline. Slits and notches
    narrower than ``2 x OUTLINE_DETAIL_M`` are closed first and fins vanish when the
    polygon shrinks, so neither can take floor away. Without a clear polygon: that core."""
    grid = space.polygon.to_shapely()
    d = OUTLINE_DETAIL_M
    closed = grid.buffer(d, join_style=2).buffer(-d, join_style=2)
    core = _shrunk(closed, take_max).intersection(grid)
    if space.clear_polygon is None:
        return core
    return unary_union([space.clear_polygon.to_shapely(), core])


def floor_at_most(space: StudySpace, take_min: float) -> BaseGeometry:
    """The clear floor a room has at the most: the part of its clear polygon that lies at
    least ``take_min`` inside the grid outline. Without a clear polygon: that strip's inside."""
    inside = _shrunk(space.polygon.to_shapely(), take_min)
    if space.clear_polygon is None:
        return inside
    return space.clear_polygon.to_shapely().intersection(inside)


def clear_off_bounds(
    export: StudyExport, take_min: float, take_max: float
) -> list[tuple[str, float, float]]:
    """Rooms whose clear polygon is not taken as drawn, with the floor it leaves out that
    no wall within ``take_max`` explains and the floor it claims nearer than ``take_min``
    to the outline, m² (each counted only above ``AREA_NOISE_M2``)."""
    out, rooms = [], room_ids(export)
    for lv in export.levels:
        for s in lv.spaces:
            if s.id not in rooms or s.clear_polygon is None:
                continue
            clear = s.clear_polygon.to_shapely()
            left_out = floor_at_least(s, take_max).area - clear.area
            too_near = clear.area - floor_at_most(s, take_min).area
            left_out = left_out if left_out > AREA_NOISE_M2 else 0.0
            too_near = too_near if too_near > AREA_NOISE_M2 else 0.0
            if left_out or too_near:
                out.append((s.id, left_out, too_near))
    return out


def along_the_axes(polygon: ShapelyPolygon) -> bool:
    """Whether every side of the polygon runs along one of the frame's axes."""
    for ring in (polygon.exterior, *polygon.interiors):
        pts = list(ring.coords)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
            if abs(x1 - x0) > FIT_SLACK_M and abs(y1 - y0) > FIT_SLACK_M:
                return False
    return True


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
