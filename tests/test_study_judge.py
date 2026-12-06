"""The judge (S13-05) and a seeded bad twin for every check it makes (S13-06).

The clean study and its targets are in tests/study_twins.py. Each seed changes one thing
in a copy and names the row that must FAIL with the exact measured value.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import pytest

from house_ai.domain.epistemics import ClaimStatus, Epistemic
from house_ai.domain.study import CheckCode, CheckStatus, StudyReport
from house_ai.study import judge

from . import study_twins as T

STATEMENTS = frozenset({"stmt-001", "stmt-002"})


@dataclass
class Case:
    """One seeded study: the documents, and the row that must fail."""

    export: dict = field(default_factory=T.export_doc)
    targets: dict = field(default_factory=T.targets_doc)
    previous: dict | None = None
    statements: frozenset[str] | None = None

    def report(self) -> StudyReport:
        previous = T.export(self.previous) if self.previous is not None else None
        return judge(T.export(self.export), T.targets(self.targets), previous, self.statements)


def _row(report: StudyReport, id_: str):
    rows = [c for c in report.checks if c.id == id_]
    assert len(rows) == 1, f"{id_}: {[c.id for c in report.checks]}"
    return rows[0]


def _limit(doc: dict, quantity: str) -> dict:
    return next(lim for lim in doc["site_limits"] if lim["quantity"] == quantity)


# ---------------------------------------------------------------- the clean twin
def test_the_clean_twin_passes_every_row():
    report = Case().report()
    assert [(c.id, c.status.value) for c in report.checks if c.status is not CheckStatus.PASS] == []
    assert [c.id for c in report.checks] == [
        "export.parcel",
        "export.overlap.ground",
        "export.overlap.upper",
        "export.inside_parcel",
        "export.outdoor",
        "export.clear_inside_grid",
        "export.clear_floor",
        "export.targets_known",
        "export.answers",
        "targets.sources",
        "site.gross_floor_area_m2",
        "site.lawn_m2",
        "site.built_and_paved_share",
        "site.circulation_share",
        "site.cut_m3",
        "space.living.present",
        "space.living.count",
        "space.living.level",
        "space.living.area",
        "space.living.rectangle",
        "space.kitchen.present",
        "space.kitchen.count",
        "space.kitchen.level",
        "space.kitchen.area",
        "space.bedroom.present",
        "space.bedroom.count",
        "space.bedroom.level",
        "space.bedroom.area",
        "space.terrace.present",
        "space.terrace.count",
        "space.terrace.area",
        "space.terrace.rectangle",
        "program.unlisted",
    ]
    assert report.failed is False
    assert report.result_line == (
        "twin: 0 FAIL, 33 pass, 0 not checked. Limits: 0 confirmed by the owner, "
        "11 agent inferences. Growth: not checked (no previous study given). "
        "Exploratory study: size, garden, rooms and growth only; no engineering check."
    )
    assert report.floor_area_by_level_m2 == {"ground": 80.0, "upper": 60.0}
    assert (report.study_id, report.project_id, report.previous_study_id) == (
        "twin", "twin-house", None,
    )  # fmt: skip


def test_rows_carry_the_measured_value_the_limit_and_where_the_limit_comes_from():
    report = Case().report()
    lawn = _row(report, "site.lawn_m2")
    assert (lawn.measured, lawn.unit, lawn.limit_min, lawn.limit_max) == (96.0, "m²", 90.0, None)
    assert (lawn.limit_source, lawn.limit_status, lawn.confirmed_by) == (
        "rule b", Epistemic.INFERENCE, None,
    )  # fmt: skip
    assert lawn.method is ClaimStatus.MEASURED
    assert lawn.message == (
        "lawn_m2 is 96 m², within the limit of at least 90 m² "
        "(agent inference, not confirmed by the owner; source: rule b)"
    )
    cut = _row(report, "site.cut_m3")
    assert (cut.measured, cut.method) == (120.0, ClaimStatus.INFERRED)
    assert "(the author's number, not re-measured)" in cut.message
    bedrooms = _row(report, "space.bedroom.area")
    assert (bedrooms.measured, bedrooms.limit_min, bedrooms.limit_max) == (33.12, 30.0, 34.0)
    assert bedrooms.message.startswith("Bedrooms: 33.12 m² (clear floor), within 30 to 34 m²")
    assert _row(report, "space.terrace.area").message.startswith(
        "Terrace: 15 m² (outline), within at least 12 m²"
    )


def test_a_row_says_whether_it_was_measured_or_rests_on_what_the_author_declared():
    """Geometry and the statement record are measured; labels and the room mapping are not."""
    methods = {c.id: c.method for c in Case().report().checks}
    declared = {i for i, m in methods.items() if m is ClaimStatus.INFERRED}
    assert declared == {
        "export.targets_known",
        "export.answers",
        "site.cut_m3",
        "program.unlisted",
        *(f"space.{t}.{row}" for t in ("living", "kitchen", "bedroom", "terrace")
          for row in ("present", "count")),
        *(f"space.{t}.level" for t in ("living", "kitchen", "bedroom")),
    }  # fmt: skip
    assert {m for i, m in methods.items() if i not in declared} == {ClaimStatus.MEASURED}


def test_an_owner_confirmed_limit_is_shown_as_the_owners_and_counted():
    case = Case(statements=STATEMENTS)
    _limit(case.targets, "lawn_m2")["basis"] = T.owner("rule b", "stmt-002")
    report = case.report()
    lawn = _row(report, "site.lawn_m2")
    assert (lawn.limit_status, lawn.confirmed_by) == (Epistemic.PREFERENCE, "stmt-002")
    assert lawn.message.endswith("(owner's limit, stmt-002; source: rule b)")
    assert "Limits: 1 confirmed by the owner, 10 agent inferences." in report.result_line
    assert _row(report, "targets.sources").message == (
        "every cited owner statement is on record: stmt-002"
    )


# ------------------------------------------------------------- the seeded twins
def _another_parcel(c: Case):
    """The parcel drawn nine times too deep, and the lawn moved onto land that is not there."""
    c.export["parcel"] = T.rect(0, 0, 25, 180)
    T.space(c.export, "lawn")["polygon"] = T.rect(5, 100, 15, 110)
    return "export.parcel", 4000.0  # 25 x 180 less the real 25 x 20


def _terrace_in_the_living_room(c: Case):
    """The required terrace drawn on the living room's floor: it takes no land at all."""
    T.space(c.export, "terrace")["polygon"] = T.rect(2, 2, 5, 7)
    return "export.outdoor", 15.0


def _thin_clear(c: Case):
    """A 5 x 5 m kitchen drawn with a 16.1 m² clear polygon to pass 'at most 17 m² clear'.
    Its clear floor is at least 4.5 x 4.5 = 20.25 m²: walls take at most 0.25 m."""
    T.space(c.export, "living").update(T.room("living", (2, 2, 7, 7), "living"))
    T.space(c.export, "kitchen").update(T.room("kitchen", (7, 2, 12, 7), "kitchen"))
    T.space(c.export, "kitchen")["clear_polygon"] = T.rect(7.5, 2.5, 11.5, 6.525)
    return "export.clear_floor", 1.0


def _terrace_as_kitchen(c: Case):
    """No kitchen is drawn; a terrace is mapped to the kitchen target."""
    _no_kitchen(c)
    c.export["levels"][0]["outdoor"].append(
        T.outdoor("fake-kitchen", "terrace", (15, 2, 19, 6), "kitchen")
    )
    return "export.answers", 1.0


def _revises_another_study(c: Case):
    c.export["revises"] = "twin-before"
    c.previous = T.export_doc()
    c.previous["study_id"] = "twin-other"
    return "growth.previous", None


def _overlap(c: Case):
    T.space(c.export, "kitchen")["polygon"] = T.rect(7.5, 2, 12, 7)
    return "export.overlap.ground", 2.5


def _outside(c: Case):
    T.space(c.export, "path")["polygon"] = T.rect(-1, 10, 4, 14)
    return "export.inside_parcel", 4.0


def _clear_outside(c: Case):
    T.space(c.export, "kitchen")["clear_polygon"] = T.rect(8.2, 2.2, 12.3, 6.8)
    return "export.clear_inside_grid", 1.38


def _unknown_target(c: Case):
    T.space(c.export, "living")["target"] = "salon"
    return "export.targets_known", 1.0


def _false_confirmation(c: Case):
    _limit(c.targets, "lawn_m2")["basis"] = T.owner("rule b", "stmt-099")
    c.statements = STATEMENTS
    return "targets.sources", 1.0


def _too_big(c: Case):
    c.export["levels"][1]["spaces"].append(T.room("den", (12, 2, 15, 6), "bedroom"))
    return "site.gross_floor_area_m2", 152.0


def _split_kitchen(c: Case):
    """Living and kitchen split 5 m / 5 m: the kitchen is over its maximum."""
    T.space(c.export, "living").update(T.room("living", (2, 2, 7, 7), "living"))
    T.space(c.export, "kitchen").update(T.room("kitchen", (7, 2, 12, 7), "kitchen"))
    return "space.kitchen.area", 21.16


def _narrow_living(c: Case):
    _split_kitchen(c)
    return "space.living.rectangle", 0.0


def _extra_kitchen(c: Case):
    T.space(c.export, "bed-2")["target"] = "kitchen"
    return "space.kitchen.count", 2.0


def _no_kitchen(c: Case):
    T.space(c.export, "kitchen")["kind"] = "circulation"
    T.space(c.export, "kitchen")["target"] = None
    return "space.kitchen.present", 0.0


def _bedrooms_downstairs(c: Case):
    c.export["levels"][1]["key"] = "cellar"
    return "space.bedroom.level", 2.0


def _room_nobody_asked_for(c: Case):
    c.export["levels"][1]["spaces"].append(T.room("den", (2, 8, 6, 10), None))
    return "program.unlisted", 1.0


def _grown(c: Case):
    c.previous = T.export_doc()
    c.previous["study_id"] = "twin-before"
    c.export["levels"][1]["spaces"].append(T.room("den", (2, 8, 6, 10), "bedroom"))
    return "growth.gross_floor_area_m2", 148.0


SEEDS: dict[CheckCode, Callable[[Case], tuple[str, float | None]]] = {
    CheckCode.PARCEL: _another_parcel,
    CheckCode.SPACES_OVERLAP: _overlap,
    CheckCode.OUTSIDE_PARCEL: _outside,
    CheckCode.OUTDOOR_MISPLACED: _terrace_in_the_living_room,
    CheckCode.CLEAR_OUTSIDE_GRID: _clear_outside,
    CheckCode.WALL_TAKE: _thin_clear,
    CheckCode.UNKNOWN_TARGET: _unknown_target,
    CheckCode.WRONG_KIND: _terrace_as_kitchen,
    CheckCode.TARGET_SOURCE: _false_confirmation,
    CheckCode.SITE_LIMIT: _too_big,
    CheckCode.SPACE_AREA: _split_kitchen,
    CheckCode.SPACE_CLEAR_RECTANGLE: _narrow_living,
    CheckCode.SPACE_COUNT: _extra_kitchen,
    CheckCode.SPACE_MISSING: _no_kitchen,
    CheckCode.SPACE_LEVEL: _bedrooms_downstairs,
    CheckCode.SPACE_UNLISTED: _room_nobody_asked_for,
    CheckCode.PREVIOUS_STUDY: _revises_another_study,
    CheckCode.GROWTH: _grown,
}

#: Codes whose rows exist only when a previous export is given.
WITH_PREVIOUS = {CheckCode.GROWTH, CheckCode.PREVIOUS_STUDY}
#: Codes whose seeded row is not a FAIL itself: it says the drawing was not taken as drawn,
#: and the study FAILs on the rows measured without it.
NOT_A_FAIL = {CheckCode.WALL_TAKE: CheckStatus.NOT_CHECKED}


def test_every_check_the_judge_can_make_has_a_seeded_twin():
    assert set(SEEDS) == set(CheckCode)


@pytest.mark.parametrize("code", list(CheckCode), ids=lambda c: c.value)
def test_each_check_fails_on_its_seeded_twin_with_the_measured_value(code):
    case = Case()
    row_id, measured = SEEDS[code](case)
    report = case.report()
    row = _row(report, row_id)
    expected = NOT_A_FAIL.get(code, CheckStatus.FAIL)
    assert (row.code, row.status, row.measured) == (code, expected, measured)
    assert report.failed is True
    assert report.result_line.startswith(f"twin: {report.count(CheckStatus.FAIL)} FAIL, ")


@pytest.mark.parametrize("code", [c for c in CheckCode if c not in WITH_PREVIOUS],
                         ids=lambda c: c.value)  # fmt: skip
def test_the_same_row_passes_on_the_clean_twin(code):
    row_id, _ = SEEDS[code](Case())
    row = _row(Case(statements=STATEMENTS).report(), row_id)
    assert (row.code, row.status) == (code, CheckStatus.PASS)


# ------------------------------------------------------- messages and side rows
def test_the_seeded_rows_say_what_is_wrong_in_words():
    def message(seed):
        case = Case()
        row_id, _ = seed(case)
        return _row(case.report(), row_id).message

    assert message(_another_parcel) == (
        "the parcel drawn (4500.00 m²) is not the targets' parcel (500.00 m²): 4000.00 m² lies "
        "in one and not in the other. Land is measured on the targets' parcel"
    )
    assert message(_terrace_in_the_living_room) == (
        "outdoor surfaces drawn where they cannot be: terrace (on indoor floor of level ground, "
        "15.00 m²)"
    )
    assert message(_thin_clear) == (
        "not checked: these rooms' clear polygons are not taken as drawn, because wall faces "
        "lie 0.15 to 0.25 m inside the grid outline: kitchen (leaves out 4.15 m² of the floor "
        "at least 0.25 m inside its outline, notches and slits under 0.5 m filled). Their sizes "
        "are judged on the bounds instead (space rows)"
    )
    assert message(_terrace_as_kitchen) == (
        "spaces answer to a target they cannot be: fake-kitchen is an outdoor surface (terrace); "
        "kitchen is a room"
    )
    assert message(_revises_another_study) == (
        "the study says it revises twin-before; the previous export is twin-other"
    )
    assert message(_overlap) == ("level ground: spaces share floor: living and kitchen (2.50 m²)")
    assert message(_outside) == "reach past the parcel boundary: path (4.00 m²)"
    assert message(_clear_outside) == (
        "clear floor drawn outside the room's own outline: kitchen (1.38 m²)"
    )
    assert message(_unknown_target) == (
        "spaces answer to targets that are not in the targets file: salon"
    )
    assert message(_false_confirmation) == (
        "targets cite statements that are not owner statements on record: stmt-099"
    )
    assert message(_too_big) == (
        "gross_floor_area_m2 is 152 m², outside the limit of at most 150 m² "
        "(agent inference, not confirmed by the owner; source: rule a)"
    )
    assert message(_split_kitchen) == (
        "Kitchen: 21.16 m² (clear floor), outside 16 to 17 m² "
        "(agent inference, not confirmed by the owner; source: rule g)"
    )
    assert message(_narrow_living) == (
        "Living room: a 4.5 x 5.5 m rectangle (clear floor, sides along the frame's axes) "
        "fits in none of living "
        "(agent inference, not confirmed by the owner; source: rule f)"
    )
    assert message(_extra_kitchen) == (
        "Kitchen: 2 space(s) answer to it (kitchen, bed-2); at most 1 may"
    )
    assert message(_no_kitchen) == ("Kitchen: required, and no space in the export answers to it")
    assert message(_bedrooms_downstairs) == (
        "Bedrooms: must be on level upper; not there: bed-1, bed-2"
    )
    assert message(_room_nobody_asked_for) == (
        "rooms that answer to no target (a room nobody asked for needs the owner's word): den"
    )
    assert message(_grown) == (
        "gross_floor_area_m2 was 140 m² in twin-before and is 148 m² now; "
        "it may not rise without the owner's word"
    )


def test_splitting_a_room_in_two_does_not_get_around_its_maximum():
    case = Case()
    _extra_kitchen(case)
    area = _row(case.report(), "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 33.12)  # 16.56 + 16.56 against 17


def test_a_room_under_its_minimum_fails():
    case = Case()
    _split_kitchen(case)
    living = _row(case.report(), "space.living.area")
    assert (living.status, living.measured, living.limit_min) == (CheckStatus.FAIL, 21.16, 24.0)


def test_a_room_passed_off_as_a_hall_raises_the_circulation_share():
    case = Case()
    _no_kitchen(case)
    share = _row(case.report(), "site.circulation_share")
    assert (share.status, share.measured, share.limit_max) == (CheckStatus.FAIL, 0.5, 0.36)


def test_site_limits_on_each_side():
    case = Case()
    _limit(case.targets, "lawn_m2")["min"] = 96.01
    _limit(case.targets, "cut_m3")["max"] = 119.99
    _limit(case.targets, "built_and_paved_share")["max"] = 0.2139
    report = case.report()
    assert _row(report, "site.lawn_m2").status is CheckStatus.FAIL
    assert _row(report, "site.cut_m3").status is CheckStatus.FAIL
    assert _row(report, "site.cut_m3").method is ClaimStatus.INFERRED
    paved = _row(report, "site.built_and_paved_share")
    assert (paved.status, paved.measured) == (CheckStatus.FAIL, 0.214)
    assert report.count(CheckStatus.FAIL) == 3

    case = Case()
    _limit(case.targets, "lawn_m2")["min"] = 96.0
    _limit(case.targets, "cut_m3")["max"] = 120.0
    _limit(case.targets, "built_and_paved_share")["max"] = 0.214
    assert case.report().failed is False


# ----------------------------------------------------------------- not checked
def test_a_limit_on_a_number_the_export_does_not_report_is_not_checked():
    case = Case()
    case.export["reported"] = []
    row = _row(case.report(), "site.cut_m3")
    assert (row.status, row.method, row.measured) == (
        CheckStatus.NOT_CHECKED, ClaimStatus.NOT_CHECKED, None,
    )  # fmt: skip
    assert row.message == "not checked: the export reports no cut_m3"
    assert (row.limit_max, row.limit_source) == (150.0, "rule e")


def test_an_export_that_maps_no_room_leaves_the_room_checks_not_checked_in_view():
    case = Case()
    for lv in case.export["levels"]:
        for x in (*lv["spaces"], *lv["outdoor"]):
            x["target"] = None
    report = case.report()
    rooms = [c for c in report.checks if c.id.startswith(("space.", "program."))]
    assert [(c.id, c.status) for c in rooms] == [
        ("space.living.present", CheckStatus.NOT_CHECKED),
        ("space.kitchen.present", CheckStatus.NOT_CHECKED),
        ("space.bedroom.present", CheckStatus.NOT_CHECKED),
        ("space.terrace.present", CheckStatus.NOT_CHECKED),
        ("program.unlisted", CheckStatus.NOT_CHECKED),
    ]
    assert rooms[1].message == "not checked: Kitchen: the export maps no space to a target"
    assert (rooms[1].limit_source, rooms[1].code) == ("rule g", CheckCode.SPACE_MISSING)
    assert rooms[4].message == (
        "not checked: the export maps no space to a target, so no room was compared with the "
        "targets"
    )
    assert report.result_line == (
        "twin: 0 FAIL, 15 pass, 5 not checked. Limits: 0 confirmed by the owner, "
        "11 agent inferences. Growth: not checked (no previous study given). "
        "Rooms: not compared with the targets (the export maps none). "
        "Exploratory study: size, garden, rooms and growth only; no engineering check."
    )
    # An optional target makes no row here either; one mapped space brings the FAILs back.
    case.targets["spaces"].append(
        {"id": "sauna", "name": "Sauna", "required": False, "basis": T.inferred("rule l")}
    )
    assert [c.id for c in case.report().checks if "sauna" in c.id] == []
    T.space(case.export, "living")["target"] = "living"
    report = case.report()
    assert [c.id for c in report.checks if c.status is CheckStatus.FAIL] == [
        "space.kitchen.present",
        "space.bedroom.present",
        "space.terrace.present",
        "program.unlisted",
    ]
    assert "Rooms:" not in report.result_line


def test_a_room_sized_on_clear_floor_with_no_clear_polygon_is_not_checked():
    """6 x 5 m to the grid lines, walls 0.15 to 0.25 m: the clear floor is 5.5 x 4.5 = 24.75
    to 5.7 x 4.7 = 26.79 m², inside 24 to 28, so the bounds show no miss and no pass."""
    case = Case()
    T.space(case.export, "living").pop("clear_polygon")
    report = case.report()
    area, rectangle = _row(report, "space.living.area"), _row(report, "space.living.rectangle")
    assert (area.status, rectangle.status) == (CheckStatus.NOT_CHECKED, CheckStatus.NOT_CHECKED)
    assert area.message == (
        "not checked: Living room is sized on clear floor and living gives no clear polygon; "
        "within the wall faces' bounds its clear floor is 24.75 to 26.79 m², which may meet "
        "24 to 28 m² (agent inference, not confirmed by the owner; source: rule f)"
    )
    assert rectangle.message == (
        "not checked: Living room is sized on clear floor and living gives no clear polygon; "
        "within the wall faces' bounds a 4.5 x 5.5 m rectangle may fit in living"
    )
    # Without the bounds nothing at all can be said.
    case.targets["wall_take"] = None
    report = case.report()
    for id_ in ("space.living.area", "space.living.rectangle"):
        assert _row(report, id_).message == (
            "not checked: Living room is sized on clear floor and living gives no clear polygon"
        )
    case.targets = T.targets_doc()
    # Sized to the grid lines instead, the same room is measured: 6 x 5 m.
    case.targets["spaces"][0].update(area_basis="grid", min_area_m2=29.0, max_area_m2=31.0)
    area = _row(case.report(), "space.living.area")
    assert (area.status, area.measured) == (CheckStatus.PASS, 30.0)


def test_with_no_clear_polygon_anywhere_the_clear_check_is_not_checked():
    case = Case()
    for lv in case.export["levels"]:
        for s in lv["spaces"]:
            s.pop("clear_polygon", None)
    report = case.report()
    for id_ in ("export.clear_inside_grid", "export.clear_floor"):
        row = _row(report, id_)
        assert (row.status, row.message) == (
            CheckStatus.NOT_CHECKED,
            "not checked: no space in the export gives a clear polygon",
        )


def test_every_space_of_a_target_must_give_a_clear_polygon_not_only_the_first():
    case = Case()
    T.space(case.export, "bed-2").pop("clear_polygon")
    row = _row(case.report(), "space.bedroom.area")
    assert (row.status, row.message) == (
        CheckStatus.NOT_CHECKED,
        "not checked: Bedrooms is sized on clear floor and bed-2 gives no clear polygon; within "
        "the wall faces' bounds its clear floor is 32.31 to 33.95 m², which may meet 30 to 34 m² "
        "(agent inference, not confirmed by the owner; source: rule h)",
    )  # bed-1 as drawn, 16.56 m²; bed-2 15.75 (4.5 x 3.5) to 17.39 (4.7 x 3.7)


def test_a_cited_owner_statement_cannot_be_looked_up_without_a_project():
    case = Case()
    _limit(case.targets, "lawn_m2")["basis"] = T.owner("rule b", "stmt-002")
    row = _row(case.report(), "targets.sources")
    assert row.status is CheckStatus.NOT_CHECKED
    assert row.message == (
        "not checked: targets cite stmt-002 as the owner's confirmation, and no project was "
        "given to look the statements up in; none counts as the owner's"
    )


def test_an_optional_target_nobody_answers_makes_no_row():
    case = Case()
    case.targets["spaces"].append(
        {"id": "sauna", "name": "Sauna", "required": False, "basis": T.inferred("rule l")}
    )
    assert [c.id for c in case.report().checks if "sauna" in c.id] == []


# -------------------------------------------------------------------- no growth
def _before(case: Case) -> None:
    case.previous = T.export_doc()
    case.previous["study_id"] = "twin-before"


def test_an_unchanged_study_passes_the_no_growth_rule():
    case = Case()
    _before(case)
    report = case.report()
    growth = [
        (c.id, c.status.value, c.measured) for c in report.checks if c.code is CheckCode.GROWTH
    ]
    assert growth == [
        ("growth.gross_floor_area_m2", "pass", 140.0),
        ("growth.built_and_paved_m2", "pass", 107.0),
        ("growth.room_count", "pass", 4.0),
        ("growth.circulation_m2", "pass", 50.0),
        ("growth.cut_m3", "pass", 120.0),
        ("growth.retaining_wall_m", "pass", 30.0),
        ("growth.lawn_m2", "pass", 96.0),
        ("growth.removed", "pass", 0.0),
    ]
    assert report.previous_study_id == "twin-before"
    assert "11 agent inferences. Growth: checked against twin-before. Expl" in report.result_line
    row = _row(report, "growth.lawn_m2")
    assert (row.limit_min, row.limit_max, row.limit_source) == (
        96.0,
        None,
        "previous study twin-before",
    )


def test_a_fix_round_that_adds_a_room_paving_and_digging_and_takes_lawn_fails_each():
    case = Case()
    _before(case)
    case.export["levels"][1]["spaces"].append(T.room("den", (2, 8, 6, 10), "bedroom"))
    T.space(case.export, "balcony")["polygon"] = T.rect(12, 7, 15, 10)  # 9 m² over the lawn
    case.export["reported"] = [
        {"quantity": "cut_m3", "value": 150.5},
        {"quantity": "retaining_wall_m", "value": 30.0},
    ]
    report = case.report()
    growth = [
        (c.id, c.status.value, c.measured) for c in report.checks if c.code is CheckCode.GROWTH
    ]
    assert growth == [
        ("growth.gross_floor_area_m2", "fail", 148.0),
        ("growth.built_and_paved_m2", "fail", 112.0),
        ("growth.room_count", "fail", 5.0),
        ("growth.circulation_m2", "pass", 50.0),
        ("growth.cut_m3", "fail", 150.5),
        ("growth.retaining_wall_m", "pass", 30.0),
        ("growth.lawn_m2", "fail", 91.0),
        ("growth.removed", "pass", 0.0),
    ]
    assert _row(report, "growth.cut_m3").method is ClaimStatus.INFERRED
    assert _row(report, "growth.lawn_m2").message == (
        "lawn_m2 was 96 m² in twin-before and is 91 m² now; it may not shrink without the "
        "owner's word"
    )


def test_a_smaller_greener_study_passes():
    case = Case()
    _before(case)
    case.previous["levels"][1]["spaces"].append(T.room("den", (2, 8, 6, 10), "bedroom"))
    T.space(case.previous, "balcony")["polygon"] = T.rect(12, 7, 15, 10)
    report = case.report()
    growth = [c.status for c in report.checks if c.code is CheckCode.GROWTH]
    assert growth == [CheckStatus.PASS] * 7 + [CheckStatus.NOT_CHECKED]
    removed = _row(report, "growth.removed")
    assert (removed.measured, removed.message) == (
        1.0,
        "not checked: 1 of the spaces and outdoor surfaces of twin-before is not in this "
        "export: den. Whether each is gone from the drawings too is for the export auditor of "
        "this round",
    )


def test_only_an_owner_allowance_lets_a_quantity_grow_and_only_up_to_it():
    case = Case(statements=STATEMENTS)
    _grown(case)
    case.targets["growth_allowances"] = [
        {"study_id": "twin", "quantity": "gross_floor_area_m2", "limit": 148.0,
         "basis": T.owner("owner", "stmt-001")},
        {"study_id": "twin", "quantity": "room_count", "limit": 5.0,
         "basis": T.owner("owner", "stmt-001")},
    ]  # fmt: skip
    report = case.report()
    floor = _row(report, "growth.gross_floor_area_m2")
    assert (floor.status, floor.limit_max, floor.confirmed_by) == (
        CheckStatus.PASS,
        148.0,
        "stmt-001",
    )
    assert floor.message.endswith("; the owner allows 148 (stmt-001)")
    assert _row(report, "growth.room_count").status is CheckStatus.PASS
    assert _row(report, "targets.sources").status is CheckStatus.PASS

    case.targets["growth_allowances"][0]["limit"] = 147.9
    assert _row(case.report(), "growth.gross_floor_area_m2").status is CheckStatus.FAIL

    case.targets["growth_allowances"][0].update(limit=148.0, basis=T.owner("owner", "stmt-555"))
    report = case.report()
    assert _row(report, "targets.sources").status is CheckStatus.FAIL
    assert _row(report, "growth.gross_floor_area_m2").status is CheckStatus.FAIL


def test_rows_on_the_authors_numbers_are_inferred_wherever_they_appear():
    case = Case()
    _before(case)
    case.export["reported"].append({"quantity": "fill_m3", "value": 40.0})
    case.targets["site_limits"].append(
        {"quantity": "fill_m3", "max": 50.0, "basis": T.inferred("rule m")}
    )
    report = case.report()
    for id_ in ("site.cut_m3", "site.fill_m3", "growth.cut_m3", "growth.retaining_wall_m"):
        assert _row(report, id_).method is ClaimStatus.INFERRED, id_
    for id_ in ("growth.gross_floor_area_m2", "growth.lawn_m2"):
        assert _row(report, id_).method is ClaimStatus.MEASURED, id_


def test_the_previous_study_is_measured_on_the_targets_parcel_too():
    """A previous export that drew a larger parcel and put its lawn on it had no lawn on the
    real land, so the lawn of this study is held to 0 m², not to the 100 m² it drew."""
    case = Case()
    _before(case)
    case.previous["parcel"] = T.rect(0, 0, 50, 40)
    T.space(case.previous, "lawn")["polygon"] = T.rect(30, 20, 40, 30)
    row = _row(case.report(), "growth.lawn_m2")
    assert (row.status, row.limit_min, row.measured) == (CheckStatus.PASS, 0.0, 96.0)


def test_growth_of_a_number_one_study_does_not_report_is_not_checked():
    case = Case()
    _before(case)
    case.previous["reported"] = []
    report = case.report()
    assert _row(report, "growth.cut_m3").message == "not checked: twin-before reports no cut_m3"
    case.previous = T.export_doc()
    case.export["reported"] = []
    assert _row(case.report(), "growth.cut_m3").message == "not checked: twin reports no cut_m3"


# ------------------------------------------- what the author cannot type (review 1)
def test_land_is_measured_on_the_targets_parcel_not_on_the_one_the_author_drew():
    """A parcel drawn too large, with the lawn on land that is not there, gains nothing."""
    case = Case()
    _another_parcel(case)
    _before(case)
    report = case.report()
    lawn = _row(report, "site.lawn_m2")
    assert (lawn.status, lawn.measured) == (CheckStatus.FAIL, 0.0)
    outside = _row(report, "export.inside_parcel")
    assert (outside.status, outside.measured) == (CheckStatus.FAIL, 100.0)
    assert outside.message == "reach past the parcel boundary: lawn (100.00 m²)"
    assert _row(report, "growth.lawn_m2").measured == 0.0
    assert [m.value for m in report.measurements if m.quantity.value == "lawn_m2"] == [0.0]
    assert [c.id for c in report.checks if c.id.startswith("export.parcel")] == ["export.parcel"]


def test_a_parcel_of_the_same_area_in_another_place_is_not_the_targets_parcel():
    case = Case()
    case.export["parcel"] = T.rect(5, 0, 30, 20)
    row = _row(case.report(), "export.parcel")
    assert (row.status, row.measured, row.limit_max) == (CheckStatus.FAIL, 200.0, 0.01)
    assert (row.limit_source, row.method) == ("site record", ClaimStatus.MEASURED)


def test_with_only_a_parcel_area_in_the_targets_the_area_is_compared():
    case = Case()
    case.targets.pop("parcel")
    row = _row(case.report(), "export.parcel")
    assert (row.status, row.measured, row.limit_min, row.limit_max) == (
        CheckStatus.PASS, 500.0, 497.5, 502.5,
    )  # fmt: skip
    assert row.message == (
        "the parcel drawn is 500.00 m²; the targets say 500 m² (within 0.5% of it). "
        "Only the area is compared: the targets hold no parcel polygon"
    )
    assert row.limit_source == "drawn parcel"
    case.export["parcel"] = T.rect(0, 0, 25, 20.08)  # 502 m²
    assert _row(case.report(), "export.parcel").status is CheckStatus.PASS
    case.export["parcel"] = T.rect(0, 0, 25, 20.12)  # 503 m²
    row = _row(case.report(), "export.parcel")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 503.0)
    case.export["parcel"] = T.rect(0, 0, 25, 19.88)  # 497 m²
    assert _row(case.report(), "export.parcel").status is CheckStatus.FAIL
    _another_parcel(case)
    row = _row(case.report(), "export.parcel")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 4500.0)
    assert "(more than 0.5% of it)" in row.message


def test_without_the_targets_parcel_polygon_the_parcel_may_not_change_between_studies():
    case = Case()
    case.targets.pop("parcel")
    _before(case)
    same = _row(case.report(), "export.parcel_previous")
    assert (same.status, same.measured, same.code) == (CheckStatus.PASS, 0.0, CheckCode.PARCEL)
    assert same.message == "the parcel drawn is the one in twin-before"
    case.export["parcel"] = T.rect(5, 0, 30, 20)  # the same 500 m², moved 5 m
    report = case.report()
    assert _row(report, "export.parcel").status is CheckStatus.PASS  # the area alone is right
    moved = _row(report, "export.parcel_previous")
    assert (moved.status, moved.measured, moved.limit_source) == (
        CheckStatus.FAIL, 200.0, "previous study twin-before",
    )  # fmt: skip
    assert moved.message == "the parcel drawn differs from the one in twin-before by 200.00 m²"


def test_targets_without_any_parcel_leave_the_land_not_checked_in_view():
    case = Case()
    case.targets.pop("parcel")
    case.targets["parcel_area_m2"] = None
    row = _row(case.report(), "export.parcel")
    assert row.status is CheckStatus.NOT_CHECKED
    assert row.message == (
        "not checked: the targets hold no parcel, so the land is as the author drew it"
    )


def _den(kind: str, box=(2, 8, 6, 10)) -> dict:
    return T.room("den", box, None, kind=kind)


def test_a_room_labelled_shaft_is_still_a_room_nobody_asked_for():
    case = Case()
    _before(case)
    case.export["levels"][1]["spaces"].append(_den("shaft"))  # 8 m²
    report = case.report()
    unlisted = _row(report, "program.unlisted")
    assert (unlisted.status, unlisted.measured) == (CheckStatus.FAIL, 1.0)
    assert unlisted.message == (
        "rooms that answer to no target (a room nobody asked for needs the owner's word): "
        "den (labelled shaft, 8.00 m²: a shaft or shafts that touch, above 1 m², are judged "
        "as a room)"
    )
    rooms = _row(report, "growth.room_count")
    assert (rooms.status, rooms.measured) == (CheckStatus.FAIL, 5.0)
    assert _row(report, "growth.gross_floor_area_m2").measured == 148.0


@pytest.mark.parametrize(
    ("box", "is_room"),
    [((2, 8, 3, 9), False), ((2, 8, 2.5, 9.8), False), ((2, 8, 3.1, 9), True)],
    ids=["1.0 m²", "0.9 m²", "1.1 m²"],
)
def test_a_shaft_is_a_riser_of_at_most_one_square_metre(box, is_room):
    case = Case()
    _before(case)
    case.export["levels"][1]["spaces"].append(_den("shaft", box))
    report = case.report()
    assert _row(report, "program.unlisted").measured == (1.0 if is_room else 0.0)
    assert _row(report, "growth.room_count").measured == (5.0 if is_room else 4.0)


def test_a_riser_cannot_answer_a_room_target():
    case = Case()
    case.export["levels"][1]["spaces"].append(_den("shaft", (2, 8, 3, 9)) | {"target": "kitchen"})
    report = case.report()
    answers = _row(report, "export.answers")
    assert (answers.status, answers.measured) == (CheckStatus.FAIL, 1.0)
    assert answers.message.endswith("den is labelled shaft; kitchen is a room")
    assert _row(report, "space.kitchen.count").measured == 1.0  # the riser does not count


def test_a_room_relabelled_as_a_hall_in_a_fix_round_fails_the_circulation_growth_row():
    case = Case()
    _before(case)
    _no_kitchen(case)
    row = _row(case.report(), "growth.circulation_m2")
    assert (row.status, row.measured, row.limit_max) == (CheckStatus.FAIL, 70.0, 50.0)
    assert row.message == (
        "circulation_m2 was 50 m² in twin-before and is 70 m² now; it may not rise without the "
        "owner's word"
    )


def test_floor_labelled_circulation_with_no_limit_on_it_is_not_checked_in_view():
    case = Case()
    case.targets["site_limits"] = [
        lim for lim in case.targets["site_limits"] if lim["quantity"] != "circulation_share"
    ]
    report = case.report()
    row = _row(report, "site.circulation_share")
    assert (row.status, row.measured, row.unit) == (CheckStatus.NOT_CHECKED, 0.3571, "share")
    assert row.message == (
        "not checked: 50 m² of the floor (35.7%) is labelled hall, stair, lift or shaft, and the "
        "targets set no limit on it; the label is the author's"
    )
    assert report.result_line.startswith("twin: 0 FAIL, 32 pass, 1 not checked.")
    # A limit on the area instead of the share bounds the label as well.
    case.targets["site_limits"].append(
        {"quantity": "circulation_m2", "max": 60.0, "basis": T.inferred("rule d")}
    )
    report = case.report()
    assert [c.id for c in report.checks if "circulation" in c.id] == ["site.circulation_m2"]
    _no_kitchen(case)
    row = _row(case.report(), "site.circulation_m2")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 70.0)


def test_a_study_with_no_circulation_and_no_limit_gets_no_circulation_row():
    case = Case()
    case.targets["site_limits"] = [
        lim for lim in case.targets["site_limits"] if lim["quantity"] != "circulation_share"
    ]
    for lv in case.export["levels"]:
        lv["spaces"] = [s for s in lv["spaces"] if s.get("kind") != "circulation"]
    assert [c.id for c in case.report().checks if "circulation" in c.id] == []


def test_a_terrace_cannot_answer_for_the_kitchen():
    case = Case()
    _terrace_as_kitchen(case)
    report = case.report()
    present = _row(report, "space.kitchen.present")
    assert (present.status, present.measured) == (CheckStatus.FAIL, 0.0)
    assert [c.id for c in report.checks if c.id.startswith("space.kitchen")] == [
        "space.kitchen.present"
    ]


def test_a_hall_cannot_answer_for_a_room_and_a_room_cannot_answer_for_a_terrace():
    case = Case()
    T.space(case.export, "hall")["target"] = "living"
    T.space(case.export, "bed-2")["target"] = "terrace"
    report = case.report()
    answers = _row(report, "export.answers")
    assert (answers.status, answers.measured) == (CheckStatus.FAIL, 2.0)
    assert answers.message == (
        "spaces answer to a target they cannot be: hall is labelled circulation; living is a "
        "room; bed-2 is indoor floor; terrace is an outdoor place"
    )
    assert _row(report, "space.living.count").measured == 1.0
    assert _row(report, "space.living.area").measured == 25.76
    assert _row(report, "space.terrace.count").measured == 1.0
    assert _row(report, "space.terrace.area").measured == 15.0


def test_an_outdoor_target_can_name_the_surface_that_answers_it():
    case = Case()
    T.space(case.export, "terrace")["kind"] = "lawn"
    assert _row(case.report(), "export.answers").status is CheckStatus.PASS  # any surface may
    case.targets["spaces"][3]["surface"] = "terrace"
    report = case.report()
    answers = _row(report, "export.answers")
    assert (answers.status, answers.measured) == (CheckStatus.FAIL, 1.0)
    assert answers.message.endswith("terrace is lawn; terrace asks for terrace")
    assert _row(report, "space.terrace.present").status is CheckStatus.FAIL
    T.space(case.export, "terrace")["kind"] = "terrace"
    assert _row(case.report(), "export.answers").status is CheckStatus.PASS


def test_a_clear_polygon_drawn_too_small_does_not_get_a_room_under_its_maximum():
    case = Case()
    _thin_clear(case)
    report = case.report()
    area = _row(report, "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 20.25)
    assert area.message == (
        "Kitchen: 16.1 m² (clear floor as drawn); within the wall faces' bounds it counts as "
        "at least 20.25 m² against the maximum, outside 16 to 17 m² "
        "(agent inference, not confirmed by the owner; source: rule g)"
    )
    row = _row(report, "export.clear_floor")
    assert (row.limit_min, row.limit_max, row.limit_source) == (0.15, 0.25, "twin walls")
    # Sized to the grid lines, the same kitchen is measured on its outline: 5 x 5 m.
    case.targets["spaces"][1].update(area_basis="grid", min_area_m2=24.0, max_area_m2=26.0)
    area = _row(case.report(), "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.PASS, 25.0)
    assert area.message.startswith("Kitchen: 25 m² (to the grid lines), within 24 to 26 m²")


def test_a_clear_polygon_drawn_too_large_does_not_get_a_room_over_its_minimum():
    case = Case()
    T.space(case.export, "kitchen")["clear_polygon"] = T.rect(8, 2, 12, 7)  # the outline itself
    case.targets["spaces"][1].update(min_area_m2=17.5, max_area_m2=None)
    report = case.report()
    area = _row(report, "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 17.39)  # 3.7 x 4.7
    assert area.message.startswith(
        "Kitchen: 20 m² (clear floor as drawn); within the wall faces' bounds it counts as at "
        "most 17.39 m² against the minimum, outside at least 17.5 m²"
    )
    row = _row(report, "export.clear_floor")
    assert (row.status, row.measured) == (CheckStatus.NOT_CHECKED, 1.0)
    assert "kitchen (claims 2.61 m² nearer than 0.15 m to the outline)" in row.message


def test_a_rectangle_is_fitted_on_the_clear_floor_the_bounds_allow_not_on_the_drawing():
    """The living room's clear polygon drawn as its 6 x 5 m outline: a 5.8 x 4.8 m rectangle
    fits in the drawing, not in the 5.7 x 4.7 m that lies at least 0.15 m inside."""
    case = Case()
    T.space(case.export, "living")["clear_polygon"] = T.rect(2, 2, 8, 7)
    case.targets["spaces"][0].update(min_rectangle_m=(4.8, 5.8))
    row = _row(case.report(), "space.living.rectangle")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 0.0)
    case.targets["spaces"][0].update(min_rectangle_m=(4.7, 5.7))
    assert _row(case.report(), "space.living.rectangle").status is CheckStatus.PASS


SLIT = 0.0001  # 0.1 mm: no area, and a long outline


def _fins_into_the_hall() -> list:
    """The 5 x 5 m kitchen of _thin_clear with four fins 2.9 m long reaching into the hall."""
    ring = [(7, 2), (12, 2), (12, 7)]
    for x in (11, 10, 9, 8):
        ring += [(x + SLIT, 7), (x + SLIT, 9.9), (x, 9.9), (x, 7)]
    return [*ring, (7, 7)]


def _kitchen_outline(how: str) -> dict:
    outer = T.rect(7, 2, 12, 7)["outer"]
    slits = [[(7.3, y), (11.7, y), (11.7, y + SLIT), (7.3, y + SLIT)] for y in (2.2, 2.3)]
    notches = [(7, 2), (12, 2), (12, 7), (7, 7), (7, 2.3 + SLIT), (11.7, 2.3 + SLIT),
               (11.7, 2.3), (7, 2.3), (7, 2.2 + SLIT), (11.7, 2.2 + SLIT), (11.7, 2.2),
               (7, 2.2)]  # fmt: skip
    fins_out = [(7, 2), (9, 2), (9, -0.9 + 2), (9 + SLIT, -0.9 + 2), (9 + SLIT, 2), (12, 2),
                (12, 7), (7, 7)]  # fmt: skip
    return {
        "none": {"outer": outer},
        "slits": {"outer": outer, "holes": slits},
        "notches": {"outer": notches},
        "fins in": {"outer": _fins_into_the_hall()},
        "fin out": {"outer": fins_out},
    }[how]


@pytest.mark.parametrize("how", ["none", "slits", "notches", "fins in", "fin out"])
def test_slits_notches_and_fins_do_not_make_a_small_clear_polygon_count(how):
    """Review 2's blocker: fins 0.1 mm wide made the outline 43.2 m long and the kitchen's
    16.1 m² clear polygon believable. The floor deeper than 0.25 m inside is the same with
    any of them: 4.5 x 4.5 m less what the detail itself covers."""
    case = Case()
    _thin_clear(case)
    T.space(case.export, "kitchen")["polygon"] = _kitchen_outline(how)
    report = case.report()
    area = _row(report, "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 20.25)
    assert _row(report, "export.clear_floor").status is CheckStatus.NOT_CHECKED
    assert _row(report, "export.overlap.ground").status is CheckStatus.PASS  # 0.001 m²: noise
    assert report.failed is True


def _my_house_bounds(case: Case) -> None:
    case.targets["wall_take"].update(min_m=0.05, max_m=0.2)


def test_an_open_plan_room_is_not_failed_for_its_open_side():
    """Walls 0.06 m deep on three sides, none towards the living room (review 2, finding 3)."""
    case = Case()
    _my_house_bounds(case)
    T.space(case.export, "kitchen")["clear_polygon"] = T.rect(8, 2.06, 11.94, 6.94)
    case.targets["spaces"][1].update(max_area_m2=21.0)
    report = case.report()
    area = _row(report, "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.PASS, 19.23)  # 3.94 x 4.88
    assert area.message.startswith(
        "Kitchen: 19.23 m² (clear floor as drawn); within the wall faces' bounds it counts as "
        "at most 18.98 m² against the minimum, within 16 to 21 m²"
    )
    row = _row(report, "export.clear_floor")
    assert row.status is CheckStatus.NOT_CHECKED
    assert "kitchen (claims 0.24 m² nearer than 0.05 m to the outline)" in row.message
    assert report.failed is False


def test_a_room_against_a_thick_wall_counts_as_if_the_wall_were_at_the_bound():
    """A 0.6 m retaining wall on the south side, 0.1 m elsewhere: the floor between 0.2 and
    0.6 m inside counts against the maximum (3.6 x 0.4 = 1.44 m²), so a room near its
    maximum FAILs and says why; one with room to spare passes."""
    case = Case()
    _my_house_bounds(case)
    T.space(case.export, "kitchen")["clear_polygon"] = T.rect(8.1, 2.6, 11.9, 6.9)  # 16.34 m²
    case.targets["spaces"][1].update(max_area_m2=18.0)
    report = case.report()
    area = _row(report, "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.PASS, 16.34)
    row = _row(report, "export.clear_floor")
    assert row.status is CheckStatus.NOT_CHECKED
    assert (
        "kitchen (leaves out 1.44 m² of the floor at least 0.2 m inside its outline, notches and "
        "slits under 0.5 m filled)" in row.message
    )
    case.targets["spaces"][1].update(max_area_m2=17.0)
    area = _row(case.report(), "space.kitchen.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 17.78)


def test_the_wall_face_bounds_are_inclusive():
    case = Case()  # every clear polygon lies 0.2 m inside
    case.targets["wall_take"].update(min_m=0.2, max_m=0.2)
    row = _row(case.report(), "export.clear_floor")
    assert (row.status, row.measured) == (CheckStatus.PASS, 0.0)
    assert (
        row.message == "in every room the clear polygon lies 0.2 to 0.2 m inside the grid outline"
    )
    case.targets["wall_take"].update(min_m=0.15, max_m=0.19)
    report = case.report()
    row = _row(report, "export.clear_floor")
    assert (row.status, row.measured) == (CheckStatus.NOT_CHECKED, 4.0)
    tail = "of the floor at least 0.19 m inside its outline, notches and slits under 0.5 m filled"
    assert row.message.endswith(
        f"living (leaves out 0.20 m² {tail}); kitchen (leaves out 0.16 m² {tail}); bed-1 (leaves "
        f"out 0.16 m² {tail}); bed-2 (leaves out 0.16 m² {tail}). Their sizes are judged on the "
        "bounds instead (space rows)"
    )
    assert _row(report, "space.kitchen.area").measured == 16.56  # 16.72 is still under 17


def test_halls_and_risers_are_not_held_to_the_wall_faces_of_rooms():
    case = Case()
    T.space(case.export, "hall")["clear_polygon"] = T.rect(2, 7, 12, 10)  # no walls drawn
    assert _row(case.report(), "export.clear_floor").status is CheckStatus.PASS


def test_without_wall_face_bounds_the_clear_floors_are_as_drawn_and_said_so():
    case = Case()
    case.targets["wall_take"] = None
    _thin_clear(case)
    report = case.report()
    row = _row(report, "export.clear_floor")
    assert row.status is CheckStatus.NOT_CHECKED
    assert row.message == (
        "not checked: the targets do not say where wall faces lie, so every clear polygon is "
        "as the author drew it"
    )
    assert _row(report, "space.kitchen.area").measured == 16.1


def test_a_target_with_only_a_maximum_gets_an_area_row():
    case = Case()
    case.targets["spaces"][1].update(min_area_m2=None)
    assert _row(case.report(), "space.kitchen.area").status is CheckStatus.PASS
    _split_kitchen(case)
    row = _row(case.report(), "space.kitchen.area")
    assert (row.status, row.measured, row.limit_min, row.limit_max) == (
        CheckStatus.FAIL, 21.16, None, 17.0,
    )  # fmt: skip


def _small(c: Case, what: str):
    """Defects under 1 m², each above the 0.01 m² of drawing noise."""
    if what == "overlap":  # the kitchen 4 cm into the living room
        T.space(c.export, "kitchen")["polygon"] = T.rect(7.96, 2, 12, 7)
        return "export.overlap.ground", 0.2
    if what == "outside":  # the path 5 cm past the boundary
        T.space(c.export, "path")["polygon"] = T.rect(-0.05, 10, 4, 14)
        return "export.inside_parcel", 0.2
    if what == "indoors":  # the terrace 10 cm onto the kitchen floor
        T.space(c.export, "terrace")["polygon"] = T.rect(11.9, 2, 15, 7)
        return "export.outdoor", 0.5
    if what == "green roof":  # 20 cm of it past the building
        c.export["levels"][1]["outdoor"].append(
            T.outdoor("roof", "green_roof", (2, 8, 12.2, 10), level_m=3.0)
        )
        return "export.outdoor", 0.4
    T.space(c.export, "kitchen")["clear_polygon"] = T.rect(8.2, 2.2, 12.1, 6.8)
    return "export.clear_inside_grid", 0.46


@pytest.mark.parametrize("what", ["overlap", "outside", "indoors", "green roof", "clear"])
def test_a_defect_under_one_square_metre_still_fails(what):
    case = Case()
    row_id, measured = _small(case, what)
    row = _row(case.report(), row_id)
    assert (row.status, row.measured) == (CheckStatus.FAIL, measured)


def test_an_outdoor_surface_listed_under_another_level_is_still_found_on_indoor_floor():
    """Review 2, finding 2: the required terrace drawn on the living room's floor and
    listed under an empty level at the same height, or at 6 m with its own height 0 m."""
    case = Case()
    terrace = T.space(case.export, "terrace")
    case.export["levels"][0]["outdoor"].remove(terrace)
    terrace["polygon"] = T.rect(2, 2, 5, 7)
    case.export["levels"].append({"key": "deck", "name": "Deck", "floor_level_m": 0.0,
                                  "outdoor": [terrace]})  # fmt: skip
    for height in (0.0, 6.0):
        case.export["levels"][2]["floor_level_m"] = height
        row = _row(case.report(), "export.outdoor")
        assert (row.status, row.measured) == (CheckStatus.FAIL, 15.0)
        assert row.message == (
            "outdoor surfaces drawn where they cannot be: terrace (on indoor floor of level "
            "ground, 15.00 m²)"
        )


# ------------------------------------------------------------ the owner's word
def _allowance(statement: str, study: str = "twin") -> dict:
    return {"study_id": study, "quantity": "gross_floor_area_m2", "limit": 148.0,
            "basis": T.owner("owner", statement)}  # fmt: skip


@pytest.mark.parametrize(
    ("statements", "why"),
    [
        (None, "stmt-999 not looked up: no project was given"),
        (STATEMENTS, "stmt-999 is not an owner statement on record"),
        (frozenset(), "stmt-999 is not an owner statement on record"),
    ],
    ids=["no project", "not on record", "empty record"],
)
def test_an_allowance_citing_a_statement_that_is_not_verified_allows_nothing(statements, why):
    case = Case(statements=statements)
    _grown(case)
    case.targets["growth_allowances"] = [_allowance("stmt-999")]
    row = _row(case.report(), "growth.gross_floor_area_m2")
    assert (row.status, row.measured, row.limit_max) == (CheckStatus.FAIL, 148.0, 140.0)
    assert (row.limit_source, row.confirmed_by) == ("previous study twin-before", None)
    assert row.message == (
        "gross_floor_area_m2 was 140 m² in twin-before and is 148 m² now; it may not rise "
        f"without the owner's word; an allowance of 148 was not applied: {why}"
    )


def test_an_allowance_is_for_the_study_it_names_and_no_other_round():
    case = Case(statements=STATEMENTS)
    _grown(case)
    case.targets["growth_allowances"] = [_allowance("stmt-001", study="twin-2")]
    report = case.report()
    row = _row(report, "growth.gross_floor_area_m2")
    assert (row.status, row.limit_max) == (CheckStatus.FAIL, 140.0)
    assert row.message.endswith("it may not rise without the owner's word")
    assert "Limits: 0 confirmed by the owner, 11 agent inferences." in report.result_line
    case.targets["growth_allowances"].append(_allowance("stmt-001"))
    report = case.report()
    assert _row(report, "growth.gross_floor_area_m2").status is CheckStatus.PASS
    assert "Limits: 1 confirmed by the owner, 11 agent inferences." in report.result_line


def _forge(where: str) -> Callable[[dict], None]:
    forged = T.owner("made up", "stmt-099")

    def planning(doc: dict) -> None:
        doc["spaces"].append({"id": "store", "name": "Store", "required": False,
                              "planning_area_m2": {"value": 4.0, "basis": forged},
                              "basis": T.inferred("rule k")})  # fmt: skip

    return {
        "site limit": lambda d: _limit(d, "lawn_m2").update(basis=forged),
        "space target": lambda d: d["spaces"][1].update(basis=forged),
        "first site limit": lambda d: d["site_limits"][0].update(basis=forged),
        "first space target": lambda d: d["spaces"][0].update(basis=forged),
        "planning area": planning,
        "parcel area": lambda d: d["parcel_area_m2"].update(basis=forged),
        "parcel": lambda d: d["parcel"].update(basis=forged),
        "wall take": lambda d: d["wall_take"].update(basis=forged),
        "wall share": lambda d: d["assumptions"]["wall_share"].update(basis=forged),
        "circulation": lambda d: d["assumptions"]["circulation_share_min"].update(basis=forged),
        "unusable land": lambda d: d["assumptions"]["unusable_land_m2"].update(basis=forged),
        "allowance": lambda d: d.update(growth_allowances=[_allowance("stmt-099")]),
    }[where]


@pytest.mark.parametrize(
    "where",
    ["site limit", "space target", "first site limit", "first space target", "planning area",
     "parcel area", "parcel", "wall take", "wall share", "circulation", "unusable land",
     "allowance"],
)  # fmt: skip
def test_a_forged_owner_confirmation_is_found_wherever_the_targets_file_carries_one(where):
    case = Case(statements=STATEMENTS)
    _forge(where)(case.targets)
    row = _row(case.report(), "targets.sources")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 1.0)
    assert (
        row.message == "targets cite statements that are not owner statements on record: stmt-099"
    )
    case.statements = frozenset()  # a project with no statement at all: still a FAIL
    assert _row(case.report(), "targets.sources").status is CheckStatus.FAIL
    case.statements = None
    assert _row(case.report(), "targets.sources").status is CheckStatus.NOT_CHECKED


@pytest.mark.parametrize(
    ("statements", "standing"),
    [
        (STATEMENTS, "cited as the owner's, stmt-099 is not an owner statement on record"),
        (None, "cited as the owner's, stmt-099 not looked up: no project was given"),
    ],
    ids=["not on record", "no project"],
)
def test_a_limit_is_counted_as_the_owners_only_when_its_statement_is_on_record(
    statements, standing
):
    case = Case(statements=statements)
    _limit(case.targets, "lawn_m2")["basis"] = T.owner("rule b", "stmt-099")
    case.targets["spaces"][1]["basis"] = T.owner("rule g", "stmt-002")
    report = case.report()
    assert _row(report, "site.lawn_m2").message.endswith(f"({standing}; source: rule b)")
    owners = 1 if statements else 0  # the kitchen's stmt-002 is on record
    assert (
        f"Limits: {owners} confirmed by the owner, {2 - owners} citing an owner statement "
        f"that is not verified, 9 agent inferences. Growth:"
    ) in report.result_line
    sources = _row(report, "targets.sources")
    if statements:  # one cited statement on record, one not: the row names the one missing
        assert (sources.status, sources.measured) == (CheckStatus.FAIL, 1.0)
        assert (
            sources.message
            == "targets cite statements that are not owner statements on record: stmt-099"
        )
    lawn = _row(report, "site.lawn_m2")
    assert (lawn.limit_status, lawn.confirmed_by) == (Epistemic.INFERENCE, None)
    doubt = standing.removeprefix("cited as the owner's, ")
    assert lawn.limit_source == f"rule b (cited as the owner's: {doubt})"
    kitchen = _row(report, "space.kitchen.area").message
    assert kitchen.endswith(
        "(owner's limit, stmt-002; source: rule g)"
        if statements
        else "(cited as the owner's, stmt-002 not looked up: no project was given; source: rule g)"
    )


def test_an_assumption_is_an_agents_figure_not_the_owners():
    case = Case(statements=STATEMENTS)
    _limit(case.targets, "lawn_m2")["basis"] = {"source": "rule b", "status": "assumption"}
    report = case.report()
    lawn = _row(report, "site.lawn_m2")
    assert lawn.limit_status is Epistemic.ASSUMPTION
    assert lawn.message.endswith("(agent assumption, not confirmed by the owner; source: rule b)")
    assert (
        "Limits: 0 confirmed by the owner, 10 agent inferences, 1 agent assumption."
        in report.result_line
    )


# ----------------------------------------------------------- rows, one by one
def test_one_bedroom_on_the_wrong_level_fails_the_level_row():
    case = Case()
    upper = case.export["levels"][1]["spaces"]
    upper[:] = [s for s in upper if s["id"] != "bed-2"]
    case.export["levels"][0]["spaces"].append(T.room("bed-2", (14, 10, 19, 14), "bedroom"))
    row = _row(case.report(), "space.bedroom.level")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 1.0)
    assert row.message == "Bedrooms: must be on level upper; not there: bed-2"


def test_an_overlap_between_any_two_spaces_of_a_level_is_found():
    case = Case()
    T.space(case.export, "kitchen")["polygon"] = T.rect(8, 2, 12, 7.5)  # 0.5 m into the hall
    row = _row(case.report(), "export.overlap.ground")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 2.0)
    assert row.message == "level ground: spaces share floor: kitchen and hall (2.00 m²)"


def test_an_unknown_target_on_an_outdoor_surface_is_found():
    case = Case()
    T.space(case.export, "path")["target"] = "veranda"
    row = _row(case.report(), "export.targets_known")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 1.0)
    assert row.message.endswith("not in the targets file: veranda")


def test_the_rectangle_is_fitted_on_the_floor_the_target_is_sized_on_and_the_row_says_which():
    # Living room: 6 x 5 m to the grid lines, 5.6 x 4.6 m clear.
    case = Case()
    case.targets["spaces"][0]["min_rectangle_m"] = (6.0, 5.0)
    row = _row(case.report(), "space.living.rectangle")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 0.0)
    assert row.message.startswith(
        "Living room: a 6 x 5 m rectangle (clear floor, sides along the frame's axes) fits in none"
    )
    case.targets["spaces"][0]["area_basis"] = "grid"
    row = _row(case.report(), "space.living.rectangle")
    assert (row.status, row.measured) == (CheckStatus.PASS, 1.0)
    assert row.message.startswith(
        "Living room: a 6 x 5 m rectangle (to the grid lines, sides along the frame's axes) "
        "fits in living"
    )


def test_a_room_drawn_off_the_axes_that_shows_no_fit_is_not_checked_not_failed():
    case = Case()
    diamond = {"outer": [(5, 2), (8, 5), (5, 8), (2, 5)]}  # a 4.24 m square turned 45 degrees
    T.space(case.export, "living").update(polygon=diamond)
    case.targets["spaces"][0].update(area_basis="grid", min_rectangle_m=(3.0, 3.0))
    row = _row(case.report(), "space.living.rectangle")
    assert row.status is CheckStatus.NOT_CHECKED
    assert row.message == (
        "not checked: Living room: living has sides off the frame's axes, and the rectangle "
        "test is exact only along them"
    )
    case.targets["spaces"][0]["min_rectangle_m"] = (1.0, 1.0)  # found from the corner (5, 5)
    assert _row(case.report(), "space.living.rectangle").status is CheckStatus.PASS


def test_values_are_compared_as_the_report_shows_them():
    """0.01 m² is drawing noise: a value that rounds to its limit meets it."""
    case = Case()
    _limit(case.targets, "gross_floor_area_m2")["max"] = 140.0
    T.space(case.export, "hall")["polygon"] = T.rect(2, 7, 12, 10.0004)  # + 0.004 m²
    row = _row(case.report(), "site.gross_floor_area_m2")
    assert (row.status, row.measured) == (CheckStatus.PASS, 140.0)
    T.space(case.export, "hall")["polygon"] = T.rect(2, 7, 12, 10.0006)  # + 0.006 m²
    row = _row(case.report(), "site.gross_floor_area_m2")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 140.01)


# ------------------------------------------------- the study a study revises
def test_a_study_that_says_what_it_revises_must_be_judged_against_it():
    case = Case()
    case.export["revises"] = "twin-before"
    report = case.report()
    row = _row(report, "growth.previous")
    assert (row.status, row.code, row.method) == (
        CheckStatus.FAIL, CheckCode.PREVIOUS_STUDY, ClaimStatus.INFERRED,
    )  # fmt: skip
    assert row.message == (
        "the study says it revises twin-before and no previous export was given: growth was "
        "not checked"
    )
    assert "Growth: not checked (no previous study given)." in report.result_line
    _before(case)
    report = case.report()
    row = _row(report, "growth.previous")
    assert row.status is CheckStatus.PASS
    assert row.message == "the previous export is twin-before, the study this one revises"
    assert [c.id for c in report.checks][-9:-8] == ["growth.previous"]
    # A fix round: the previous export is the reviewed export of this study itself.
    case.previous["study_id"] = "twin"
    row = _row(case.report(), "growth.previous")
    assert row.status is CheckStatus.PASS
    assert row.message == "the previous export is an earlier export of twin itself"


def test_a_study_that_names_no_study_it_revises_gets_no_such_row():
    case = Case()
    _before(case)
    assert [c.id for c in case.report().checks if c.code is CheckCode.PREVIOUS_STUDY] == []


# ------------------------------------------ the second attack run (handoff 3)
def test_a_room_cut_into_small_shafts_is_still_a_room():
    case = Case()
    _before(case)
    cells = [(x, y) for x in (2, 3, 4, 5) for y in (8, 9)]  # 8 shafts of 1 m², side by side
    case.export["levels"][1]["spaces"] += [
        T.room(f"cell-{n}", (x, y, x + 1, y + 1), None, kind="shaft")
        for n, (x, y) in enumerate(cells)
    ]
    report = case.report()
    unlisted = _row(report, "program.unlisted")
    assert (unlisted.status, unlisted.measured) == (CheckStatus.FAIL, 8.0)
    assert _row(report, "growth.room_count").measured == 12.0
    assert _row(report, "growth.circulation_m2").measured == 50.0


def test_shafts_that_stand_apart_count_as_floor_that_is_no_room():
    """Six risers of 1 m², half a metre apart: no rooms, 6 m² more circulation."""
    case = Case()
    _before(case)
    case.export["levels"][1]["spaces"] += [
        T.room(f"riser-{n}", (x, 8, x + 1, 9), None, kind="shaft")
        for n, x in enumerate((2, 3.5, 5, 6.5, 8, 9.5))
    ]
    report = case.report()
    assert _row(report, "program.unlisted").status is CheckStatus.PASS
    assert _row(report, "growth.room_count").measured == 4.0
    share = _row(report, "site.circulation_share")
    assert (share.status, share.measured) == (CheckStatus.FAIL, 0.3836)  # 56 of 146 m²
    grown = _row(report, "growth.circulation_m2")
    assert (grown.status, grown.measured) == (CheckStatus.FAIL, 56.0)


def test_a_green_roof_must_lie_on_the_building():
    case = Case()
    upper = case.export["levels"][1]["outdoor"]
    upper.append(
        T.outdoor("roof", "green_roof", (2, 8, 12, 10), level_m=3.0)
    )  # on the ground floor's roof
    assert _row(case.report(), "export.outdoor").status is CheckStatus.PASS
    upper[-1]["polygon"] = T.rect(10, 8, 14, 10)  # half of it past the building
    row = _row(case.report(), "export.outdoor")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 4.0)
    assert row.message.endswith(": roof (a green roof with no building under it, 4.00 m²)")
    upper[-1]["kind"] = "terrace"  # a terrace may stand on the ground
    assert _row(case.report(), "export.outdoor").status is CheckStatus.PASS


def test_an_outdoor_surface_over_the_floor_below_is_not_misplaced():
    case = Case()
    T.space(case.export, "balcony")["polygon"] = T.rect(2, 8, 12, 10)  # a roof terrace
    assert _row(case.report(), "export.outdoor").status is CheckStatus.PASS


def test_levels_drawn_at_the_same_height_may_not_share_floor():
    """The landing moved to a level of its own at the same height, reaching into the bedrooms."""
    case = Case()
    upper = case.export["levels"][1]
    landing = next(s for s in upper["spaces"] if s["id"] == "landing")
    upper["spaces"].remove(landing)
    landing["polygon"] = T.rect(2, 5.5, 12, 8)
    case.export["levels"].append(
        {"key": "upper-b", "name": "Upper B", "floor_level_m": 3.0, "spaces": [landing]}
    )
    row = _row(case.report(), "export.overlap.upper")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 5.0)
    assert row.message == (
        "level upper: spaces share floor: bed-1 and landing (2.50 m²), bed-2 and landing (2.50 m²)"
    )
    case.export["levels"][2]["floor_level_m"] = 6.0  # a storey above: floors may stack
    report = case.report()
    assert _row(report, "export.overlap.upper").status is CheckStatus.PASS
    assert _row(report, "export.overlap.upper-b").status is CheckStatus.PASS


def test_an_export_judged_against_itself_has_not_been_compared():
    case = Case()
    case.previous = T.export_doc()  # the same content, the same study id
    report = case.report()
    row = _row(report, "growth.previous")
    assert (row.status, row.code) == (CheckStatus.FAIL, CheckCode.PREVIOUS_STUDY)
    assert row.message == "the previous export is this export itself: nothing was compared"
    assert report.failed is True
    assert report.export_sha256 == report.previous_sha256
    T.space(case.previous, "lawn")["polygon"] = T.rect(12, 7, 22, 17.5)  # an earlier, larger lawn
    report = case.report()
    assert [c.id for c in report.checks if c.code is CheckCode.PREVIOUS_STUDY] == []
    assert _row(report, "growth.lawn_m2").status is CheckStatus.FAIL


def test_the_report_names_the_exports_it_judged_by_their_content():
    case = Case()
    report = case.report()
    assert report.export_sha256 == T.export().digest()
    assert (len(report.export_sha256), report.previous_sha256) == (64, None)
    _before(case)
    report = case.report()
    assert report.previous_sha256 == T.export(case.previous).digest()
    assert report.previous_sha256 != report.export_sha256
    T.space(case.export, "lawn")["polygon"] = T.rect(12, 7, 22, 16.999)
    assert case.report().export_sha256 != report.export_sha256


# ------------------------------------------------------------------ review 3
def _garden(case: Case, **target) -> None:
    """A lawn target answered by the twin's lawn: 10 x 10 m, a 2 x 2 m balcony over it."""
    case.targets["spaces"].append({"id": "garden", "name": "Garden", "place": "outdoor",
                                   "surface": "lawn", "min_area_m2": 90.0,
                                   "basis": T.inferred("rule n"), **target})  # fmt: skip
    T.space(case.export, "lawn")["target"] = "garden"


def test_a_place_drawn_twice_counts_once_for_its_target():
    """Review 3, finding 1: an 8 m² terrace drawn twice in one place answered 'at least 12 m²'
    with 16 m². Its ground is 8 m², and the two copies share floor."""
    case = Case()
    case.targets["spaces"][3]["max_count"] = 2
    T.space(case.export, "terrace")["polygon"] = T.rect(12, 2, 14, 6)
    case.export["levels"][0]["outdoor"].append(
        T.outdoor("terrace-2", "terrace", (12, 2, 14, 6), "terrace")
    )
    report = case.report()
    area = _row(report, "space.terrace.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 8.0)
    assert area.message == (
        "Terrace: 16 m² (outlines as drawn; 8 m² of ground counts: inside the parcel, a place "
        "drawn twice once, lawn and planting only where nothing hard lies on or over them), "
        "outside at least 12 m² (agent inference, not confirmed by the owner; source: rule i)"
    )
    overlap = _row(report, "export.overlap.ground")
    assert (overlap.status, overlap.measured) == (CheckStatus.FAIL, 8.0)
    assert overlap.message == "level ground: spaces share floor: terrace and terrace-2 (8.00 m²)"


def test_a_lawn_target_counts_only_the_lawn_nothing_lies_on_or_over():
    """Review 3, finding 1: 20 m² of paving laid on the lawn and the balcony over it leave
    76 m² of lawn; the garden row counted the 100 m² outline."""
    case = Case()
    _garden(case)
    assert _row(case.report(), "space.garden.area").measured == 96.0  # the balcony's 4 m²
    case.export["levels"][0]["outdoor"].append(T.outdoor("yard", "paved", (14, 9, 18, 14)))
    report = case.report()
    area = _row(report, "space.garden.area")
    assert (area.status, area.measured, area.limit_min) == (CheckStatus.FAIL, 76.0, 90.0)
    assert area.message.startswith("Garden: 100 m² (outlines as drawn; 76 m² of ground counts")
    lawn = next(m for m in report.measurements if m.quantity.value == "lawn_m2")
    assert lawn.value == area.measured
    assert _row(report, "export.overlap.ground").status is CheckStatus.PASS  # paving on lawn


def test_an_outdoor_targets_ground_ends_at_the_parcel():
    case = Case()
    T.space(case.export, "terrace")["polygon"] = T.rect(22, 2, 26, 7)  # 1 x 5 m past it
    case.targets["spaces"][3].update(min_area_m2=16.0)
    report = case.report()
    area = _row(report, "space.terrace.area")
    assert (area.status, area.measured) == (CheckStatus.FAIL, 15.0)
    assert _row(report, "export.inside_parcel").measured == 5.0


def test_a_rectangle_on_lawn_is_fitted_where_nothing_lies_over_it():
    """The 2 x 2 m balcony over one corner of the 10 x 10 m lawn: no 9 x 9 m square fits."""
    case = Case()
    _garden(case, min_rectangle_m=(9.0, 9.0))
    row = _row(case.report(), "space.garden.rectangle")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 0.0)
    case.targets["spaces"][-1]["min_rectangle_m"] = (8.0, 10.0)  # beside the balcony
    assert _row(case.report(), "space.garden.rectangle").status is CheckStatus.PASS


@pytest.mark.parametrize(
    ("kinds", "levels", "shared"),
    [
        (("paved", "terrace"), (0.0, 0.0), 6.0),  # hard on hard: one place drawn twice
        (("lawn", "planted"), (0.0, 0.0), 6.0),  # ground on ground
        (("paved", "lawn"), (0.0, 0.0), None),  # paving laid on lawn: the lawn counts around it
        (("paved", "terrace"), (0.0, 3.0), None),  # a balcony over paving
        (("paved", "terrace"), (0.0, 0.004), 6.0),  # shown as 0.00 m apart: one height
        (("paved", "terrace"), (0.0, 0.009), 6.0),  # shown as 0.01 m apart, and compared so
        (("paved", "terrace"), (3.0, 0.0), None),  # review 5, finding 2 (b): the later one lower
        (("paved", "terrace"), (0.0, 1.99), 6.0),  # review 4: no one stands under it
        (("paved", "terrace"), (0.0, 2.0), None),  # 2 m: room to stand under it
        (("paved", "terrace"), (0.0, 1.995), None),  # review 5, finding 3: shown as 2.00 m
        (("lawn", "planted"), (0.0, 0.5), 6.0),
        (("paved", "lawn"), (0.0, 0.5), None),  # raised lawn: counted only off the paving
    ],
)
def test_outdoor_surfaces_may_not_be_drawn_on_one_another(kinds, levels, shared):
    case = Case()
    ground = case.export["levels"][0]["outdoor"]
    ground.append(T.outdoor("one", kinds[0], (15, 0, 18, 2), level_m=levels[0]))
    ground.append(T.outdoor("two", kinds[1], (15, 0, 18, 2), level_m=levels[1]))
    row = _row(case.report(), "export.overlap.ground")
    if shared is None:
        assert row.status is CheckStatus.PASS
    else:
        assert (row.status, row.measured) == (CheckStatus.FAIL, shared)
        gap = abs(round(levels[1] - levels[0], 2))
        apart = "" if gap < 0.01 else f", one {gap:.2f} m over the other"
        assert row.message == (
            f"level ground: spaces share floor: one and two ({shared:.2f} m²{apart})"
        )


def test_a_room_with_no_clear_polygon_fails_when_the_bounds_prove_it_too_big():
    """Review 3, finding 6: a 5 x 5 m kitchen with no clear polygon against 'at most 17 m²'
    clear: with walls at most 0.25 m deep its clear floor is at least 4.5 x 4.5 m."""
    case = Case()
    _split_kitchen(case)
    T.space(case.export, "kitchen").pop("clear_polygon")
    row = _row(case.report(), "space.kitchen.area")
    assert (row.status, row.measured, row.limit_max) == (CheckStatus.FAIL, 20.25, 17.0)
    assert row.message == (
        "Kitchen is sized on clear floor and kitchen gives no clear polygon; within the wall "
        "faces' bounds it counts as at least 20.25 m² against the maximum, outside 16 to 17 m² "
        "(agent inference, not confirmed by the owner; source: rule g)"
    )


def test_a_room_with_no_clear_polygon_fails_when_the_bounds_prove_it_too_small():
    """A 3 x 4 m kitchen: with walls at least 0.15 m deep its clear floor is at most
    2.7 x 3.7 = 9.99 m² against 'at least 16 m²'."""
    case = Case()
    T.space(case.export, "kitchen").update(polygon=T.rect(8, 2, 11, 6))
    T.space(case.export, "kitchen").pop("clear_polygon")
    case.export["levels"][0]["spaces"].append(T.room("store", (11, 2, 12, 7), "living"))
    row = _row(case.report(), "space.kitchen.area")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 9.99)
    assert "it counts as at most 9.99 m² against the minimum, outside 16 to 17 m²" in row.message


def test_a_rectangle_that_cannot_fit_within_the_bounds_fails_with_no_clear_polygon():
    """A 5 x 5 m living room: at most 4.7 x 4.7 m of clear floor, so no 4.5 x 5.5 m rectangle."""
    case = Case()
    _split_kitchen(case)
    T.space(case.export, "living").pop("clear_polygon")
    row = _row(case.report(), "space.living.rectangle")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 0.0)
    assert row.message == (
        "Living room: a 4.5 x 5.5 m rectangle (clear floor, sides along the frame's axes) fits "
        "in none of living; Living room is sized on clear floor and living gives no clear "
        "polygon, so it is fitted on the wall faces' bounds (agent inference, not confirmed by "
        "the owner; source: rule f)"
    )


def test_a_fix_round_export_that_leaves_out_a_space_says_so():
    """Review 3, finding 3: a bedroom grown on the drawings and left out of the export makes
    the growth rows pass. The judge cannot see the drawings; it names what went missing."""
    case = Case()
    _before(case)
    upper = case.export["levels"][1]["spaces"]
    upper[:] = [s for s in upper if s["id"] != "bed-2"]
    report = case.report()
    assert _row(report, "growth.gross_floor_area_m2").status is CheckStatus.PASS
    row = _row(report, "growth.removed")
    assert (row.status, row.code, row.measured, row.unit) == (
        CheckStatus.NOT_CHECKED, CheckCode.GROWTH, 1.0, "items",
    )  # fmt: skip
    assert row.message == (
        "not checked: 1 of the spaces and outdoor surfaces of twin-before is not in this "
        "export: bed-2. Whether each is gone from the drawings too is for the export auditor "
        "of this round"
    )
    case.export["levels"][1]["outdoor"] = []
    assert _row(case.report(), "growth.removed").message.startswith(
        "not checked: 2 of the spaces and outdoor surfaces of twin-before are not in this "
        "export: balcony, bed-2."
    )


# ----------------------------------------- review 3, finding 2: test gaps
def test_an_outdoor_surface_on_the_top_levels_indoor_floor_is_found():
    case = Case()
    case.export["levels"][1]["outdoor"].append(
        T.outdoor("deck", "terrace", (2, 2, 5, 6), level_m=3.0)
    )
    row = _row(case.report(), "export.outdoor")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 12.0)
    assert row.message.endswith("deck (on indoor floor of level upper, 12.00 m²)")


def test_levels_at_one_height_are_compared_space_by_space():
    """The second space of each level overlaps; the first of each lies apart."""
    case = Case()
    case.export["levels"].append(
        {"key": "annex", "name": "Annex", "floor_level_m": 0.0,
         "spaces": [T.room("porch", (20, 18, 22, 20), None), T.room("den", (11, 2, 14, 6), None)]}
    )  # fmt: skip
    row = _row(case.report(), "export.overlap.ground")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 4.0)
    assert row.message == "level ground: spaces share floor: kitchen and den (4.00 m²)"


@pytest.mark.parametrize(("side", "value"), [("min_area_m2", 16.56), ("max_area_m2", 16.56)])
def test_a_room_exactly_at_its_limit_meets_it(side, value):
    case = Case()
    case.targets["spaces"][1].update({side: value})
    row = _row(case.report(), "space.kitchen.area")
    assert (row.status, row.measured) == (CheckStatus.PASS, 16.56)


def test_an_owner_allowance_lets_the_lawn_shrink_only_down_to_it():
    case = Case(statements=STATEMENTS)
    _before(case)
    T.space(case.export, "balcony")["polygon"] = T.rect(12, 7, 15, 10)  # lawn 96 -> 91
    allowance = {"study_id": "twin", "quantity": "lawn_m2", "limit": 91.0,
                 "basis": T.owner("owner", "stmt-001")}  # fmt: skip
    case.targets["growth_allowances"] = [allowance]
    row = _row(case.report(), "growth.lawn_m2")
    assert (row.status, row.measured, row.limit_min, row.confirmed_by) == (
        CheckStatus.PASS, 91.0, 91.0, "stmt-001",
    )  # fmt: skip
    allowance["limit"] = 92.0
    row = _row(case.report(), "growth.lawn_m2")
    assert (row.status, row.limit_min) == (CheckStatus.FAIL, 92.0)


def test_one_mapped_space_with_room_for_the_rectangle_is_enough():
    case = Case()
    case.targets["spaces"][2]["min_rectangle_m"] = (4.5, 3.5)
    T.space(case.export, "bed-2")["clear_polygon"] = T.rect(7.2, 2.2, 10.2, 5.2)  # 3 x 3 m
    row = _row(case.report(), "space.bedroom.rectangle")
    assert (row.status, row.measured) == (CheckStatus.PASS, 1.0)
    assert row.message.startswith("Bedrooms: a 4.5 x 3.5 m rectangle (clear floor, sides along "
                                  "the frame's axes) fits in bed-1 (")  # fmt: skip


def _dumbbell(mirror: bool) -> dict:
    """A 2 x 5 m and a 3 x 5 m room joined by a neck 0.2 m wide, which the 0.15 m wall bound
    cuts: the clear floor at most is two pieces, and only the larger holds 2.5 x 4.5 m."""
    pts = [(2, 2), (4, 2), (4, 4.4), (5, 4.4), (5, 2), (8, 2), (8, 7), (5, 7), (5, 4.6),
           (4, 4.6), (4, 7), (2, 7)]  # fmt: skip
    if mirror:
        pts = [(10 - x, y) for x, y in reversed(pts)]
    return {"outer": pts}


@pytest.mark.parametrize("mirror", [False, True], ids=["large east", "large west"])
def test_a_floor_cut_in_two_by_the_bounds_is_tested_piece_by_piece(mirror):
    case = Case()
    shape = _dumbbell(mirror)
    T.space(case.export, "living").update(polygon=shape, clear_polygon=shape)
    case.targets["spaces"][0].update(min_area_m2=None, min_rectangle_m=(2.5, 4.5))
    row = _row(case.report(), "space.living.rectangle")
    assert (row.status, row.measured) == (CheckStatus.PASS, 1.0)


@pytest.mark.parametrize("mirror", [False, True], ids=["slanted east", "slanted west"])
def test_a_slanted_piece_of_a_cut_floor_is_not_checked_when_nothing_fits(mirror):
    case = Case()
    pts = [(2, 2), (4, 2), (4, 4.4), (5, 4.4), (5, 2), (8, 2), (7, 7), (5, 7), (5, 4.6),
           (4, 4.6), (4, 7), (2, 7)]  # fmt: skip  # the east part's east side leans
    if mirror:
        pts = [(10 - x, y) for x, y in reversed(pts)]
    T.space(case.export, "living").update(polygon={"outer": pts}, clear_polygon={"outer": pts})
    case.targets["spaces"][0].update(min_area_m2=None, min_rectangle_m=(2.9, 4.6))
    row = _row(case.report(), "space.living.rectangle")
    assert row.status is CheckStatus.NOT_CHECKED
    assert "has sides off the frame's axes" in row.message


# ------------------------------------------------ review 3, findings 10 and 14
def test_a_parcel_drawn_within_drawing_noise_of_the_targets_parcel_is_it():
    """Review 3, finding 10: 0.0006 m wider is 0.012 m², shown as 0.01, the noise limit."""
    case = Case()
    case.export["parcel"] = T.rect(0, 0, 25.0006, 20)
    row = _row(case.report(), "export.parcel")
    assert (row.status, row.measured, row.limit_max) == (CheckStatus.PASS, 0.01, 0.01)
    case.export["parcel"] = T.rect(0, 0, 25.0008, 20)  # 0.016 m², shown as 0.02
    row = _row(case.report(), "export.parcel")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 0.02)


@pytest.mark.parametrize(("width", "is_room"), [(1.004, False), (1.008, True)])
def test_a_shaft_is_a_room_above_one_square_metre_as_the_report_shows_it(width, is_room):
    """Review 3, finding 10: 1.008 m² is shown as 1.01, above 1; 1.004 m² as 1.0."""
    case = Case()
    case.export["levels"][1]["spaces"].append(
        T.room("riser", (2, 8, 2 + width, 9), None, kind="shaft")
    )
    row = _row(case.report(), "program.unlisted")
    assert (row.status, row.measured) == (
        (CheckStatus.FAIL, 1.0) if is_room else (CheckStatus.PASS, 0.0)
    )


def test_a_shaft_large_enough_to_be_a_room_may_answer_a_room_target():
    case = Case()
    case.targets["spaces"].append(
        {"id": "store", "name": "Store", "level": "upper", "basis": T.inferred("rule o")}
    )
    case.export["levels"][1]["spaces"].append(
        T.room("store", (2, 8, 4, 9), "store", kind="shaft")
    )
    report = case.report()
    assert _row(report, "export.answers").status is CheckStatus.PASS
    assert _row(report, "space.store.present").status is CheckStatus.PASS
    assert _row(report, "program.unlisted").status is CheckStatus.PASS


def test_a_small_floor_labelled_circulation_is_still_shown_when_nothing_limits_it():
    case = Case()
    case.targets["site_limits"] = [
        lim for lim in case.targets["site_limits"] if lim["quantity"] != "circulation_share"
    ]
    for id_ in ("hall", "landing"):
        T.space(case.export, id_).update(kind="room", target=None)
    case.export["levels"][1]["spaces"].append(
        T.room("riser", (2, 8, 2.5, 9), None, kind="shaft")
    )
    row = _row(case.report(), "site.circulation_share")
    assert (row.status, row.measured) == (CheckStatus.NOT_CHECKED, 0.0036)  # 0.5 of 140.5 m²
    assert row.message.startswith("not checked: 0.5 m² of the floor (0.4%)")


def test_the_floor_area_of_each_level_is_shown_to_the_hundredth():
    case = Case()
    T.space(case.export, "hall")["polygon"] = T.rect(2, 7, 12, 10.004)  # + 0.04 m²
    assert case.report().floor_area_by_level_m2 == {"ground": 80.04, "upper": 60.0}


def test_a_report_row_cannot_say_pass_and_not_checked_at_once():
    from pydantic import ValidationError

    from house_ai.domain.study import StudyCheck

    for status, method in [("pass", "not_checked"), ("not_checked", "measured")]:
        with pytest.raises(ValidationError, match=f"status {status} with method {method}"):
            StudyCheck(id="x", code="parcel", status=status, method=method, message="m")


def test_a_room_under_one_square_metre_is_still_tested_for_its_rectangle():
    """A 0.95 x 0.95 m cupboard holds a 0.9 x 0.9 m square: a small floor is still a floor."""
    case = Case()
    case.targets["spaces"].append({"id": "cupboard", "name": "Cupboard", "level": "upper",
                                   "area_basis": "grid", "min_rectangle_m": (0.9, 0.9),
                                   "basis": T.inferred("rule p")})  # fmt: skip
    case.export["levels"][1]["spaces"].append(T.room("cupboard", (2, 8, 2.95, 8.95), "cupboard"))
    row = _row(case.report(), "space.cupboard.rectangle")
    assert (row.status, row.measured) == (CheckStatus.PASS, 1.0)


# ------------------------------------------------------------------ review 4
def test_a_place_drawn_twice_2_cm_apart_cannot_answer_two_outdoor_targets():
    """Review 4, finding 1: the twin's terrace drawn again 0.02 m higher answered a second
    'at least 12 m²' terrace with the same 15 m², and no row showed it."""
    case = Case()
    case.targets["spaces"].append({"id": "terrace2", "name": "Second terrace",
                                   "place": "outdoor", "min_area_m2": 12.0,
                                   "basis": T.inferred("rule q")})  # fmt: skip
    case.export["levels"][0]["outdoor"].append(
        T.outdoor("terrace-copy", "terrace", (12, 2, 15, 7), "terrace2", level_m=0.02)
    )
    report = case.report()
    row = _row(report, "export.overlap.ground")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 15.0)
    assert row.message == (
        "level ground: spaces share floor: "
        "terrace and terrace-copy (15.00 m², one 0.02 m over the other)"
    )
    assert report.result_line.startswith("twin: 1 FAIL, 35 pass")


def test_a_lawn_drawn_again_half_a_metre_up_cannot_answer_a_second_lawn_target():
    """Review 4, finding 1: two 90 m² lawn targets each passed at 96 m² on one lawn."""
    case = Case()
    for key in ("garden", "garden2"):
        case.targets["spaces"].append({"id": key, "name": key, "place": "outdoor",
                                       "surface": "lawn", "min_area_m2": 90.0,
                                       "basis": T.inferred("rule n")})  # fmt: skip
    T.space(case.export, "lawn")["target"] = "garden"
    case.export["levels"][0]["outdoor"].append(
        T.outdoor("lawn-copy", "lawn", (12, 7, 22, 17), "garden2", level_m=0.5)
    )
    row = _row(case.report(), "export.overlap.ground")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 100.0)
    assert row.message.endswith("lawn and lawn-copy (100.00 m², one 0.50 m over the other)")


def test_a_room_drawn_again_2_cm_up_cannot_stand_in_for_a_second_room():
    """Review 4, finding 2: bed-2 left out and bed-1 drawn again on a level 3.02 m up made
    two bedrooms of 33.12 m² against a target that names no level."""
    case = Case()
    case.targets["spaces"][2].pop("level")
    upper = case.export["levels"][1]
    upper["spaces"] = [s for s in upper["spaces"] if s["id"] != "bed-2"]
    copy = T.room("bed-1b", (2, 2, 7, 6), "bedroom")
    case.export["levels"].append(
        {"key": "upper-b", "name": "Upper b", "floor_level_m": 3.02, "spaces": [copy]}
    )
    report = case.report()
    assert _row(report, "space.bedroom.area").status is CheckStatus.PASS  # 33.12, as reported
    row = _row(report, "export.overlap.upper")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 20.0)
    assert row.message == (
        "level upper: spaces share floor: bed-1 and bed-1b (20.00 m², one 0.02 m over the other)"
    )


# ------------------------------------------------------------------ review 5
def _split_level(case: Case, space: dict) -> None:
    """A split level 1.5 m up, between the ground (0 m) and the upper level (3 m)."""
    case.export["levels"].append(
        {"key": "split", "name": "Split", "floor_level_m": 1.5, "spaces": [space]}
    )


def test_a_stair_shared_by_split_levels_is_drawn_on_each_and_passes():
    """Review 5, finding 1: one flight between levels 1.5 m apart, drawn on both, is no place
    drawn twice: a stair, lift or shaft serves every level it passes."""
    case = Case()
    _split_level(case, T.hall("stair-s", (2, 7, 4, 9)))  # over the ground hall, under the landing
    report = case.report()
    assert _row(report, "export.overlap.ground").status is CheckStatus.PASS
    assert _row(report, "export.overlap.upper").status is CheckStatus.PASS


@pytest.mark.parametrize(
    "space",
    [
        T.room("study", (2, 7, 4, 9), None),
        T.room("store", (2, 7, 4, 9), None, kind="shaft"),  # 4 m² of shaft is judged a room
    ],
    ids=["room", "big shaft"],
)
def test_a_room_on_a_split_level_over_the_stair_still_fails(space):
    case = Case()
    _split_level(case, space)
    report = case.report()
    ground = _row(report, "export.overlap.ground")
    assert (ground.status, ground.measured) == (CheckStatus.FAIL, 4.0)
    assert ground.message == (
        f"level ground: spaces share floor: hall and {space['id']} "
        "(4.00 m², one 1.50 m over the other)"
    )
    upper = _row(report, "export.overlap.upper")
    assert (upper.status, upper.measured) == (CheckStatus.FAIL, 2.0)


def test_terraces_drawn_a_little_over_one_another_share_that_floor():
    """Review 5, finding 2 (a): 0.3 m apart, 0.1 m over one another along 5 m: 0.5 m²."""
    case = Case()
    ground = case.export["levels"][0]["outdoor"]
    ground.append(T.outdoor("low", "terrace", (15, 0, 18, 5), level_m=0.0))
    ground.append(T.outdoor("high", "terrace", (17.9, 0, 21, 5), level_m=0.3))
    row = _row(case.report(), "export.overlap.ground")
    assert (row.status, row.measured) == (CheckStatus.FAIL, 0.5)
