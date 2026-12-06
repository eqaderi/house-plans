"""The feasibility sheet: add up the targets before anything is drawn.

Two questions, answered separately:

- Can the targets all hold? The sums give lower bounds. A conflict follows from the
  targets and from the planning figures the sheet lists under "Based on", which are
  an agent's assumptions until the owner confirms them. No conflict proves nothing
  about a layout.
- Has any study on record met the site limits together? If none has, the limits are
  unproven: nobody should promise them to the owner before a study meets them.
"""

from __future__ import annotations

from collections import defaultdict

from pydantic import Field

from house_ai.domain.base import Id, StrictModel
from house_ai.domain.study import (
    HARD_OUTDOOR,
    AreaBasis,
    Assumed,
    Basis,
    DesignTargets,
    Quantity,
    SpaceTarget,
    StudyExport,
    TargetPlace,
)

from . import measuring as M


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


class Precedent(StrictModel):
    """One study on record, held against the site limits."""

    study_id: Id
    #: Each limited quantity as the judge measured it (or as the author reported it).
    values: dict[str, float]
    #: Limited quantities the study misses (``parcel`` when it draws another parcel than
    #: the targets'), and ones it does not report.
    misses: list[str]
    not_reported: list[str]

    @property
    def meets_all(self) -> bool:
        return not self.misses and not self.not_reported


class FeasibilitySheet(StrictModel):
    project_id: Id
    lines: list[SheetLine] = Field(default_factory=list)
    conflicts: list[Conflict] = Field(default_factory=list)
    precedents: list[Precedent] = Field(default_factory=list)
    #: Set when studies were compared and none meets every site limit at once.
    unproven: str | None = None
    #: Each assumption and limit used, with its source and standing.
    based_on: list[str] = Field(default_factory=list)
    #: Targets left out of the sums, and parts that could not be computed, with the reason.
    not_counted: list[str] = Field(default_factory=list)

    def value(self, key: str) -> float | None:
        return next((ln.value for ln in self.lines if ln.key == key), None)


def _standing(basis: Basis, statements: frozenset[str] | None) -> str:
    """Who stands behind a figure. It is the owner's only when its statement is on record."""
    if not basis.owner_confirmed:
        who = f"agent {basis.status.value}"
    elif statements is None:
        who = f"cited as the owner's, {basis.confirmed_by} not looked up: no project was given"
    elif basis.confirmed_by in statements:
        who = f"owner, {basis.confirmed_by}"
    else:
        who = f"cited as the owner's, {basis.confirmed_by} is not an owner statement on record"
    return f"{who}; source: {basis.source}"


def _smallest(t: SpaceTarget) -> float:
    """The owner's minimum, or the planning size where the owner gave none."""
    return t.min_area_m2 if t.min_area_m2 is not None else t.planning_area_m2.value


def _grid_area(t: SpaceTarget, wall_share: float) -> float:
    """A room's smallest area to the grid lines: walls are added to a clear size."""
    if t.area_basis is AreaBasis.GRID:
        return _smallest(t)
    return _smallest(t) / (1.0 - wall_share)


class _Sheet:
    def __init__(self, targets: DesignTargets, statements: frozenset[str] | None):
        self.targets = targets
        self.statements = statements
        self.sheet = FeasibilitySheet(project_id=targets.project_id)

    def line(self, key: str, label: str, value: float, unit: str, how: str) -> float:
        value = round(value, 4 if unit == "share" else 1)
        self.sheet.lines.append(SheetLine(key=key, label=label, value=value, unit=unit, how=how))
        return value

    def conflict(self, key: str, involves: list[str], message: str) -> None:
        self.sheet.conflicts.append(Conflict(key=key, involves=involves, message=message))

    def assumed(self, name: str, a: Assumed, unit: str) -> float:
        standing = _standing(a.basis, self.statements)
        self.sheet.based_on.append(f"{name} = {a.value:g} {unit} ({standing})")
        return a.value

    def limit(self, quantity: Quantity, side: str) -> float | None:
        lim = self.targets.site_limit(quantity)
        value = getattr(lim, side) if lim is not None else None
        if value is None:
            self.sheet.not_counted.append(f"no {side} limit on {quantity.value}: not compared")
            return None
        word = "at most" if side == "max" else "at least"
        standing = _standing(lim.basis, self.statements)
        self.sheet.based_on.append(f"{quantity.value} {word} {value:g} ({standing})")
        return value


def feasibility(
    targets: DesignTargets,
    precedents: tuple[StudyExport, ...] | list[StudyExport] = (),
    statement_ids: frozenset[str] | None = None,
) -> FeasibilitySheet:
    """Lower bounds for floor area and land use from the targets, the conflicts they show,
    and whether any of ``precedents`` (studies on record) meets the site limits together.

    ``statement_ids`` are the owner statements on record: a figure is shown as the owner's
    only when it cites one of them."""
    s = _Sheet(targets, statement_ids)
    _sums(s)
    _precedents(s, list(precedents))
    return s.sheet


def _sums(s: _Sheet) -> None:
    targets = s.targets
    if targets.assumptions is None:
        s.sheet.not_counted.append("no planning assumptions in the targets: nothing computed")
        return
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


def _precedents(s: _Sheet, exports: list[StudyExport]) -> None:
    limits = s.targets.site_limits
    if not exports:
        s.sheet.not_counted.append("no study on record was given: the limits are untested")
        return
    for export in exports:
        values = M.quantities(export, M.site_parcel(export, s.targets))
        other_parcel = M.parcel_matches(export, s.targets) is False
        s.sheet.precedents.append(
            Precedent(
                study_id=export.study_id,
                values={
                    lim.quantity.value: values[lim.quantity]
                    for lim in limits
                    if lim.quantity in values
                },
                misses=[
                    *(["parcel"] if other_parcel else []),
                    *(
                        lim.quantity.value
                        for lim in limits
                        if lim.quantity in values
                        and not M.in_range(values[lim.quantity], lim.min, lim.max)
                    ),
                ],
                not_reported=[lim.quantity.value for lim in limits if lim.quantity not in values],
            )
        )
    if limits and not any(p.meets_all for p in s.sheet.precedents):
        s.sheet.unproven = (
            f"None of the {len(exports)} studies on record meets all the site limits together. "
            "Treat the limits as untested: do not promise them before a study meets them."
        )


def _sized(s: _Sheet, place: TargetPlace) -> list[SpaceTarget]:
    """Required targets with a minimum or a planning area; the others are named as left out.

    Outdoors only terraces, paving and stairs take land from the lawn: a target that asks
    for lawn, planting or a green roof is left out of the paving sum."""
    out, planned = [], []
    for t in s.targets.spaces:
        if t.place is not place:
            continue
        if t.surface is not None and t.surface not in HARD_OUTDOOR:
            s.sheet.not_counted.append(f"{t.id}: {t.surface.value}, not paving")
        elif not t.required:
            s.sheet.not_counted.append(f"{t.id}: not required")
        elif t.min_area_m2 is None and t.planning_area_m2 is None:
            s.sheet.not_counted.append(f"{t.id}: no minimum area given")
        else:
            out.append(t)
            if t.min_area_m2 is None:
                planned.append(t)
    if planned:
        s.sheet.based_on.append(
            f"{place.value} sizes assumed where the owner gave none: "
            + ", ".join(f"{t.id} {t.planning_area_m2.value:g} m²" for t in planned)
            + " (each with its source in the targets file)"
        )
    return out


def _floor_area(s: _Sheet, indoor: list[SpaceTarget], wall: float, circ: float) -> None:
    clear = sum(_smallest(t) for t in indoor if t.area_basis is AreaBasis.CLEAR)
    grid_given = sum(_smallest(t) for t in indoor if t.area_basis is AreaBasis.GRID)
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
    if limit <= 0:
        s.conflict(
            "floor_area",
            [Quantity.GROSS_FLOOR_AREA_M2.value, *(t.id for t in indoor)],
            f"The floor-area limit is {limit:g} m²: no room fits.",
        )
        return
    left = s.line(
        "circulation_share_left",
        "Share left for halls, stairs and lift at the floor-area limit",
        1.0 - rooms / limit,
        "share",
        f"1 - {rooms:g} / {limit:g}",
    )
    s.line(
        "floor_area_slack_m2",
        "Floor area left at the limit with every room at its smallest and the least circulation",
        limit - gross,
        "m²",
        f"{limit:g} - {gross:g}",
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
        sum(_smallest(t) for t in outdoor),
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
