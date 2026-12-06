"""The feasibility sheet: arithmetic on the targets before anything is drawn (S13-03).

Twin targets (tests/study_twins.py): living 24, kitchen 16 on the ground level, bedrooms
30 on the upper level, all clear m²; walls 20 % of a room's grid area, circulation at
least 25 % of the gross floor area; parcel 500 m², 50 m² unusable, terrace at least 12 m².
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from house_ai.cli.study_cmds import render_sheet
from house_ai.study import feasibility

from . import study_twins as T


def _limit(doc: dict, quantity: str) -> dict:
    return next(lim for lim in doc["site_limits"] if lim["quantity"] == quantity)


def test_the_twin_targets_can_all_hold_and_the_sums_are_exact():
    sheet = feasibility(T.targets())
    assert sheet.conflicts == []
    assert {ln.key: ln.value for ln in sheet.lines} == {
        "rooms_grid_min_m2": 87.5,  # 70 / 0.8
        "gross_min_m2": 116.7,  # 87.5 / 0.75
        "circulation_share_left": 0.4167,  # 1 - 87.5 / 150
        "floor_area_slack_m2": 33.3,  # 150 - 116.7
        "level_ground_gross_min_m2": 66.7,  # (24 + 16) / 0.8 / 0.75
        "level_upper_gross_min_m2": 50.0,  # 30 / 0.8 / 0.75
        "cover_min_m2": 66.7,
        "outdoor_hard_min_m2": 12.0,
        "built_and_paved_share_min": 0.1574,  # (66.7 + 12) / 500
        "lawn_max_m2": 371.3,  # 500 - 66.7 - 12 - 50
    }
    assert sheet.value("gross_min_m2") == 116.7
    assert sheet.value("no_such_line") is None


def test_every_figure_used_is_listed_with_its_source_and_standing():
    assert feasibility(T.targets()).based_on == [
        "wall_share = 0.2 of a room's grid area (agent inference; source: twin studies)",
        "circulation_share_min = 0.25 of the gross floor area "
        "(agent inference; source: twin studies)",
        "gross_floor_area_m2 at most 150 (agent inference; source: rule a)",
        "parcel_area_m2 = 500 m² (agent inference; source: drawn parcel)",
        "unusable_land_m2 = 50 m² (agent inference; source: boundary strips)",
        "lawn_m2 at least 90 (agent inference; source: rule b)",
        "built_and_paved_share at most 0.25 (agent inference; source: rule c)",
    ]


def test_an_owner_confirmed_limit_is_shown_as_the_owners():
    doc = T.targets_doc()
    _limit(doc, "lawn_m2")["basis"] = T.owner("rule b", "stmt-004")
    doc["parcel_area_m2"]["basis"] = T.owner("survey", "stmt-005")
    on_record = feasibility(T.targets(doc), statement_ids=frozenset({"stmt-004", "stmt-005"}))
    assert "lawn_m2 at least 90 (owner, stmt-004; source: rule b)" in on_record.based_on
    assert "parcel_area_m2 = 500 m² (owner, stmt-005; source: survey)" in on_record.based_on


def test_a_figure_is_the_owners_only_when_its_statement_is_on_record():
    doc = T.targets_doc()
    _limit(doc, "lawn_m2")["basis"] = T.owner("rule b", "stmt-004")
    doc["assumptions"]["wall_share"]["basis"] = T.owner("twin studies", "stmt-004")
    not_looked_up = feasibility(T.targets(doc)).based_on
    assert (
        "lawn_m2 at least 90 (cited as the owner's, stmt-004 not looked up: no project was "
        "given; source: rule b)"
    ) in not_looked_up
    assert not_looked_up[0] == (
        "wall_share = 0.2 of a room's grid area (cited as the owner's, stmt-004 not looked up: "
        "no project was given; source: twin studies)"
    )
    for record in (frozenset({"stmt-001"}), frozenset()):
        forged = feasibility(T.targets(doc), statement_ids=record).based_on
        assert (
            "lawn_m2 at least 90 (cited as the owner's, stmt-004 is not an owner statement on "
            "record; source: rule b)"
        ) in forged
        assert not [line for line in forged if "(owner, " in line]


def test_an_assumption_is_listed_as_the_agents():
    doc = T.targets_doc()
    doc["parcel_area_m2"]["basis"] = {"source": "survey CAD", "status": "assumption"}
    assert (
        "parcel_area_m2 = 500 m² (agent assumption; source: survey CAD)"
        in feasibility(T.targets(doc), statement_ids=frozenset({"stmt-001"})).based_on
    )


def test_a_floor_area_limit_below_the_sum_of_the_rooms_is_a_conflict():
    doc = T.targets_doc()
    _limit(doc, "gross_floor_area_m2")["max"] = 110.0
    sheet = feasibility(T.targets(doc))
    assert [c.key for c in sheet.conflicts] == ["floor_area"]
    conflict = sheet.conflicts[0]
    assert conflict.involves == ["gross_floor_area_m2", "living", "kitchen", "bedroom"]
    assert conflict.message == (
        "The rooms at their smallest sizes need at least 116.7 m² of floor; the limit is 110 m². "
        "At the limit only 20.4% of the floor is left for halls, stairs and lift, and the lowest "
        "share a comparable design reached is 25.0%. Raise the limit, shrink rooms or drop one."
    )
    assert sheet.value("circulation_share_left") == 0.2045  # 1 - 87.5 / 110


def test_a_limit_exactly_at_the_sum_is_not_a_conflict():
    doc = T.targets_doc()
    _limit(doc, "gross_floor_area_m2")["max"] = 116.7
    assert feasibility(T.targets(doc)).conflicts == []


def test_a_lawn_target_the_land_cannot_give_is_a_conflict():
    doc = T.targets_doc()
    _limit(doc, "lawn_m2")["min"] = 371.4
    sheet = feasibility(T.targets(doc))
    assert [(c.key, c.involves) for c in sheet.conflicts] == [("lawn", ["lawn_m2", "terrace"])]
    assert sheet.conflicts[0].message.startswith(
        "The land allows a lawn of at most 371.3 m²; the target is at least 371.4 m²."
    )
    _limit(doc, "lawn_m2")["min"] = 371.3
    assert feasibility(T.targets(doc)).conflicts == []


def test_paved_share_and_building_cover_limits_are_compared():
    doc = T.targets_doc()
    _limit(doc, "built_and_paved_share")["max"] = 0.15
    doc["site_limits"].append(
        {"quantity": "building_cover_m2", "max": 60.0, "basis": T.inferred("rule j")}
    )
    sheet = feasibility(T.targets(doc))
    assert [c.key for c in sheet.conflicts] == ["building_cover", "built_and_paved_share"]
    assert sheet.conflicts[0].message == (
        "Level ground alone needs at least 66.7 m² of ground; the cover limit is 60 m²."
    )
    assert sheet.conflicts[1].message == (
        "Building and paving take at least 15.7% of the parcel; the limit is 15.0%."
    )
    assert sheet.conflicts[0].involves == ["building_cover_m2", "level ground"]
    assert sheet.conflicts[1].involves == ["built_and_paved_share", "terrace"]


@pytest.mark.parametrize(
    ("cover_max", "share_max", "conflicts"),
    [
        (66.7, 0.1574, []),  # exactly the sums: no conflict
        (66.6, 0.1574, ["building_cover"]),
        (66.7, 0.1573, ["built_and_paved_share"]),
    ],
)
def test_cover_and_paved_share_conflict_only_past_the_limit(cover_max, share_max, conflicts):
    doc = T.targets_doc()
    _limit(doc, "built_and_paved_share")["max"] = share_max
    doc["site_limits"].append(
        {"quantity": "building_cover_m2", "max": cover_max, "basis": T.inferred("rule j")}
    )
    assert [c.key for c in feasibility(T.targets(doc)).conflicts] == conflicts


def test_an_outdoor_target_that_asks_for_planting_is_not_added_to_the_paving():
    doc = T.targets_doc()
    doc["spaces"] += [
        {"id": "orchard", "name": "Orchard", "place": "outdoor", "surface": "planted",
         "min_area_m2": 300.0, "basis": T.inferred("rule n")},
        {"id": "court", "name": "Court", "place": "outdoor", "surface": "paved",
         "min_area_m2": 20.0, "basis": T.inferred("rule o")},
    ]  # fmt: skip
    sheet = feasibility(T.targets(doc))
    assert sheet.value("outdoor_hard_min_m2") == 32.0  # terrace 12 + court 20, no orchard
    assert sheet.value("lawn_max_m2") == 351.3  # 500 - 66.7 - 32 - 50
    assert sheet.conflicts == []
    assert "orchard: planted, not paving" in sheet.not_counted


def test_a_floor_area_limit_of_zero_is_a_conflict_not_a_crash():
    doc = T.targets_doc()
    _limit(doc, "gross_floor_area_m2")["max"] = 0.0
    sheet = feasibility(T.targets(doc))
    assert [c.key for c in sheet.conflicts] == ["floor_area"]
    assert sheet.conflicts[0].message == "The floor-area limit is 0 m²: no room fits."
    assert sheet.value("circulation_share_left") is None
    assert sheet.value("lawn_max_m2") == 371.3  # the land sums are still made


def test_a_room_given_to_the_grid_lines_gets_no_wall_added():
    doc = T.targets_doc()
    doc["spaces"][1]["area_basis"] = "grid"  # kitchen 16 m² to the grid lines
    sheet = feasibility(T.targets(doc))
    assert sheet.value("rooms_grid_min_m2") == 83.5  # 54 / 0.8 + 16
    assert sheet.lines[0].how == (
        "54 m² clear / (1 - 0.2) + 16 m² given to the grid lines, over 3 targets"
    )


def test_what_is_left_out_of_the_sums_is_named():
    doc = T.targets_doc()
    doc["spaces"] += [
        {"id": "store", "name": "Store", "basis": T.inferred("rule k")},
        {"id": "sauna", "name": "Sauna", "required": False, "min_area_m2": 6.0,
         "basis": T.inferred("rule l")},
        {"id": "study", "name": "Study", "min_area_m2": 8.0, "basis": T.inferred("rule m")},
    ]  # fmt: skip
    doc["site_limits"] = [lim for lim in doc["site_limits"] if lim["quantity"] != "lawn_m2"]
    sheet = feasibility(T.targets(doc))
    assert sheet.not_counted == [
        "store: no minimum area given",
        "sauna: not required",
        "study: no level given, so not in any level's sum",
        "no max limit on building_cover_m2: not compared",
        "no min limit on lawn_m2: not compared",
        "no study on record was given: the limits are untested",
    ]
    assert (
        sheet.value("rooms_grid_min_m2") == 97.5
    )  # (70 + 8) / 0.8: the study counts, the others do not
    assert sheet.value("cover_min_m2") == 66.7  # the study is on no level


def test_without_assumptions_or_levels_the_sheet_says_what_it_could_not_compute():
    doc = T.targets_doc()
    doc["assumptions"] = None
    sheet = feasibility(T.targets(doc))
    assert (sheet.lines, sheet.conflicts) == ([], [])
    assert sheet.not_counted == [
        "no planning assumptions in the targets: nothing computed",
        "no study on record was given: the limits are untested",
    ]

    doc = T.targets_doc()
    for t in doc["spaces"]:
        t.pop("level", None)
    doc["parcel_area_m2"] = None
    sheet = feasibility(T.targets(doc))
    assert [ln.key for ln in sheet.lines] == [
        "rooms_grid_min_m2", "gross_min_m2", "circulation_share_left", "floor_area_slack_m2",
    ]  # fmt: skip
    assert sheet.not_counted[-2] == (
        "no target names its level: building cover and land not computed"
    )

    doc = T.targets_doc()
    doc["parcel_area_m2"] = None
    sheet = feasibility(T.targets(doc))
    assert sheet.value("cover_min_m2") == 66.7
    assert sheet.value("lawn_max_m2") is None
    assert sheet.not_counted[-2] == "no parcel area in the targets: land use not computed"


def test_a_room_with_no_owner_size_counts_at_its_planning_size_and_is_named_as_assumed():
    doc = T.targets_doc()
    doc["spaces"].append(
        {"id": "store", "name": "Store", "level": "upper",
         "planning_area_m2": {"value": 4.0, "basis": T.inferred("as drawn in the twin")},
         "basis": T.inferred("rule k")}
    )  # fmt: skip
    sheet = feasibility(T.targets(doc))
    assert sheet.value("rooms_grid_min_m2") == 92.5  # (70 + 4) / 0.8
    assert sheet.value("level_upper_gross_min_m2") == 56.7  # (30 + 4) / 0.8 / 0.75
    assert sheet.value("floor_area_slack_m2") == 26.7  # 150 - 123.3
    assert sheet.based_on[2] == (
        "indoor sizes assumed where the owner gave none: store 4 m² "
        "(each with its source in the targets file)"
    )
    assert "store: no minimum area given" not in sheet.not_counted


def test_a_planning_size_is_refused_beside_an_owner_minimum():
    doc = T.targets_doc()
    doc["spaces"][0]["planning_area_m2"] = {"value": 30.0, "basis": T.inferred("x")}
    with pytest.raises(ValidationError, match="takes no planning area as well"):
        T.targets(doc)


def test_the_slack_is_negative_when_the_rooms_do_not_fit():
    doc = T.targets_doc()
    _limit(doc, "gross_floor_area_m2")["max"] = 110.0
    assert feasibility(T.targets(doc)).value("floor_area_slack_m2") == -6.7  # 110 - 116.7


# ------------------------------------------------- studies on record (precedents)
def test_a_study_on_record_that_meets_every_site_limit_proves_they_can_be_met_together():
    sheet = feasibility(T.targets(), [T.export()])
    assert sheet.unproven is None
    (twin,) = sheet.precedents
    assert twin.study_id == "twin"
    assert twin.values == {
        "gross_floor_area_m2": 140.0,
        "lawn_m2": 96.0,
        "built_and_paved_share": 0.214,
        "circulation_share": 0.3571,
        "cut_m3": 120.0,
    }
    assert (twin.misses, twin.not_reported, twin.meets_all) == ([], [], True)
    assert "no study on record was given: the limits are untested" not in sheet.not_counted


def test_limits_no_study_on_record_meets_together_are_unproven():
    doc = T.targets_doc()
    _limit(doc, "lawn_m2")["min"] = 100.0  # the twin has 96
    small = T.export_doc()  # a second study: bigger lawn, but over the floor-area limit
    small["study_id"] = "twin-b"
    T.space(small, "balcony")["polygon"] = T.rect(12, 5, 14, 7)  # off the lawn: lawn 100
    small["levels"][1]["spaces"].append(T.room("den", (12, 2, 15, 6), "bedroom"))  # 152 m²
    sheet = feasibility(T.targets(doc), [T.export(), T.export(small)])
    assert [(p.study_id, p.misses) for p in sheet.precedents] == [
        ("twin", ["lawn_m2"]),
        ("twin-b", ["gross_floor_area_m2"]),
    ]
    assert sheet.precedents[1].values["lawn_m2"] == 100.0
    assert sheet.unproven == (
        "None of the 2 studies on record meets all the site limits together. Treat the limits "
        "as untested: do not promise them before a study meets them."
    )
    assert sheet.conflicts == []  # unproven is not a proven conflict


def test_one_study_that_meets_every_limit_is_enough_beside_one_that_does_not():
    big = T.export_doc()
    big["study_id"] = "twin-big"
    big["levels"][1]["spaces"].append(T.room("den", (12, 2, 15, 6), "bedroom"))  # 152 m²
    for exports in ([T.export(), T.export(big)], [T.export(big), T.export()]):
        sheet = feasibility(T.targets(), exports)
        assert sorted((p.study_id, p.meets_all) for p in sheet.precedents) == [
            ("twin", True),
            ("twin-big", False),
        ]
        assert sheet.unproven is None
    assert feasibility(T.targets(), [T.export(big)]).unproven == (
        "None of the 1 studies on record meets all the site limits together. Treat the limits "
        "as untested: do not promise them before a study meets them."
    )


def test_a_study_on_record_is_measured_on_the_targets_parcel():
    """A study that drew a larger parcel proves nothing about the limits on the real one."""
    doc = T.export_doc()
    doc["parcel"] = T.rect(0, 0, 50, 40)
    T.space(doc, "lawn")["polygon"] = T.rect(30, 20, 40, 30)  # off the real land
    (twin,) = feasibility(T.targets(), [T.export(doc)]).precedents
    assert (twin.values["lawn_m2"], twin.values["built_and_paved_share"]) == (0.0, 0.214)
    assert (twin.misses, twin.meets_all) == (["parcel", "lawn_m2"], False)
    # With only an area in the targets, a parcel of another size is still a miss.
    area_only = T.targets_doc()
    area_only.pop("parcel")
    (twin,) = feasibility(T.targets(area_only), [T.export(doc)]).precedents
    assert (twin.values["lawn_m2"], twin.misses) == (100.0, ["parcel"])
    (clean,) = feasibility(T.targets(area_only), [T.export()]).precedents
    assert clean.meets_all is True


def test_a_study_that_does_not_report_a_limited_number_proves_nothing_about_it():
    doc = T.export_doc()
    doc["reported"] = []
    sheet = feasibility(T.targets(), [T.export(doc)])
    (twin,) = sheet.precedents
    assert (twin.misses, twin.not_reported, twin.meets_all) == ([], ["cut_m3"], False)
    assert sheet.unproven == (
        "None of the 1 studies on record meets all the site limits together. Treat the limits "
        "as untested: do not promise them before a study meets them."
    )
    assert (
        "  - twin: gross_floor_area_m2 140, lawn_m2 96, built_and_paved_share 0.214, "
        "circulation_share 0.3571: misses nothing; does not report cut_m3"
    ) in render_sheet(sheet).splitlines()


def test_a_floor_area_limit_under_the_sum_by_less_than_a_square_metre_is_a_conflict():
    """Review 3, finding 2: the rooms need 116.7 m²; a limit of 116.2 m² is too small."""
    doc = T.targets_doc()
    _limit(doc, "gross_floor_area_m2")["max"] = 116.2
    assert [c.key for c in feasibility(T.targets(doc)).conflicts] == ["floor_area"]


def test_with_no_site_limits_no_study_on_record_can_leave_them_unproven():
    """A study on another parcel meets nothing; with no site limits there is nothing to prove."""
    doc = T.targets_doc()
    doc["site_limits"] = []
    elsewhere = T.export_doc()
    elsewhere["parcel"] = T.rect(0, 0, 25, 21)
    sheet = feasibility(T.targets(doc), [T.export(elsewhere)])
    assert [(p.study_id, p.misses) for p in sheet.precedents] == [("twin", ["parcel"])]
    assert sheet.unproven is None
