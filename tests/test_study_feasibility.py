"""The feasibility sheet: arithmetic on the targets before anything is drawn (S13-03).

Twin targets (tests/study_twins.py): living 24, kitchen 16 on the ground level, bedrooms
30 on the upper level, all clear m²; walls 20 % of a room's grid area, circulation at
least 25 % of the gross floor area; parcel 500 m², 50 m² unusable, terrace at least 12 m².
"""

from __future__ import annotations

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
    assert (
        "lawn_m2 at least 90 (owner, stmt-004; source: rule b)"
        in feasibility(T.targets(doc)).based_on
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
    assert sheet.not_counted == ["no planning assumptions in the targets: nothing computed"]

    doc = T.targets_doc()
    for t in doc["spaces"]:
        t.pop("level", None)
    doc["parcel_area_m2"] = None
    sheet = feasibility(T.targets(doc))
    assert [ln.key for ln in sheet.lines] == [
        "rooms_grid_min_m2", "gross_min_m2", "circulation_share_left",
    ]  # fmt: skip
    assert sheet.not_counted[-1] == (
        "no target names its level: building cover and land not computed"
    )

    doc = T.targets_doc()
    doc["parcel_area_m2"] = None
    sheet = feasibility(T.targets(doc))
    assert sheet.value("cover_min_m2") == 66.7
    assert sheet.value("lawn_max_m2") is None
    assert sheet.not_counted[-1] == "no parcel area in the targets: land use not computed"
