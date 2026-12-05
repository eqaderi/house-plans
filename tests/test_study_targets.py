"""Design targets and study exports: what the schemas refuse (ADR 0036, S13-02, S13-04)."""

from __future__ import annotations

import copy

import pytest
from pydantic import ValidationError

from house_ai.domain.epistemics import Epistemic
from house_ai.domain.study import Basis, DesignTargets, Quantity, StudyExport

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
        {"quantity": "gross_floor_area_m2", "limit": 160.0, "basis": T.inferred("agent")}
    ]
    with pytest.raises(ValidationError, match="needs an owner statement"):
        DesignTargets.model_validate(doc)
    doc["growth_allowances"][0]["basis"] = T.owner("owner said so", "stmt-009")
    assert DesignTargets.model_validate(doc).growth_allowances[0].limit == 160.0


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
        (lambda d: d["spaces"][0].update(colour="red"), "Extra inputs are not permitted"),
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
    ],
)  # fmt: skip
def test_exports_the_schema_refuses(change, message):
    doc = T.export_doc()
    change(doc)
    with pytest.raises(ValidationError, match=message):
        StudyExport.model_validate(doc)
