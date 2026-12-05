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

from enum import StrEnum
from typing import Annotated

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

Share = Annotated[float, Field(ge=0, lt=1)]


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
    area_basis: AreaBasis = AreaBasis.CLEAR
    min_area_m2: PositiveFloat | None = None
    max_area_m2: PositiveFloat | None = None
    #: An axis-aligned rectangle (metres) that must fit inside one mapped space.
    clear_rectangle_m: tuple[PositiveFloat, PositiveFloat] | None = None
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
    """The owner allows one quantity to pass the previous study's value, up to ``limit``
    (down to ``limit`` for a quantity that may not shrink). Only the owner can allow it."""

    quantity: Quantity
    limit: float
    basis: Basis

    @model_validator(mode="after")
    def _owner_only(self) -> GrowthAllowance:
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
    #: Area of the parcel, m², for the feasibility sheet.
    parcel_area_m2: Assumed | None = None
    site_limits: list[SiteLimit] = Field(default_factory=list)
    spaces: list[SpaceTarget] = Field(default_factory=list)
    assumptions: PlanningAssumptions | None = None
    growth_allowances: list[GrowthAllowance] = Field(default_factory=list)

    @model_validator(mode="after")
    def _unique(self) -> DesignTargets:
        _no_repeats([t.id for t in self.spaces], "space target")
        _no_repeats([lim.quantity.value for lim in self.site_limits], "site limit on")
        _no_repeats([g.quantity.value for g in self.growth_allowances], "growth allowance for")
        return self

    def site_limit(self, quantity: Quantity) -> SiteLimit | None:
        return next((lim for lim in self.site_limits if lim.quantity is quantity), None)


# ---------------------------------------------------------------------- export
class SpaceKind(StrEnum):
    #: A room: it must answer to a space target.
    ROOM = "room"
    #: Hall, lobby, stair or lift: counted in the circulation share.
    CIRCULATION = "circulation"
    #: Riser or duct shaft: floor area, no room.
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
        return self

    def reported_value(self, quantity: Quantity) -> float | None:
        return next((r.value for r in self.reported if r.quantity is quantity), None)


# ---------------------------------------------------------------------- report
class CheckStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    NOT_CHECKED = "not_checked"


class CheckCode(StrEnum):
    """Every kind of check the judge makes. Each has a seeded twin in the tests."""

    SPACES_OVERLAP = "spaces_overlap"
    OUTSIDE_PARCEL = "outside_parcel"
    CLEAR_OUTSIDE_GRID = "clear_outside_grid"
    UNKNOWN_TARGET = "unknown_target"
    TARGET_SOURCE = "target_source"
    SITE_LIMIT = "site_limit"
    SPACE_AREA = "space_area"
    SPACE_CLEAR_RECTANGLE = "space_clear_rectangle"
    SPACE_COUNT = "space_count"
    SPACE_MISSING = "space_missing"
    SPACE_LEVEL = "space_level"
    SPACE_UNLISTED = "space_unlisted"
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
    #: ``measured`` from the export's polygons, ``inferred`` when it rests on a number
    #: the author reported, ``not_checked`` when the export lacks what the check needs.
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
    measurements: list[Measurement]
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
