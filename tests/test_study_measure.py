"""Measurements from a study export's polygons alone (S13-04). Synthetic data."""

from __future__ import annotations

import pytest
from shapely.geometry import Polygon, box

from house_ai.domain.epistemics import ClaimStatus
from house_ai.domain.study import Quantity
from house_ai.study import measuring as M

from . import study_twins as T


def test_the_twin_measures_as_its_docstring_says():
    values = {q: M.rounded(q, v) for q, v in M.measure(T.export()).items()}
    assert values == {
        Quantity.GROSS_FLOOR_AREA_M2: 140.0,
        Quantity.BUILDING_COVER_M2: 80.0,
        Quantity.BUILT_AND_PAVED_M2: 107.0,
        Quantity.BUILT_AND_PAVED_SHARE: 0.214,
        Quantity.LAWN_M2: 96.0,
        Quantity.PLANTED_M2: 112.0,
        Quantity.CIRCULATION_M2: 50.0,
        Quantity.CIRCULATION_SHARE: 0.3571,
        Quantity.ROOM_COUNT: 4.0,
    }


def test_a_slab_drawn_over_the_lawn_takes_it_away():
    doc = T.export_doc()
    doc["levels"][0]["outdoor"].append(T.outdoor("deck", "terrace", (16, 10, 21, 13)))
    values = M.measure(T.export(doc))
    assert round(values[Quantity.LAWN_M2], 2) == 81.0  # 96 - 5 x 3
    assert round(values[Quantity.BUILT_AND_PAVED_M2], 2) == 122.0


def test_a_garden_stair_on_the_lawn_is_hard_ground():
    doc = T.export_doc()
    doc["levels"][0]["outdoor"].append(T.outdoor("steps", "stair", (20, 15, 22, 17)))
    values = M.measure(T.export(doc))
    assert round(values[Quantity.LAWN_M2], 2) == 92.0  # 96 - 2 x 2
    assert round(values[Quantity.BUILT_AND_PAVED_M2], 2) == 111.0


def test_a_lawn_drawn_over_the_house_or_past_the_boundary_adds_nothing():
    doc = T.export_doc()
    T.space(doc, "lawn")["polygon"] = T.rect(2, 2, 30, 17)  # over the house and 5 m past x = 25
    values = M.measure(T.export(doc))
    # Inside the parcel the strip x 2..25, y 2..17 is 345 m²; the building (80), terrace (15),
    # path (8 x ... only y 10..14 of it: 2 x 4 = 8) and balcony (4) lie on it.
    assert round(values[Quantity.LAWN_M2], 2) == 345.0 - 80.0 - 15.0 - 8.0 - 4.0


def test_a_green_roof_is_neither_lawn_nor_planted_ground_nor_paving():
    """Drawn on bare ground, where counting it as any of the three would change a number."""
    doc = T.export_doc()
    doc["levels"][1]["outdoor"].append(T.outdoor("roof", "green_roof", (20, 0, 24, 2), level_m=3.0))
    values = M.measure(T.export(doc))
    assert round(values[Quantity.LAWN_M2], 2) == 96.0
    assert round(values[Quantity.PLANTED_M2], 2) == 112.0
    assert round(values[Quantity.BUILT_AND_PAVED_M2], 2) == 107.0


def test_built_and_paved_is_seen_from_above_surfaces_that_overlap_count_once():
    doc = T.export_doc()
    doc["levels"][0]["outdoor"].append(T.outdoor("deck", "terrace", (13, 2, 17, 7)))
    values = M.measure(T.export(doc))
    assert round(values[Quantity.BUILT_AND_PAVED_M2], 2) == 117.0  # the deck adds 2 x 5, not 20


def test_paving_past_the_boundary_is_not_paving_of_the_parcel():
    doc = T.export_doc()
    T.space(doc, "path")["polygon"] = T.rect(-1, 10, 4, 14)  # 1 m outside, 2 m more inside
    values = M.measure(T.export(doc))
    assert round(values[Quantity.BUILT_AND_PAVED_M2], 2) == 115.0  # 107 + 2 x 4
    assert round(values[Quantity.BUILT_AND_PAVED_SHARE], 4) == 0.23


def test_land_is_measured_on_the_parcel_given_not_on_the_exports_own():
    doc = T.export_doc()
    doc["parcel"] = T.rect(0, 0, 50, 40)
    T.space(doc, "lawn")["polygon"] = T.rect(30, 20, 40, 30)
    export = T.export(doc)
    own = M.quantities(export)
    assert (own[Quantity.LAWN_M2], own[Quantity.BUILT_AND_PAVED_SHARE]) == (100.0, 0.0535)
    site = T.targets().parcel.polygon
    real = M.quantities(export, site)
    assert (real[Quantity.LAWN_M2], real[Quantity.BUILT_AND_PAVED_SHARE]) == (0.0, 0.214)
    assert [(i, round(a, 2)) for i, a in M.outside_parcel(export, site)] == [("lawn", 100.0)]
    assert M.outside_parcel(export) == []
    assert [m.value for m in M.measurements(export, site) if m.quantity is Quantity.LAWN_M2] == [
        0.0
    ]
    assert M.site_parcel(export, T.targets()) == site
    assert M.site_parcel(export, None) == export.parcel
    no_polygon = T.targets_doc()
    no_polygon.pop("parcel")
    assert M.site_parcel(export, T.targets(no_polygon)) == export.parcel


def test_the_parcel_drawn_is_compared_with_the_targets():
    targets, doc = T.targets(), T.export_doc()
    assert M.parcel_matches(T.export(doc), targets) is True
    doc["parcel"] = T.rect(0, 0, 25, 20.001)  # 0.025 m² more
    assert M.parcel_matches(T.export(doc), targets) is False
    assert round(M.parcel_difference(T.export(doc).parcel, targets.parcel.polygon), 3) == 0.025
    doc["parcel"] = T.rect(0, 0, 25, 20.0004)  # 0.01 m²: drawing noise
    assert M.parcel_matches(T.export(doc), targets) is True
    bare = T.targets_doc()
    bare.pop("parcel")
    bare["parcel_area_m2"] = None
    assert M.parcel_matches(T.export(), T.targets(bare)) is None


def test_floor_area_by_level():
    doc = T.export_doc()
    doc["levels"][1]["spaces"].append(T.room("den", (2, 8, 6, 10), "bedroom"))
    assert M.floor_area_by_level(T.export(doc)) == {"ground": 80.0, "upper": 68.0}


def test_a_shaft_above_one_square_metre_counts_as_a_room():
    doc = T.export_doc()
    doc["levels"][1]["spaces"] += [
        T.room("riser", (2, 8, 3, 9), None, kind="shaft"),  # 1.0 m²
        T.room("tank", (4, 8, 6, 10), None, kind="shaft"),  # 4.0 m²
    ]
    export = T.export(doc)
    assert M.measure(export)[Quantity.ROOM_COUNT] == 5.0
    assert M.room_ids(export) == {"living", "kitchen", "bed-1", "bed-2", "tank"}
    assert M.measure(export)[Quantity.CIRCULATION_M2] == 51.0  # the riser is no room


def test_the_clear_floor_a_room_has_at_least_and_at_most():
    """The twin's clear polygons lie 0.2 m inside the grid outline."""
    export = T.export()
    kitchen = export.levels[0].spaces[1]  # 4 x 5 m, clear 3.6 x 4.6 = 16.56 m²
    assert round(M.floor_at_least(kitchen, 0.25).area, 4) == 16.56  # the drawn polygon holds it
    assert round(M.floor_at_least(kitchen, 0.1).area, 4) == 18.24  # 3.8 x 4.8: walls of 0.1 m
    assert round(M.floor_at_most(kitchen, 0.15).area, 4) == 16.56
    assert round(M.floor_at_most(kitchen, 0.3).area, 4) == 14.96  # 3.4 x 4.4
    assert M.clear_off_bounds(export, 0.15, 0.25) == []
    assert M.clear_off_bounds(export, 0.2, 0.2) == []  # inclusive
    off = [(i, round(a, 4), round(b, 4)) for i, a, b in M.clear_off_bounds(export, 0.15, 0.19)]
    assert off == [  # 5.62 x 4.62 - 25.76; 3.62 x 4.62 - 16.56
        ("living", 0.2044, 0.0), ("kitchen", 0.1644, 0.0),
        ("bed-1", 0.1644, 0.0), ("bed-2", 0.1644, 0.0),
    ]  # fmt: skip
    off = [(i, round(a, 4), round(b, 4)) for i, a, b in M.clear_off_bounds(export, 0.21, 0.25)]
    assert off == [  # 25.76 - 5.58 x 4.58; 16.56 - 3.58 x 4.58
        ("living", 0.0, 0.2036), ("kitchen", 0.0, 0.1636),
        ("bed-1", 0.0, 0.1636), ("bed-2", 0.0, 0.1636),
    ]  # fmt: skip


def test_halls_and_risers_are_not_held_to_the_wall_faces_of_rooms():
    doc = T.export_doc()
    T.space(doc, "hall")["clear_polygon"] = T.rect(2, 7, 12, 10)  # no walls drawn
    assert M.clear_off_bounds(T.export(doc), 0.15, 0.25) == []


def test_without_a_clear_polygon_the_bounds_are_the_shrunk_grid_polygon():
    doc = T.export_doc()
    T.space(doc, "kitchen").pop("clear_polygon")
    kitchen = T.export(doc).levels[0].spaces[1]
    assert round(M.floor_at_least(kitchen, 0.25).area, 4) == 15.75  # 3.5 x 4.5
    assert round(M.floor_at_most(kitchen, 0.15).area, 4) == 17.39  # 3.7 x 4.7
    assert M.clear_off_bounds(T.export(doc), 0.15, 0.25) == []


SLIT = 0.0001


@pytest.mark.parametrize(
    "outline",
    [
        box(8, 2, 12, 7).difference(box(8.3, 3, 11.7, 3 + SLIT)),  # a slit as a hole
        box(8, 2, 12, 7).difference(box(8, 3, 11.7, 3 + SLIT)),  # a notch cut from the side
        box(8, 2, 12, 7).difference(box(10, 3, 10.45, 6)),  # a 0.45 m notch-hole
        box(8, 2, 12, 7).union(box(9, 7, 9 + SLIT, 9.9)).union(box(11, 7, 11 + SLIT, 9.9)),
        box(8, 2, 12, 7).union(box(12, 3, 14.9, 3 + SLIT)),  # a fin pointing out
    ],
    ids=["slit", "notch", "narrow gap", "fins in", "fin out"],
)
def test_slits_notches_and_fins_take_no_floor_from_the_least_a_room_has(outline):
    """Each outline is the twin's 4 x 5 m kitchen with a detail no wall explains; the
    floor deeper than 0.25 m inside stays 3.5 x 4.5 m, less what the detail itself covers."""
    doc = T.export_doc()
    holes = [list(r.coords)[:-1] for r in outline.interiors]
    T.space(doc, "kitchen")["polygon"] = {
        "outer": list(outline.exterior.coords)[:-1],
        "holes": holes,
    }
    T.space(doc, "kitchen").pop("clear_polygon")
    kitchen = T.export(doc).levels[0].spaces[1]
    lost = box(8, 2, 12, 7).difference(outline).area
    assert round(M.floor_at_least(kitchen, 0.25).area + lost, 3) == 15.75


def test_a_notch_wider_than_a_wall_is_part_of_the_room_shape():
    """A 1 m notch is a real corner of the room: the floor around it is shrunk too."""
    doc = T.export_doc()
    notched = box(8, 2, 12, 7).difference(box(10, 2, 11, 4))
    T.space(doc, "kitchen")["polygon"] = {"outer": list(notched.exterior.coords)[:-1]}
    T.space(doc, "kitchen").pop("clear_polygon")
    kitchen = T.export(doc).levels[0].spaces[1]
    # 3.5 x 4.5 less the notch grown by 0.25 m on its three inner sides: 1.5 x 2
    assert round(M.floor_at_least(kitchen, 0.25).area, 4) == 12.75


def test_measurements_list_the_authors_numbers_as_inferred():
    rows = {m.quantity: m for m in M.measurements(T.export())}
    assert len(rows) == 11
    assert rows[Quantity.LAWN_M2].method is ClaimStatus.MEASURED
    assert (rows[Quantity.LAWN_M2].value, rows[Quantity.LAWN_M2].unit) == (96.0, "m²")
    assert rows[Quantity.CUT_M3].method is ClaimStatus.INFERRED
    assert (rows[Quantity.CUT_M3].value, rows[Quantity.CUT_M3].unit) == (120.0, "m³")
    assert rows[Quantity.RETAINING_WALL_M].method is ClaimStatus.INFERRED


def test_wall_share_of_the_twin():
    # clear 25.76 + 16.56 x 3 = 75.44 of 90 m² to the grid lines
    assert M.wall_share(T.export()) == pytest.approx(1 - 75.44 / 90, abs=1e-9)
    doc = T.export_doc()
    T.space(doc, "hall")["clear_polygon"] = T.rect(2.2, 7.2, 11.8, 9.8)  # halls are not rooms
    assert M.wall_share(T.export(doc)) == pytest.approx(1 - 75.44 / 90, abs=1e-9)
    for lv in doc["levels"]:
        for s in lv["spaces"]:
            s.pop("clear_polygon", None)
    assert M.wall_share(T.export(doc)) is None


def test_overlaps_and_crossings_are_found_with_their_areas():
    doc = T.export_doc()
    T.space(doc, "kitchen")["polygon"] = T.rect(7.5, 2, 12, 7)
    T.space(doc, "path")["polygon"] = T.rect(-1, 10, 4, 14)
    T.space(doc, "bed-1")["clear_polygon"] = T.rect(2.2, 2.2, 7.3, 5.8)
    export = T.export(doc)
    assert [(a, b, round(x, 2)) for a, b, x, _ in M.overlaps(export.levels[0])] == [
        ("living", "kitchen", 2.5)
    ]
    assert M.overlaps(export.levels[1]) == []
    assert [(i, round(x, 2)) for i, x in M.outside_parcel(export)] == [("path", 4.0)]
    assert [(i, round(x, 2)) for i, x in M.clear_outside_grid(export)] == [("bed-1", 1.08)]


def test_an_overlap_is_found_between_any_two_spaces_not_only_the_first_two():
    doc = T.export_doc()
    T.space(doc, "kitchen")["polygon"] = T.rect(8, 2, 12, 7.5)  # the second and third space
    T.space(doc, "landing")["polygon"] = T.rect(2, 5.5, 12, 8)  # over both bedrooms
    export = T.export(doc)
    assert [(a, b, round(x, 2)) for a, b, x, _ in M.overlaps(export.levels[0])] == [
        ("kitchen", "hall", 2.0)
    ]
    assert [(a, b, round(x, 2)) for a, b, x, _ in M.overlaps(export.levels[1])] == [
        ("bed-1", "landing", 2.5),
        ("bed-2", "landing", 2.5),
    ]


def test_a_room_or_a_balcony_of_an_upper_level_past_the_boundary_is_found():
    doc = T.export_doc()
    T.space(doc, "bed-2")["polygon"] = T.rect(7, 2, 26, 6)
    T.space(doc, "balcony")["polygon"] = T.rect(24, 7, 27, 9)
    assert [(i, round(x, 2)) for i, x in M.outside_parcel(T.export(doc))] == [
        ("bed-2", 4.0),
        ("balcony", 4.0),
    ]


def test_the_clean_twin_has_no_overlap_or_crossing():
    export = T.export()
    assert [M.overlaps(lv) for lv in export.levels] == [[], []]
    assert M.outside_parcel(export) == []
    assert M.clear_outside_grid(export) == []


@pytest.mark.parametrize(
    ("a", "b", "fits"),
    [
        (5.6, 4.6, True),  # exactly the room
        (4.6, 5.6, True),  # either way round
        (5.61, 4.6, False),
        (5.6, 4.61, False),
        (4.5, 5.5, True),
    ],
)
def test_rectangle_in_a_rectangular_room(a, b, fits):
    assert M.fits_rectangle(box(2.2, 2.2, 7.8, 6.8), a, b) is fits


def test_rectangle_in_an_l_shaped_room_and_around_a_column():
    # L: 6 x 2 arm along x, 2 x 6 arm along y. A 3 x 3 table does not fit; 6 x 2 does.
    ell = Polygon([(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)])
    assert M.fits_rectangle(ell, 6.0, 2.0) is True
    assert M.fits_rectangle(ell, 3.0, 3.0) is False
    assert M.fits_rectangle(ell, 2.0, 2.0) is True
    # 4 x 4 room with a 0.4 m column in the middle: 2 x 2 does not fit, 1.8 x 4 does.
    column = box(1.8, 1.8, 2.2, 2.2)
    room = box(0, 0, 4, 4).difference(column)
    assert M.fits_rectangle(room, 2.0, 2.0) is False
    assert M.fits_rectangle(room, 1.8, 4.0) is True
    assert M.fits_rectangle(room, 1.81, 4.0) is False


def test_the_rectangle_search_tries_every_corner_not_only_the_lowest_left():
    # A 4 x 4 room with a 1 x 1 notch at its lowest-left corner: 4 x 3 fits only from (0, 1).
    notched = Polygon([(1, 0), (4, 0), (4, 4), (0, 4), (0, 1), (1, 1)])
    assert M.fits_rectangle(notched, 4.0, 3.0) is True
    assert M.fits_rectangle(notched, 3.0, 4.0) is True  # only from (1, 0)
    assert M.fits_rectangle(notched, 4.0, 3.01) is False


def test_the_rectangle_search_starts_at_the_corners_of_a_column_too():
    # A 10 x 4 room with a column at x 3 to 4: a 5.5 x 4 table fits only from x = 4.
    room = box(0, 0, 10, 4).difference(box(3, 0.5, 4, 3.5))
    assert M.fits_rectangle(room, 5.5, 4.0) is True
    assert M.fits_rectangle(room, 6.01, 4.0) is False


def test_shafts_that_touch_only_at_a_corner_are_one_piece():
    doc = T.export_doc()
    doc["levels"][1]["spaces"] += [
        T.room("riser-a", (2, 8, 2.8, 8.8), None, kind="shaft"),  # 0.64 m²
        T.room("riser-b", (2.8, 8.8, 3.6, 9.6), None, kind="shaft"),  # 0.64 m², corner to corner
    ]
    assert M.room_ids(T.export(doc)) == {
        "living",
        "kitchen",
        "bed-1",
        "bed-2",
        "riser-a",
        "riser-b",
    }
    T.space(doc, "riser-b")["polygon"] = T.rect(2.9, 8.8, 3.7, 9.6)  # 0.1 m apart
    assert M.room_ids(T.export(doc)) == {"living", "kitchen", "bed-1", "bed-2"}


def test_a_polygon_along_the_axes_is_told_from_a_slanted_one():
    assert M.along_the_axes(box(0, 0, 4, 3)) is True
    assert M.along_the_axes(Polygon([(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)])) is True
    assert M.along_the_axes(Polygon([(5, 2), (8, 5), (5, 8), (2, 5)])) is False
    assert M.along_the_axes(box(0, 0, 4, 4).difference(Polygon([(1, 1), (2, 1), (1, 2)]))) is False


def test_outdoor_surfaces_drawn_where_they_cannot_be():
    assert M.misplaced_outdoor(T.export()) == []
    doc = T.export_doc()
    T.space(doc, "terrace")["polygon"] = T.rect(10, 2, 15, 7)  # 2 m into the kitchen
    doc["levels"][1]["outdoor"].append(
        T.outdoor("roof", "green_roof", (10, 8, 14, 10), level_m=3.0)
    )
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [
        ("terrace", "on indoor floor of level ground", 10.0),
        ("roof", "a green roof with no building under it", 4.0),
    ]


def test_an_outdoor_surface_is_tested_against_every_floor_at_its_height():
    """The terrace drawn on the living room's floor, listed under another level."""
    doc = T.export_doc()
    terrace = T.space(doc, "terrace")
    doc["levels"][0]["outdoor"].remove(terrace)
    terrace["polygon"] = T.rect(2, 2, 5, 7)
    doc["levels"].append({"key": "deck", "name": "Deck", "floor_level_m": 0.0,
                          "outdoor": [terrace]})  # fmt: skip
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [("terrace", "on indoor floor of level ground", 15.0)]
    doc["levels"][2]["floor_level_m"] = 6.0  # listed at 6 m, its own height still 0 m
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [("terrace", "on indoor floor of level ground", 15.0)]
    terrace["level_m"] = 6.0  # a roof terrace above the upper floor: polygons cannot tell
    assert M.misplaced_outdoor(T.export(doc)) == []
    terrace["level_m"] = 3.0  # on the upper floor
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [("terrace", "on indoor floor of level upper", 15.0)]
    terrace["level_m"] = None  # no height of its own: its level's height only
    assert M.misplaced_outdoor(T.export(doc)) == []


@pytest.mark.parametrize(
    ("level_m", "found"),
    [
        (None, ["on indoor floor of level ground"]),
        (0.0, ["on indoor floor of level ground"]),
        (-0.02, ["0.02 m under the indoor floor of level ground, with no headroom"]),
        (1.0, ["1.00 m above the indoor floor of level ground, inside its rooms"]),
        (-1.99, ["1.99 m under the indoor floor of level ground, with no headroom"]),
        (-2.0, []),  # paving under the hall with 2 m to its floor
        (3.0, []),  # a roof terrace on the hall, which the upper floor does not reach over
    ],
)
def test_an_outdoor_surface_is_tested_at_its_own_height_against_every_level(level_m, found):
    """A paved strip drawn over the ground floor's hall, listed under the ground level. Its
    height is its own ``level_m``, else the ground level's; any indoor floor less than 2 m
    above or below that height and under or over the strip makes it impossible."""
    doc = T.export_doc()
    doc["levels"][0]["outdoor"].append(
        T.outdoor("strip", "paved", (2, 8, 5, 10), level_m=level_m)
    )
    misplaced = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert misplaced == [("strip", why, 6.0) for why in found]


def test_ground_paving_listed_under_the_upper_level_is_judged_at_its_own_height():
    """Review 3, finding 7 (b): paving on the ground (``level_m`` 0) under the overhang of
    the upper floor, listed under the upper level, is not on the upper floor; drawn on the
    ground floor's rooms it still is on theirs."""
    doc = T.export_doc()
    doc["levels"][1]["outdoor"].append(T.outdoor("apron", "paved", (12, 2, 14, 6), level_m=0.0))
    doc["levels"][1]["spaces"].append(T.room("bay", (12, 2, 14, 6), None))  # upper overhang
    assert M.misplaced_outdoor(T.export(doc)) == []
    T.space(doc, "apron")["polygon"] = T.rect(10, 2, 14, 6)  # 2 m of it on the kitchen floor
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [("apron", "on indoor floor of level ground", 8.0)]


def test_a_terrace_under_a_split_level_with_no_headroom_is_impossible():
    """Review 3, finding 7 (a): the terrace under a split level 1.2 m above it."""
    doc = T.export_doc()
    doc["levels"].append({"key": "split", "name": "Split", "floor_level_m": 1.2,
                          "spaces": [T.room("study", (12, 2, 15, 7), None)]})  # fmt: skip
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [
        ("terrace", "1.20 m under the indoor floor of level split, with no headroom", 15.0)
    ]


def test_overlaps_between_levels_at_one_height():
    doc = T.export_doc()
    doc["levels"].append({"key": "annex", "name": "Annex", "floor_level_m": 0.004,
                          "spaces": [T.room("den", (11, 2, 14, 6), None)]})  # fmt: skip
    export = T.export(doc)
    ground = export.levels[0]
    assert M.overlaps(ground) == []  # within the level
    assert [(a, b, round(x, 2)) for a, b, x, _ in M.overlaps(ground, export)] == [
        ("kitchen", "den", 4.0)
    ]
    assert M.overlaps(export.levels[1], export) == []  # the upper level is 3 m higher
    assert M.overlaps(export.levels[2], export) == []  # counted once, under the first level


@pytest.mark.parametrize(
    ("height", "found"),
    [
        (0.02, [("kitchen", "den", 4.0, 0.02)]),  # review 4, finding 2: 2 cm up is no storey
        (-1.99, [("kitchen", "den", 4.0, 1.99)]),  # below, still less than 2 m
        (2.0, []),  # a storey: room to stand in the lower one
    ],
)
def test_levels_less_than_2_m_apart_may_not_share_floor(height, found):
    """The copy is the first of two spaces on its level (review 5, finding 2 (c))."""
    doc = T.export_doc()
    doc["levels"].append({"key": "annex", "name": "Annex", "floor_level_m": height,
                          "spaces": [T.room("den", (11, 2, 14, 6), None),
                                     T.room("nook", (2, 15, 4, 17), None)]})  # fmt: skip
    export = T.export(doc)
    got = [(a, b, round(x, 2), round(g, 2)) for a, b, x, g in M.overlaps(export.levels[0], export)]
    assert got == found


def test_a_side_that_slants_by_any_more_than_the_slack_is_off_the_axes():
    """Review 3, finding 2: a side that moves 0.4 m sideways over 5 m is not along an axis."""
    assert M.along_the_axes(box(0, 0, 4, 5)) is True
    assert M.along_the_axes(Polygon([(0, 0), (4, 0), (4.4, 5), (0, 5)])) is False
    assert M.along_the_axes(Polygon([(0, 0), (4, 0), (4.0000005, 5), (0, 5)])) is True


def test_a_rectangle_the_size_of_the_room_fits_despite_rounding():
    """0.1 + 0.2 is 0.30000000000000004 in floating point: the fit has a micrometre of slack."""
    assert M.fits_rectangle(box(0, 0, 0.3, 0.7), 0.1 + 0.2, 0.7) is True
    assert M.fits_rectangle(box(0, 0, 0.3, 0.7), 0.31, 0.7) is False


def test_the_ground_a_target_gets_from_outdoor_surfaces():
    export = T.export()
    lawn = next(o for lv in export.levels for o in lv.outdoor if o.id == "lawn")
    terrace = next(o for lv in export.levels for o in lv.outdoor if o.id == "terrace")
    assert round(M.outdoor_floor([lawn], export, export.parcel).area, 2) == 96.0
    assert round(M.outdoor_floor([terrace, terrace], export, export.parcel).area, 2) == 15.0
    assert round(M.outdoor_floor([terrace, lawn], export, export.parcel).area, 2) == 111.0


@pytest.mark.parametrize(
    ("height", "found"),
    [
        (0.0, [("hall", "stair", 4.0, 0.0)]),  # at one height two halls are one drawn twice
        (0.004, [("hall", "stair", 4.0, 0.0)]),  # shown as 0.00 m apart
        (1.5, []),  # a flight between split levels, drawn on each
    ],
)
def test_stairs_and_halls_of_split_levels_may_share_floor(height, found):
    """Review 5, finding 1: no room on either side, at different heights."""
    doc = T.export_doc()
    doc["levels"].append({"key": "split", "name": "Split", "floor_level_m": height,
                          "spaces": [T.hall("stair", (2, 7, 4, 9))]})  # fmt: skip
    export = T.export(doc)
    got = [(a, b, round(x, 2), g) for a, b, x, g in M.overlaps(export.levels[0], export)]
    assert got == found


def test_a_height_is_compared_as_it_is_shown():
    """Review 5, finding 3: paving 1.995 m under a floor shows as 2.00 m, a storey under it."""
    doc = T.export_doc()
    doc["levels"].append({"key": "split", "name": "Split", "floor_level_m": 1.995,
                          "spaces": [T.room("study", (2, 10, 4, 12), None)]})  # fmt: skip
    assert M.misplaced_outdoor(T.export(doc)) == []  # the path lies under it
    doc["levels"][-1]["floor_level_m"] = 1.994
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    why = "1.99 m under the indoor floor of level split, with no headroom"
    assert found == [("path", why, 4.0)]


def test_a_stair_over_a_room_of_a_split_level_is_still_one_drawn_twice():
    """Review 5, finding 1: the room may be on either level; here the earlier one."""
    doc = T.export_doc()
    doc["levels"].append({"key": "split", "name": "Split", "floor_level_m": 1.5,
                          "spaces": [T.hall("stair", (2, 2, 4, 4))]})  # fmt: skip
    export = T.export(doc)
    got = [(a, b, round(x, 2), g) for a, b, x, g in M.overlaps(export.levels[0], export)]
    assert got == [("living", "stair", 4.0, 1.5)]
