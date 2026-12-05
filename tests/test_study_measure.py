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


def test_the_floor_walls_take_per_metre_of_outline():
    export = T.export()
    takes = {s.id: M.wall_take(s) for lv in export.levels for s in lv.spaces}
    assert takes["living"] == pytest.approx(4.24 / 22, abs=1e-9)
    assert takes["kitchen"] == pytest.approx(3.44 / 18, abs=1e-9)
    assert (takes["hall"], takes["landing"]) == (None, None)  # no clear polygon
    assert M.unbelieved_clear(export, 0.15, 0.25) == []
    assert M.unbelieved_clear(export, 0.192, 0.25) == [
        ("kitchen", 0.191), ("bed-1", 0.191), ("bed-2", 0.191),
    ]  # fmt: skip
    assert M.unbelieved_clear(export, 0.15, 0.192) == [("living", 0.193)]
    # A room with a column: the hole's outline counts as outline.
    doc = T.export_doc()
    T.space(doc, "living")["polygon"] = {
        "outer": [(2, 2), (8, 2), (8, 7), (2, 7)],
        "holes": [[(4, 4), (5, 4), (5, 5), (4, 5)]],
    }
    living = T.export(doc).levels[0].spaces[0]
    assert M.wall_take(living) == pytest.approx((29.0 - 25.76) / 26, abs=1e-9)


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
    assert [(a, b, round(x, 2)) for a, b, x in M.overlaps(export.levels[0])] == [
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
    assert [(a, b, round(x, 2)) for a, b, x in M.overlaps(export.levels[0])] == [
        ("kitchen", "hall", 2.0)
    ]
    assert [(a, b, round(x, 2)) for a, b, x in M.overlaps(export.levels[1])] == [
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


def test_a_polygon_along_the_axes_is_told_from_a_slanted_one():
    assert M.along_the_axes(box(0, 0, 4, 3)) is True
    assert M.along_the_axes(Polygon([(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)])) is True
    assert M.along_the_axes(Polygon([(5, 2), (8, 5), (5, 8), (2, 5)])) is False
    assert M.along_the_axes(box(0, 0, 4, 4).difference(Polygon([(1, 1), (2, 1), (1, 2)]))) is False


def test_slits_notches_and_thin_columns_add_no_outline():
    room = box(2, 2, 8, 7)
    assert M.outline_length(room) == pytest.approx(22.0, abs=1e-6)
    slit = box(2.3, 2.2, 7.7, 2.2001)
    assert room.difference(slit).length == pytest.approx(32.8, abs=1e-3)  # as drawn
    assert M.outline_length(room.difference(slit)) == pytest.approx(22.0, abs=1e-3)
    notch = box(2, 2.2, 7.7, 2.2001)  # cut in from the side
    assert M.outline_length(room.difference(notch)) == pytest.approx(22.0, abs=1e-3)
    thin_column = box(4, 4, 4.4, 4.4)  # 0.4 m: under half a metre
    assert M.outline_length(room.difference(thin_column)) == pytest.approx(22.0, abs=1e-3)
    column = box(4, 4, 5, 5)  # 1 m: its sides are outline
    assert M.outline_length(room.difference(column)) == pytest.approx(26.0, abs=1e-3)
    ell = Polygon([(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)])  # a real L keeps its outline
    assert M.outline_length(ell) == pytest.approx(24.0, abs=1e-6)


def test_outdoor_surfaces_drawn_where_they_cannot_be():
    assert M.misplaced_outdoor(T.export()) == []
    doc = T.export_doc()
    T.space(doc, "terrace")["polygon"] = T.rect(10, 2, 15, 7)  # 2 m into the kitchen
    doc["levels"][1]["outdoor"].append(T.outdoor("roof", "green_roof", (10, 8, 14, 10)))
    found = [(i, why, round(a, 2)) for i, why, a in M.misplaced_outdoor(T.export(doc))]
    assert found == [
        ("terrace", "on indoor floor of level ground", 10.0),
        ("roof", "a green roof with no building under it", 4.0),
    ]


def test_overlaps_between_levels_at_one_height():
    doc = T.export_doc()
    doc["levels"].append({"key": "annex", "name": "Annex", "floor_level_m": 0.004,
                          "spaces": [T.room("den", (11, 2, 14, 6), None)]})  # fmt: skip
    export = T.export(doc)
    ground = export.levels[0]
    assert M.overlaps(ground) == []  # within the level
    assert [(a, b, round(x, 2)) for a, b, x in M.overlaps(ground, export)] == [
        ("kitchen", "den", 4.0)
    ]
    assert M.overlaps(export.levels[1], export) == []  # the upper level is 3 m higher
    assert M.overlaps(export.levels[2], export) == []  # counted once, under the first level
    doc["levels"][2]["floor_level_m"] = 0.02
    assert M.overlaps(T.export(doc).levels[0], T.export(doc)) == []
