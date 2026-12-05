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


def test_a_green_roof_is_neither_lawn_nor_paving():
    doc = T.export_doc()
    doc["levels"][1]["outdoor"].append(T.outdoor("roof", "green_roof", (2, 8, 12, 10), level_m=3.0))
    values = M.measure(T.export(doc))
    assert round(values[Quantity.LAWN_M2], 2) == 96.0
    assert round(values[Quantity.PLANTED_M2], 2) == 112.0
    assert round(values[Quantity.BUILT_AND_PAVED_M2], 2) == 107.0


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
