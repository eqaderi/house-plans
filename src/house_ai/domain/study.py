"""Design studies: the owner's targets, the data file a study hands in, and the judge's report.

A design study is an exploratory, hand-made design (ADR 0036). It is not the canonical
:class:`~house_ai.domain.model.HouseModel` and passes no gate. Three records make it
checkable by code its author does not write:

- :class:`DesignTargets`: one typed list of the owner's limits. Every entry says where
  it comes from and whether the owner confirmed it.
- :class:`StudyExport`: the polygons of one study, per level, plus the few numbers the
  judge cannot measure from polygons, labelled as reported by the author.
- :class:`StudyReport`: what ``house_ai.study`` measured and how each check ended.
"""

from __future__ import annotations

import hashlib
from enum import StrEnum

from pydantic import Field, model_validator

from .base import SCHEMA_VERSION, Id, NonNegativeFloat, PositiveFloat, StrictModel
from .epistemics import ClaimStatus, Epistemic
from .geometry import Polygon2D


class Quantity(StrEnum):
    """A number about a whole study. The judge measures the first group from polygons;
    the second group can only be reported by the study's author."""

    GROSS_FLOOR_AREA_M2 = "gross_floor_area_m2"
    BUILDING_COVER_M2 = "building_cover_m2"
    BUILT_AND_PAVED_M2 = "built_and_paved_m2"
    BUILT_AND_PAVED_SHARE = "built_and_paved_share"
    LAWN_M2 = "lawn_m2"
    PLANTED_M2 = "planted_m2"
    #: Floor that is no room: halls, stairs, lifts and shafts.
    CIRCULATION_M2 = "circulation_m2"
    CIRCULATION_SHARE = "circulation_share"
    ROOM_COUNT = "room_count"

    CUT_M3 = "cut_m3"
    FILL_M3 = "fill_m3"
    RETAINING_WALL_M = "retaining_wall_m"


#: Quantities only the author can supply; the judge labels them ``inferred``.
REPORTED_QUANTITIES = frozenset({Quantity.CUT_M3, Quantity.FILL_M3, Quantity.RETAINING_WALL_M})

#: Unit of each quantity, for report rows.
QUANTITY_UNITS: dict[Quantity, str] = {
    Quantity.GROSS_FLOOR_AREA_M2: "m²",
    Quantity.BUILDING_COVER_M2: "m²",
    Quantity.BUILT_AND_PAVED_M2: "m²",
    Quantity.BUILT_AND_PAVED_SHARE: "share",
    Quantity.LAWN_M2: "m²",
    Quantity.PLANTED_M2: "m²",
    Quantity.CIRCULATION_M2: "m²",
    Quantity.CIRCULATION_SHARE: "share",
    Quantity.ROOM_COUNT: "rooms",
    Quantity.CUT_M3: "m³",
    Quantity.FILL_M3: "m³",
    Quantity.RETAINING_WALL_M: "m",
}

#: Quantities a later study may not raise against the one it revises, and may not lower.
MAY_NOT_RISE = (
    Quantity.GROSS_FLOOR_AREA_M2,
    Quantity.BUILT_AND_PAVED_M2,
    Quantity.ROOM_COUNT,
    Quantity.CIRCULATION_M2,
    Quantity.CUT_M3,
    Quantity.RETAINING_WALL_M,
)
MAY_NOT_SHRINK = (Quantity.LAWN_M2,)

#: The export's parcel may differ from the targets' parcel area by this share of it.
PARCEL_AREA_TOLERANCE = 0.005
#: A space labelled ``shaft`` above this area (m²) is judged as a room: a riser or a duct
#: is smaller than a place a person can stand in.
SHAFT_MAX_M2 = 1.0


class SpaceKind(StrEnum):
    #: A room: it must answer to a space target.
    ROOM = "room"
    #: Hall, lobby, stair or lift: counted in the circulation share.
    CIRCULATION = "circulation"
    #: Riser or duct shaft: floor that is no room, counted with the circulation. Shafts
    #: that touch are one piece, and a piece above ``SHAFT_MAX_M2`` is judged as a room.
    SHAFT = "shaft"


class OutdoorKind(StrEnum):
    #: A slab or deck at any level: terrace, balcony, roof terrace, pergola floor.
    TERRACE = "terrace"
    #: Paving on the ground: court, path, landing.
    PAVED = "paved"
    STAIR = "stair"
    #: Grass on the ground.
    LAWN = "lawn"
    #: Other planted or natural ground: bank, bed.
    PLANTED = "planted"
    #: Planting on a roof of the building; it is not land.
    GREEN_ROOF = "green_roof"


#: Outdoor kinds that cover the ground with something hard.
HARD_OUTDOOR = frozenset({OutdoorKind.TERRACE, OutdoorKind.PAVED, OutdoorKind.STAIR})


# --------------------------------------------------------------------- targets
class Basis(StrictModel):
    """Where a target comes from and who stands behind it.

    An agent writes ``inference`` (or ``assumption`` for a planning figure). The
    entry is the owner's (``preference``) only with the id of a recorded owner
    statement that confirms it.
    """

    source: str = Field(min_length=1)
    status: Epistemic = Epistemic.INFERENCE
    confirmed_by: Id | None = None
    note: str | None = None

    @model_validator(mode="after")
    def _honest(self) -> Basis:
        allowed = {Epistemic.INFERENCE, Epistemic.ASSUMPTION, Epistemic.PREFERENCE}
        if self.status not in allowed:
            raise ValueError(
                f"a target is an inference, an assumption or a preference, not {self.status.value}"
            )
        if self.status is Epistemic.PREFERENCE and self.confirmed_by is None:
            raise ValueError(
                "a target marked as the owner's preference must cite the owner "
                "statement in confirmed_by"
            )
        if self.status is not Epistemic.PREFERENCE and self.confirmed_by is not None:
            raise ValueError("confirmed_by is set but the status is not preference")
        return self

    @property
    def owner_confirmed(self) -> bool:
        return self.status is Epistemic.PREFERENCE


class SiteLimit(StrictModel):
    """A lower and/or upper limit on one quantity of the whole study."""

    quantity: Quantity
    min: float | None = None
    max: float | None = None
    basis: Basis

    @model_validator(mode="after")
    def _ordered(self) -> SiteLimit:
        if self.min is None and self.max is None:
            raise ValueError(f"limit on {self.quantity.value} has neither min nor max")
        if self.min is not None and self.max is not None and self.min > self.max:
            raise ValueError(
                f"limit on {self.quantity.value}: min {self.min} is above max {self.max}"
            )
        return self


class Assumed(StrictModel):
    """A planning figure used by the feasibility sheet, with its basis."""

    value: NonNegativeFloat
    basis: Basis


class SiteParcel(StrictModel):
    """The parcel every study of the project is measured on, in the studies' plan frame.

    It comes from the site record, not from a study: the judge measures land on this
    polygon and fails an export that draws another one.
    """

    polygon: Polygon2D
    #: The plan frame in words; exports of the project use the same one.
    frame: str = Field(min_length=1)
    basis: Basis


class WallTake(StrictModel):
    """Where a room's inner wall faces lie, in metres inside its grid outline: no nearer
    than ``min_m`` and no farther than ``max_m``. An open side has no wall and lies at 0.

    The judge uses a clear polygon only where it cannot help the study: against a maximum,
    the clear floor counts at least the grid polygon shrunk by ``max_m``; against a
    minimum and for a rectangle, only the clear floor at least ``min_m`` inside the outline."""

    min_m: NonNegativeFloat
    max_m: PositiveFloat
    basis: Basis

    @model_validator(mode="after")
    def _ordered(self) -> WallTake:
        if self.min_m > self.max_m:
            raise ValueError(f"wall take: min {self.min_m} is above max {self.max_m}")
        return self


class TargetPlace(StrEnum):
    INDOOR = "indoor"
    OUTDOOR = "outdoor"


class AreaBasis(StrEnum):
    #: Floor inside the wall faces.
    CLEAR = "clear"
    #: To the grid lines the study draws its rooms on (walls included).
    GRID = "grid"


class SpaceTarget(StrictModel):
    """One room or outdoor place the owner asked for.

    The area range is for all spaces mapped to the target together: their areas are
    added before the comparison, so splitting a room in two does not get around a maximum.
    """

    id: Id
    name: str = Field(min_length=1)
    place: TargetPlace = TargetPlace.INDOOR
    #: Key of the level the space must be on; ``None`` leaves it free.
    level: Id | None = None
    #: The most spaces that may answer to this target.
    max_count: int = Field(default=1, ge=1)
    #: A required target with no space mapped to it fails.
    required: bool = True
    #: For an outdoor target: the kind of surface that may answer it; ``None`` allows any.
    surface: OutdoorKind | None = None
    #: The floor every size of this target is measured on.
    area_basis: AreaBasis = AreaBasis.CLEAR
    min_area_m2: PositiveFloat | None = None
    max_area_m2: PositiveFloat | None = None
    #: A rectangle (metres), sides along the frame's axes, that must fit inside one mapped
    #: space, on the floor ``area_basis`` names.
    min_rectangle_m: tuple[PositiveFloat, PositiveFloat] | None = None
    #: A size for the feasibility sheet's sums where the owner gave no minimum. Never a limit:
    #: the judge does not read it.
    planning_area_m2: Assumed | None = None
    basis: Basis

    @model_validator(mode="after")
    def _ordered(self) -> SpaceTarget:
        if (
            self.min_area_m2 is not None
            and self.max_area_m2 is not None
            and self.min_area_m2 > self.max_area_m2
        ):
            raise ValueError(
                f"target {self.id}: min area {self.min_area_m2} is above max {self.max_area_m2}"
            )
        if self.min_area_m2 is not None and self.planning_area_m2 is not None:
            raise ValueError(
                f"target {self.id}: has a minimum area, so it takes no planning area as well"
            )
        if self.surface is not None and self.place is not TargetPlace.OUTDOOR:
            raise ValueError(f"target {self.id}: only an outdoor target names a surface")
        return self


class PlanningAssumptions(StrictModel):
    """Figures the feasibility sheet needs and no target states."""

    #: Share of a room's grid area taken by walls: clear = grid x (1 - wall_share).
    wall_share: Assumed
    #: Lowest share of the gross floor area that halls, stairs and lifts took in a
    #: comparable design.
    circulation_share_min: Assumed
    #: Land that can be neither built on nor lawn (boundary strips, banks), m².
    unusable_land_m2: Assumed

    @model_validator(mode="after")
    def _shares(self) -> PlanningAssumptions:
        for name in ("wall_share", "circulation_share_min"):
            if getattr(self, name).value >= 1:
                raise ValueError(f"{name} is a share below 1")
        return self


class GrowthAllowance(StrictModel):
    """The owner allows one quantity of one study to pass the value of the study it
    revises, up to ``limit`` (down to ``limit`` for a quantity that may not shrink).
    Only the owner can allow it, and only for the study named."""

    #: The study the owner allowed it for; it does not carry over to a later round.
    study_id: Id
    quantity: Quantity
    limit: float
    basis: Basis

    @model_validator(mode="after")
    def _owner_only(self) -> GrowthAllowance:
        if self.quantity not in (*MAY_NOT_RISE, *MAY_NOT_SHRINK):
            raise ValueError(
                f"no growth rule covers {self.quantity.value}, so it takes no allowance"
            )
        if not self.basis.owner_confirmed:
            raise ValueError(
                f"a growth allowance for {self.quantity.value} needs an owner statement "
                "(status preference)"
            )
        return self


class DesignTargets(StrictModel):
    """The owner's limits for design studies of one project."""

    schema_version: str = SCHEMA_VERSION
    project_id: Id
    notes: str | None = None
    #: Area of the parcel, m², for the feasibility sheet and the judge's parcel check.
    parcel_area_m2: Assumed | None = None
    #: The parcel itself; with it the judge measures land on this polygon.
    parcel: SiteParcel | None = None
    #: Where a room's inner wall faces lie; with it a clear polygon is held to the grid polygon.
    wall_take: WallTake | None = None
    site_limits: list[SiteLimit] = Field(default_factory=list)
    spaces: list[SpaceTarget] = Field(default_factory=list)
    assumptions: PlanningAssumptions | None = None
    growth_allowances: list[GrowthAllowance] = Field(default_factory=list)

    @model_validator(mode="after")
    def _unique(self) -> DesignTargets:
        _no_repeats([t.id for t in self.spaces], "space target")
        _no_repeats([lim.quantity.value for lim in self.site_limits], "site limit on")
        _no_repeats(
            [f"{g.quantity.value} in {g.study_id}" for g in self.growth_allowances],
            "growth allowance for",
        )
        if self.parcel_area_m2 is not None:
            area = self.parcel_area_m2.value
            if area <= 0:
                raise ValueError("parcel_area_m2 must be above 0")
            if self.parcel is not None:
                drawn = self.parcel.polygon.area_m2
                if abs(drawn - area) > PARCEL_AREA_TOLERANCE * area:
                    raise ValueError(
                        f"parcel polygon is {drawn:.2f} m² and parcel_area_m2 says {area:g}"
                    )
        return self

    def bases(self) -> list[tuple[str, Basis]]:
        """Every basis in the file with the entry it stands behind, so none goes unread."""
        out = [(f"site limit {lim.quantity.value}", lim.basis) for lim in self.site_limits]
        for t in self.spaces:
            out.append((f"space {t.id}", t.basis))
            if t.planning_area_m2 is not None:
                out.append((f"space {t.id} planning area", t.planning_area_m2.basis))
        if self.parcel_area_m2 is not None:
            out.append(("parcel_area_m2", self.parcel_area_m2.basis))
        if self.parcel is not None:
            out.append(("parcel", self.parcel.basis))
        if self.wall_take is not None:
            out.append(("wall_take", self.wall_take.basis))
        if self.assumptions is not None:
            for name in ("wall_share", "circulation_share_min", "unusable_land_m2"):
                out.append((f"assumption {name}", getattr(self.assumptions, name).basis))
        out += [
            (f"growth allowance {g.quantity.value} for {g.study_id}", g.basis)
            for g in self.growth_allowances
        ]
        return out

    def site_limit(self, quantity: Quantity) -> SiteLimit | None:
        return next((lim for lim in self.site_limits if lim.quantity is quantity), None)


# ---------------------------------------------------------------------- export
class StudySpace(StrictModel):
    id: Id
    name: str = Field(min_length=1)
    kind: SpaceKind = SpaceKind.ROOM
    #: To the grid lines; the spaces of a level tile its floor plate.
    polygon: Polygon2D
    #: Floor inside the wall faces, when the study knows its wall thicknesses.
    clear_polygon: Polygon2D | None = None
    #: Id of the space target this space answers to.
    target: Id | None = None


class StudyOutdoor(StrictModel):
    id: Id
    name: str = Field(min_length=1)
    kind: OutdoorKind
    polygon: Polygon2D
    #: Height of the surface (m, the levels' datum). The judge tests the surface against the
    #: indoor floor of every level at this height and at its own level's height.
    level_m: float | None = None
    target: Id | None = None


class StudyLevel(StrictModel):
    key: Id
    name: str = Field(min_length=1)
    floor_level_m: float
    spaces: list[StudySpace] = Field(default_factory=list)
    outdoor: list[StudyOutdoor] = Field(default_factory=list)


class ReportedQuantity(StrictModel):
    """A number the study's own code produced and the judge cannot re-measure."""

    quantity: Quantity
    value: NonNegativeFloat
    note: str | None = None

    @model_validator(mode="after")
    def _reportable(self) -> ReportedQuantity:
        if self.quantity not in REPORTED_QUANTITIES:
            raise ValueError(
                f"{self.quantity.value} is measured by the judge and cannot be reported "
                "by the author"
            )
        return self


class StudyExport(StrictModel):
    """The data file one design study (or one option of it) hands to the judge."""

    schema_version: str = SCHEMA_VERSION
    study_id: Id
    title: str = Field(min_length=1)
    #: What wrote this file, e.g. the export script and the study folder.
    source: str = Field(min_length=1)
    #: The study's plan frame in words; all coordinates are metres in it.
    frame: str = Field(min_length=1)
    #: Id of the study this one revises (a fix round, a next version); the judge then
    #: wants that study's export as the previous one.
    revises: Id | None = None
    #: The parcel as the study draws it. The judge compares it with the targets' parcel.
    parcel: Polygon2D
    levels: list[StudyLevel] = Field(min_length=1)
    reported: list[ReportedQuantity] = Field(default_factory=list)

    @model_validator(mode="after")
    def _unique(self) -> StudyExport:
        _no_repeats([lv.key for lv in self.levels], "level")
        _no_repeats(
            [x.id for lv in self.levels for x in (*lv.spaces, *lv.outdoor)], "space or outdoor"
        )
        _no_repeats([r.quantity.value for r in self.reported], "reported")
        if self.revises == self.study_id:
            raise ValueError(f"study {self.study_id} cannot revise itself")
        return self

    def digest(self) -> str:
        """SHA-256 of the export's content, so a reviewer can name the export they saw."""
        return hashlib.sha256(self.model_dump_json().encode("utf-8")).hexdigest()

    def reported_value(self, quantity: Quantity) -> float | None:
        return next((r.value for r in self.reported if r.quantity is quantity), None)


# ---------------------------------------------------------------------- report
class CheckStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    NOT_CHECKED = "not_checked"


class CheckCode(StrEnum):
    """Every kind of check the judge makes. Each has a seeded twin in the tests."""

    PARCEL = "parcel"
    SPACES_OVERLAP = "spaces_overlap"
    OUTSIDE_PARCEL = "outside_parcel"
    OUTDOOR_MISPLACED = "outdoor_misplaced"
    CLEAR_OUTSIDE_GRID = "clear_outside_grid"
    WALL_TAKE = "wall_take"
    UNKNOWN_TARGET = "unknown_target"
    WRONG_KIND = "wrong_kind"
    TARGET_SOURCE = "target_source"
    SITE_LIMIT = "site_limit"
    SPACE_AREA = "space_area"
    SPACE_CLEAR_RECTANGLE = "space_clear_rectangle"
    SPACE_COUNT = "space_count"
    SPACE_MISSING = "space_missing"
    SPACE_LEVEL = "space_level"
    SPACE_UNLISTED = "space_unlisted"
    PREVIOUS_STUDY = "previous_study"
    GROWTH = "growth"


class Measurement(StrictModel):
    quantity: Quantity
    value: float
    unit: str
    method: ClaimStatus


class StudyCheck(StrictModel):
    """One row of the judge's report. Every field is computed by the judge."""

    id: str = Field(min_length=1)
    code: CheckCode
    status: CheckStatus
    #: ``measured`` from the export's polygons as it labels them, or looked up in the
    #: project record; ``inferred`` when it rests on a number the author reported or on
    #: the room mapping alone; ``not_checked`` when the inputs lack what the check needs.
    method: ClaimStatus
    measured: float | None = None
    unit: str | None = None
    limit_min: float | None = None
    limit_max: float | None = None
    #: Where the limit comes from, and whether the owner confirmed it.
    limit_source: str | None = None
    limit_status: Epistemic | None = None
    confirmed_by: Id | None = None
    message: str = Field(min_length=1)

    @model_validator(mode="after")
    def _consistent(self) -> StudyCheck:
        not_checked = self.status is CheckStatus.NOT_CHECKED
        if not_checked != (self.method is ClaimStatus.NOT_CHECKED):
            raise ValueError(
                f"check {self.id}: status {self.status.value} with method {self.method.value}"
            )
        return self


class StudyReport(StrictModel):
    """The judge's report on one study export. Exploratory: it passes no gate."""

    schema_version: str = SCHEMA_VERSION
    study_id: Id
    project_id: Id
    previous_study_id: Id | None = None
    #: SHA-256 of the export judged and of the previous export, as ``StudyExport.digest``.
    export_sha256: str | None = None
    previous_sha256: str | None = None
    measurements: list[Measurement]
    #: Floor area of each level to the grid lines, m², by level key.
    floor_area_by_level_m2: dict[str, float] = Field(default_factory=dict)
    checks: list[StudyCheck]
    #: The one line a study must be shown with.
    result_line: str = Field(min_length=1)

    def count(self, status: CheckStatus) -> int:
        return sum(1 for c in self.checks if c.status is status)

    @property
    def failed(self) -> bool:
        return self.count(CheckStatus.FAIL) > 0


def _no_repeats(ids: list[str], what: str) -> None:
    seen: set[str] = set()
    for i in ids:
        if i in seen:
            raise ValueError(f"duplicate {what} {i}")
        seen.add(i)
