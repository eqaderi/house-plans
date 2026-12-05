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
        "export.overlap.ground",
        "export.overlap.upper",
        "export.inside_parcel",
        "export.clear_inside_grid",
        "export.targets_known",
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
        "twin: 0 FAIL, 29 pass, 0 not checked. Limits: 0 confirmed by the owner, "
        "9 agent inferences. Exploratory study: size, garden, rooms and growth only; "
        "no engineering check."
    )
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
    assert bedrooms.message.startswith("Bedrooms: 33.12 m² clear, within 30 to 34 m²")
    assert _row(report, "space.terrace.area").message.startswith(
        "Terrace: 15 m², within at least 12 m²"
    )


def test_an_owner_confirmed_limit_is_shown_as_the_owners_and_counted():
    case = Case(statements=STATEMENTS)
    _limit(case.targets, "lawn_m2")["basis"] = T.owner("rule b", "stmt-002")
    report = case.report()
    lawn = _row(report, "site.lawn_m2")
    assert (lawn.limit_status, lawn.confirmed_by) == (Epistemic.PREFERENCE, "stmt-002")
    assert lawn.message.endswith("(owner's limit, stmt-002; source: rule b)")
    assert "Limits: 1 confirmed by the owner, 8 agent inferences." in report.result_line
    assert _row(report, "targets.sources").message == (
        "every cited owner statement is on record: stmt-002"
    )


# ------------------------------------------------------------- the seeded twins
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


SEEDS: dict[CheckCode, Callable[[Case], tuple[str, float]]] = {
    CheckCode.SPACES_OVERLAP: _overlap,
    CheckCode.OUTSIDE_PARCEL: _outside,
    CheckCode.CLEAR_OUTSIDE_GRID: _clear_outside,
    CheckCode.UNKNOWN_TARGET: _unknown_target,
    CheckCode.TARGET_SOURCE: _false_confirmation,
    CheckCode.SITE_LIMIT: _too_big,
    CheckCode.SPACE_AREA: _split_kitchen,
    CheckCode.SPACE_CLEAR_RECTANGLE: _narrow_living,
    CheckCode.SPACE_COUNT: _extra_kitchen,
    CheckCode.SPACE_MISSING: _no_kitchen,
    CheckCode.SPACE_LEVEL: _bedrooms_downstairs,
    CheckCode.SPACE_UNLISTED: _room_nobody_asked_for,
    CheckCode.GROWTH: _grown,
}


def test_every_check_the_judge_can_make_has_a_seeded_twin():
    assert set(SEEDS) == set(CheckCode)


@pytest.mark.parametrize("code", list(CheckCode), ids=lambda c: c.value)
def test_each_check_fails_on_its_seeded_twin_with_the_measured_value(code):
    case = Case()
    row_id, measured = SEEDS[code](case)
    report = case.report()
    row = _row(report, row_id)
    assert (row.code, row.status, row.measured) == (code, CheckStatus.FAIL, measured)
    assert report.failed is True
    assert report.result_line.startswith(f"twin: {report.count(CheckStatus.FAIL)} FAIL, ")


@pytest.mark.parametrize("code", [c for c in CheckCode if c is not CheckCode.GROWTH],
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

    assert message(_overlap) == ("level ground: spaces share floor: living and kitchen (2.50 m²)")
    assert message(_outside) == "reach past the parcel boundary: path (4.00 m²)"
    assert message(_clear_outside) == (
        "clear floor drawn outside the room's own outline: kitchen (1.38 m²)"
    )
    assert message(_unknown_target) == (
        "spaces answer to targets that are not in the targets file: salon"
    )
    assert message(_false_confirmation) == (
        "targets cite owner statements that are not on record: stmt-099"
    )
    assert message(_too_big) == (
        "gross_floor_area_m2 is 152 m², outside the limit of at most 150 m² "
        "(agent inference, not confirmed by the owner; source: rule a)"
    )
    assert message(_split_kitchen) == (
        "Kitchen: 21.16 m² clear, outside 16 to 17 m² "
        "(agent inference, not confirmed by the owner; source: rule g)"
    )
    assert message(_narrow_living) == (
        "Living room: a 4.5 x 5.5 m rectangle fits in none of living "
        "(agent inference, not confirmed by the owner; source: rule f)"
    )
    assert message(_extra_kitchen) == (
        "Kitchen: 2 space(s) answer to it (kitchen, bed-2); the target is 1"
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
    assert [c.id for c in report.checks if c.id.startswith(("space.", "program."))] == [
        "program.unlisted"
    ]
    row = _row(report, "program.unlisted")
    assert row.status is CheckStatus.NOT_CHECKED
    assert row.message == (
        "not checked: the export maps no space to a target, so no room was compared with the "
        "targets"
    )
    assert report.result_line.startswith("twin: 0 FAIL, 11 pass, 1 not checked.")


def test_a_room_sized_on_clear_floor_with_no_clear_polygon_is_not_checked():
    case = Case()
    T.space(case.export, "living").pop("clear_polygon")
    report = case.report()
    area, rectangle = _row(report, "space.living.area"), _row(report, "space.living.rectangle")
    assert (area.status, rectangle.status) == (CheckStatus.NOT_CHECKED, CheckStatus.NOT_CHECKED)
    assert area.message == (
        "not checked: Living room is sized on clear floor and living gives no clear polygon"
    )
    assert rectangle.message == (
        "not checked: Living room needs a clear polygon and living gives none"
    )
    # Sized to the grid lines instead, the same room is measured: 6 x 5 m.
    case.targets["spaces"][0].update(area_basis="grid", min_area_m2=29.0, max_area_m2=31.0)
    area = _row(case.report(), "space.living.area")
    assert (area.status, area.measured) == (CheckStatus.PASS, 30.0)


def test_with_no_clear_polygon_anywhere_the_clear_check_is_not_checked():
    case = Case()
    for lv in case.export["levels"]:
        for s in lv["spaces"]:
            s.pop("clear_polygon", None)
    row = _row(case.report(), "export.clear_inside_grid")
    assert row.message == "not checked: no space in the export gives a clear polygon"


def test_a_cited_owner_statement_cannot_be_looked_up_without_a_project():
    case = Case()
    _limit(case.targets, "lawn_m2")["basis"] = T.owner("rule b", "stmt-002")
    row = _row(case.report(), "targets.sources")
    assert row.status is CheckStatus.NOT_CHECKED
    assert row.message == (
        "not checked: targets cite stmt-002 as the owner's confirmation, and no project was "
        "given to look the statements up in"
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
        ("growth.cut_m3", "pass", 120.0),
        ("growth.retaining_wall_m", "pass", 30.0),
        ("growth.lawn_m2", "pass", 96.0),
    ]
    assert report.previous_study_id == "twin-before"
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
        ("growth.cut_m3", "fail", 150.5),
        ("growth.retaining_wall_m", "pass", 30.0),
        ("growth.lawn_m2", "fail", 91.0),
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
    growth = [c.status for c in case.report().checks if c.code is CheckCode.GROWTH]
    assert growth == [CheckStatus.PASS] * 6


def test_only_an_owner_allowance_lets_a_quantity_grow_and_only_up_to_it():
    case = Case(statements=STATEMENTS)
    _grown(case)
    case.targets["growth_allowances"] = [
        {"quantity": "gross_floor_area_m2", "limit": 148.0, "basis": T.owner("owner", "stmt-001")},
        {"quantity": "room_count", "limit": 5.0, "basis": T.owner("owner", "stmt-001")},
    ]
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

    case.targets["growth_allowances"][0]["basis"] = T.owner("owner", "stmt-555")
    assert _row(case.report(), "targets.sources").status is CheckStatus.FAIL


def test_growth_of_a_number_one_study_does_not_report_is_not_checked():
    case = Case()
    _before(case)
    case.previous["reported"] = []
    report = case.report()
    assert _row(report, "growth.cut_m3").message == "not checked: twin-before reports no cut_m3"
    case.previous = T.export_doc()
    case.export["reported"] = []
    assert _row(case.report(), "growth.cut_m3").message == "not checked: twin reports no cut_m3"
