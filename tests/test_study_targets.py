"""Design targets and study exports: what the schemas refuse (ADR 0036, S13-02, S13-04)."""

from __future__ import annotations

import copy

import pytest
from pydantic import ValidationError

from house_ai.domain.epistemics import Epistemic
from house_ai.domain.study import (
    MAY_NOT_RISE,
    MAY_NOT_SHRINK,
    REPORTED_QUANTITIES,
    Basis,
    DesignTargets,
    Quantity,
    StudyExport,
)

from . import study_twins as T


def test_the_twin_targets_and_export_validate():
    targets, export = T.targets(), T.export()
    assert [t.id for t in targets.spaces] == ["living", "kitchen", "bedroom", "terrace"]
    assert targets.site_limit(Quantity.LAWN_M2).min == 90.0
    assert targets.site_limit(Quantity.FILL_M3) is None
    assert [lv.key for lv in export.levels] == ["ground", "upper"]
    assert export.reported_value(Quantity.CUT_M3) == 120.0
    assert export.reported_value(Quantity.FILL_M3) is None


def test_a_target_is_an_inference_unless_it_says_otherwise():
    basis = Basis(source="rule a")
    assert basis.status is Epistemic.INFERENCE
    assert basis.owner_confirmed is False


def test_an_owner_target_must_cite_the_owner_statement():
    with pytest.raises(ValidationError, match="must cite the owner statement"):
        Basis(source="rule a", status="preference")
    basis = Basis(source="rule a", status="preference", confirmed_by="stmt-007")
    assert basis.owner_confirmed is True


def test_an_inference_cannot_carry_an_owner_confirmation():
    with pytest.raises(ValidationError, match="status is not preference"):
        Basis(source="rule a", confirmed_by="stmt-007")


@pytest.mark.parametrize("status", ["verified_fact", "professional_approval", "unknown"])
def test_a_target_cannot_be_a_fact_or_an_approval(status):
    with pytest.raises(ValidationError, match="inference, an assumption or a preference"):
        Basis(source="rule a", status=status)


def test_only_the_owner_can_allow_growth():
    doc = T.targets_doc()
    doc["growth_allowances"] = [
        {"study_id": "twin", "quantity": "gross_floor_area_m2", "limit": 160.0,
         "basis": T.inferred("agent")}
    ]  # fmt: skip
    with pytest.raises(ValidationError, match="needs an owner statement"):
        DesignTargets.model_validate(doc)
    doc["growth_allowances"][0]["basis"] = {"source": "agent", "status": "assumption"}
    with pytest.raises(ValidationError, match="needs an owner statement"):
        DesignTargets.model_validate(doc)
    doc["growth_allowances"][0]["basis"] = T.owner("owner said so", "stmt-009")
    assert DesignTargets.model_validate(doc).growth_allowances[0].limit == 160.0


def test_an_allowance_names_its_study_and_a_quantity_the_growth_rule_covers():
    assert MAY_NOT_RISE == (
        Quantity.GROSS_FLOOR_AREA_M2, Quantity.BUILT_AND_PAVED_M2, Quantity.ROOM_COUNT,
        Quantity.CIRCULATION_M2, Quantity.CUT_M3, Quantity.RETAINING_WALL_M,
    )  # fmt: skip
    assert MAY_NOT_SHRINK == (Quantity.LAWN_M2,)
    doc = T.targets_doc()
    allowance = {"study_id": "twin", "quantity": "planted_m2", "limit": 100.0,
                 "basis": T.owner("owner said so", "stmt-009")}  # fmt: skip
    doc["growth_allowances"] = [allowance]
    with pytest.raises(ValidationError, match="no growth rule covers planted_m2"):
        DesignTargets.model_validate(doc)
    allowance["quantity"] = "lawn_m2"
    doc["growth_allowances"] = [allowance, dict(allowance, study_id="twin-2")]
    assert len(DesignTargets.model_validate(doc).growth_allowances) == 2
    doc["growth_allowances"] = [allowance, dict(allowance)]
    with pytest.raises(ValidationError, match="duplicate growth allowance for lawn_m2 in twin"):
        DesignTargets.model_validate(doc)
    allowance.pop("study_id")
    doc["growth_allowances"] = [allowance]
    with pytest.raises(ValidationError, match="study_id"):
        DesignTargets.model_validate(doc)


def test_the_author_may_report_only_what_the_judge_cannot_measure():
    assert REPORTED_QUANTITIES == {Quantity.CUT_M3, Quantity.FILL_M3, Quantity.RETAINING_WALL_M}
    for quantity in Quantity:
        doc = T.export_doc()
        doc["reported"] = [{"quantity": quantity.value, "value": 1.0}]
        if quantity in REPORTED_QUANTITIES:
            assert StudyExport.model_validate(doc).reported_value(quantity) == 1.0
        else:
            with pytest.raises(ValidationError, match="cannot be reported by the author"):
                StudyExport.model_validate(doc)


def test_every_basis_in_the_targets_file_is_listed():
    doc = T.targets_doc()
    doc["spaces"][0]["min_area_m2"] = None
    doc["spaces"][0]["planning_area_m2"] = {"value": 24.0, "basis": T.inferred("as drawn")}
    doc["growth_allowances"] = [
        {"study_id": "twin", "quantity": "lawn_m2", "limit": 90.0,
         "basis": T.owner("owner said so", "stmt-009")}
    ]  # fmt: skip
    assert [(name, b.source) for name, b in DesignTargets.model_validate(doc).bases()] == [
        ("site limit gross_floor_area_m2", "rule a"),
        ("site limit lawn_m2", "rule b"),
        ("site limit built_and_paved_share", "rule c"),
        ("site limit circulation_share", "rule d"),
        ("site limit cut_m3", "rule e"),
        ("space living", "rule f"),
        ("space living planning area", "as drawn"),
        ("space kitchen", "rule g"),
        ("space bedroom", "rule h"),
        ("space terrace", "rule i"),
        ("parcel_area_m2", "drawn parcel"),
        ("parcel", "site record"),
        ("wall_take", "twin walls"),
        ("assumption wall_share", "twin studies"),
        ("assumption circulation_share_min", "twin studies"),
        ("assumption unusable_land_m2", "boundary strips"),
        ("growth allowance lawn_m2 for twin", "owner said so"),
    ]
    bare = {"project_id": "bare"}
    assert DesignTargets.model_validate(bare).bases() == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d["site_limits"].append(copy.deepcopy(d["site_limits"][0])),
         "duplicate site limit on gross_floor_area_m2"),
        (lambda d: d["spaces"].append(copy.deepcopy(d["spaces"][0])),
         "duplicate space target living"),
        (lambda d: d["site_limits"][0].update(min=200.0), "min 200.0 is above max 150.0"),
        (lambda d: d["site_limits"][0].pop("max"), "has neither min nor max"),
        (lambda d: d["spaces"][0].update(min_area_m2=30.0), "min area 30.0 is above max 28.0"),
        (
            lambda d: d["assumptions"]["wall_share"].update(value=1.0),
            "wall_share is a share below 1",
        ),
        (
            lambda d: d["assumptions"]["circulation_share_min"].update(value=1.0),
            "circulation_share_min is a share below 1",
        ),
        (lambda d: d["parcel_area_m2"].update(value=0.0), "parcel_area_m2 must be above 0"),
        (lambda d: d["parcel_area_m2"].update(value=503.0),
         "parcel polygon is 500.00 m² and parcel_area_m2 says 503"),
        (lambda d: d["parcel_area_m2"].update(value=497.0),
         "parcel polygon is 500.00 m² and parcel_area_m2 says 497"),
        (lambda d: d["wall_take"].update(min_m=0.3), "wall take: min 0.3 is above max 0.25"),
        (lambda d: d["spaces"][0].update(surface="terrace"),
         "target living: only an outdoor target names a surface"),
        (lambda d: d["spaces"][0].update(clear_rectangle_m=(4.5, 5.5)),
         "Extra inputs are not permitted"),
        (lambda d: d["spaces"][0].update(colour="red"), "Extra inputs are not permitted"),
        (lambda d: d["spaces"][2].update(max_count=0), "greater than or equal to 1"),
        (lambda d: d["wall_take"].update(min_m=0.0, max_m=0.0), "greater than 0"),
        (lambda d: d["spaces"][1].update(min_area_m2=0.0), "greater than 0"),
    ],
)  # fmt: skip
def test_targets_the_schema_refuses(change, message):
    doc = T.targets_doc()
    change(doc)
    with pytest.raises(ValidationError, match=message):
        DesignTargets.model_validate(doc)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d["levels"][1].update(key="ground"), "duplicate level ground"),
        (lambda d: T.space(d, "bed-2").update(id="living"), "duplicate space or outdoor living"),
        (lambda d: d["reported"].append({"quantity": "cut_m3", "value": 1.0}),
         "duplicate reported cut_m3"),
        (lambda d: d["reported"].append({"quantity": "lawn_m2", "value": 500.0}),
         "lawn_m2 is measured by the judge and cannot be reported"),
        (lambda d: d["reported"].append({"quantity": "gross_floor_area_m2", "value": 1.0}),
         "gross_floor_area_m2 is measured by the judge and cannot be reported"),
        (lambda d: d.update(levels=[]), "at least 1 item"),
        (lambda d: T.space(d, "living").update(status="pass"), "Extra inputs are not permitted"),
        (lambda d: d.update(revises="twin"), "study twin cannot revise itself"),
        (lambda d: T.space(d, "bed").update(id="path"), "duplicate space or outdoor path"),
    ],
)  # fmt: skip
def test_exports_the_schema_refuses(change, message):
    doc = T.export_doc()
    change(doc)
    with pytest.raises(ValidationError, match=message):
        StudyExport.model_validate(doc)


def test_a_parcel_area_within_half_a_percent_of_the_polygon_is_accepted():
    doc = T.targets_doc()
    doc["parcel_area_m2"]["value"] = 502.0
    assert DesignTargets.model_validate(doc).parcel.polygon.area_m2 == 500.0
    doc["spaces"][3]["surface"] = "terrace"
    assert DesignTargets.model_validate(doc).spaces[3].surface == "terrace"


def test_a_minimum_equal_to_its_maximum_is_accepted():
    doc = T.targets_doc()
    doc["site_limits"][0].update(min=150.0)
    doc["spaces"][1].update(min_area_m2=17.0)
    doc["wall_take"].update(min_m=0.25)
    targets = DesignTargets.model_validate(doc)
    assert (targets.site_limits[0].min, targets.spaces[1].min_area_m2, targets.wall_take.min_m) == (
        150.0, 17.0, 0.25,
    )  # fmt: skip
