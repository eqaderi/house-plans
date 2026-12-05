"""The feasibility sheet: add up the targets before anything is drawn.

It gives lower bounds. A conflict here is proven by arithmetic: those targets cannot
all hold. No conflict proves nothing about a layout; it only means the sums allow one.
"""

from __future__ import annotations

from collections import defaultdict

from pydantic import Field

from house_ai.domain.base import Id, StrictModel
from house_ai.domain.study import (
    AreaBasis,
    Assumed,
    Basis,
    DesignTargets,
    Quantity,
    SpaceTarget,
    TargetPlace,
)


class SheetLine(StrictModel):
    key: str
    label: str
    value: float
    unit: str
    #: The arithmetic, in words and numbers.
    how: str


class Conflict(StrictModel):
    """Targets that cannot all hold, with the numbers that show it."""

    key: str
    involves: list[str]
    message: str


class FeasibilitySheet(StrictModel):
    project_id: Id
    lines: list[SheetLine] = Field(default_factory=list)
    conflicts: list[Conflict] = Field(default_factory=list)
    #: Each assumption and limit used, with its source and standing.
    based_on: list[str] = Field(default_factory=list)
    #: Targets left out of the sums, and parts that could not be computed, with the reason.
    not_counted: list[str] = Field(default_factory=list)

    def value(self, key: str) -> float | None:
        return next((ln.value for ln in self.lines if ln.key == key), None)


def _standing(basis: Basis) -> str:
    who = f"owner, {basis.confirmed_by}" if basis.owner_confirmed else f"agent {basis.status.value}"
    return f"{who}; source: {basis.source}"


def _grid_area(t: SpaceTarget, wall_share: float) -> float:
    """A room's smallest area to the grid lines: its minimum, with walls added to a clear size."""
    if t.area_basis is AreaBasis.GRID:
        return t.min_area_m2
    return t.min_area_m2 / (1.0 - wall_share)


class _Sheet:
    def __init__(self, targets: DesignTargets):
        self.targets = targets
        self.sheet = FeasibilitySheet(project_id=targets.project_id)

    def line(self, key: str, label: str, value: float, unit: str, how: str) -> float:
        value = round(value, 4 if unit == "share" else 1)
        self.sheet.lines.append(SheetLine(key=key, label=label, value=value, unit=unit, how=how))
        return value

    def conflict(self, key: str, involves: list[str], message: str) -> None:
        self.sheet.conflicts.append(Conflict(key=key, involves=involves, message=message))

    def assumed(self, name: str, a: Assumed, unit: str) -> float:
        self.sheet.based_on.append(f"{name} = {a.value:g} {unit} ({_standing(a.basis)})")
        return a.value

    def limit(self, quantity: Quantity, side: str) -> float | None:
        lim = self.targets.site_limit(quantity)
        value = getattr(lim, side) if lim is not None else None
        if value is None:
            self.sheet.not_counted.append(f"no {side} limit on {quantity.value}: not compared")
            return None
        word = "at most" if side == "max" else "at least"
        self.sheet.based_on.append(f"{quantity.value} {word} {value:g} ({_standing(lim.basis)})")
        return value


def feasibility(targets: DesignTargets) -> FeasibilitySheet:
    """Lower bounds for floor area and land use from the targets, and the conflicts they show."""
    s = _Sheet(targets)
    if targets.assumptions is None:
        s.sheet.not_counted.append("no planning assumptions in the targets: nothing computed")
        return s.sheet
    wall = s.assumed("wall_share", targets.assumptions.wall_share, "of a room's grid area")
    circ = s.assumed(
        "circulation_share_min",
        targets.assumptions.circulation_share_min,
        "of the gross floor area",
    )
    indoor, outdoor = _sized(s, TargetPlace.INDOOR), _sized(s, TargetPlace.OUTDOOR)
    _floor_area(s, indoor, wall, circ)
    cover = _cover(s, indoor, wall, circ)
    if cover is not None:
        _land(s, cover, outdoor)
    return s.sheet


def _sized(s: _Sheet, place: TargetPlace) -> list[SpaceTarget]:
    """Required targets with a minimum area; the others are named as left out."""
    out = []
    for t in s.targets.spaces:
        if t.place is not place:
            continue
        if not t.required:
            s.sheet.not_counted.append(f"{t.id}: not required")
        elif t.min_area_m2 is None:
            s.sheet.not_counted.append(f"{t.id}: no minimum area given")
        else:
            out.append(t)
    return out


def _floor_area(s: _Sheet, indoor: list[SpaceTarget], wall: float, circ: float) -> None:
    clear = sum(t.min_area_m2 for t in indoor if t.area_basis is AreaBasis.CLEAR)
    grid_given = sum(t.min_area_m2 for t in indoor if t.area_basis is AreaBasis.GRID)
    rooms = s.line(
        "rooms_grid_min_m2",
        "Rooms at their smallest, walls included",
        sum(_grid_area(t, wall) for t in indoor),
        "m²",
        f"{clear:g} m² clear / (1 - {wall:g}) + {grid_given:g} m² given to the grid lines, "
        f"over {len(indoor)} targets",
    )
    gross = s.line(
        "gross_min_m2",
        "Smallest floor area: rooms plus halls, stairs and lift",
        rooms / (1.0 - circ),
        "m²",
        f"{rooms:g} / (1 - {circ:g})",
    )
    limit = s.limit(Quantity.GROSS_FLOOR_AREA_M2, "max")
    if limit is None:
        return
    left = s.line(
        "circulation_share_left",
        "Share left for halls, stairs and lift at the floor-area limit",
        1.0 - rooms / limit,
        "share",
        f"1 - {rooms:g} / {limit:g}",
    )
    if gross > limit:
        s.conflict(
            "floor_area",
            [Quantity.GROSS_FLOOR_AREA_M2.value, *(t.id for t in indoor)],
            f"The rooms at their smallest sizes need at least {gross:g} m² of floor; the limit is "
            f"{limit:g} m². At the limit only {left:.1%} of the floor is left for halls, stairs "
            f"and lift, and the lowest share a comparable design reached is {circ:.1%}. "
            "Raise the limit, shrink rooms or drop one.",
        )


def _cover(s: _Sheet, indoor: list[SpaceTarget], wall: float, circ: float) -> float | None:
    """Smallest building cover: the largest level, as if every level sat on the one below."""
    per_level: dict[str, float] = defaultdict(float)
    for t in indoor:
        if t.level is None:
            s.sheet.not_counted.append(f"{t.id}: no level given, so not in any level's sum")
        else:
            per_level[t.level] += _grid_area(t, wall)
    if not per_level:
        s.sheet.not_counted.append(
            "no target names its level: building cover and land not computed"
        )
        return None
    gross = {}
    for key, rooms in sorted(per_level.items()):
        rooms = round(rooms, 1)
        gross[key] = s.line(
            f"level_{key}_gross_min_m2",
            f"Smallest floor area of level {key}",
            rooms / (1.0 - circ),
            "m²",
            f"{rooms:g} / (1 - {circ:g})",
        )
    largest = max(gross, key=gross.get)
    cover = s.line(
        "cover_min_m2",
        "Smallest building cover (the largest level, as if levels were stacked)",
        gross[largest],
        "m²",
        f"level {largest}",
    )
    limit = s.limit(Quantity.BUILDING_COVER_M2, "max")
    if limit is not None and cover > limit:
        s.conflict(
            "building_cover",
            [Quantity.BUILDING_COVER_M2.value, f"level {largest}"],
            f"Level {largest} alone needs at least {cover:g} m² of ground; the cover limit is "
            f"{limit:g} m².",
        )
    return cover


def _land(s: _Sheet, cover: float, outdoor: list[SpaceTarget]) -> None:
    if s.targets.parcel_area_m2 is None:
        s.sheet.not_counted.append("no parcel area in the targets: land use not computed")
        return
    parcel = s.assumed("parcel_area_m2", s.targets.parcel_area_m2, "m²")
    unusable = s.assumed("unusable_land_m2", s.targets.assumptions.unusable_land_m2, "m²")
    hard = s.line(
        "outdoor_hard_min_m2",
        "Terraces, courts and paths at their smallest",
        sum(t.min_area_m2 for t in outdoor),
        "m²",
        f"{len(outdoor)} outdoor targets",
    )
    share = s.line(
        "built_and_paved_share_min",
        "Smallest share of the parcel that is built or paved",
        (cover + hard) / parcel,
        "share",
        f"({cover:g} + {hard:g}) / {parcel:g}",
    )
    lawn = s.line(
        "lawn_max_m2",
        "Largest lawn the land allows",
        parcel - cover - hard - unusable,
        "m²",
        f"{parcel:g} - {cover:g} - {hard:g} - {unusable:g}",
    )
    involved = [t.id for t in outdoor]
    lawn_min = s.limit(Quantity.LAWN_M2, "min")
    if lawn_min is not None and lawn < lawn_min:
        s.conflict(
            "lawn",
            [Quantity.LAWN_M2.value, *involved],
            f"The land allows a lawn of at most {lawn:g} m²; the target is at least "
            f"{lawn_min:g} m². "
            "Lower the lawn target, shrink the building's footprint or give up paved area.",
        )
    share_max = s.limit(Quantity.BUILT_AND_PAVED_SHARE, "max")
    if share_max is not None and share > share_max:
        s.conflict(
            "built_and_paved_share",
            [Quantity.BUILT_AND_PAVED_SHARE.value, *involved],
            f"Building and paving take at least {share:.1%} of the parcel; the limit is "
            f"{share_max:.1%}.",
        )
