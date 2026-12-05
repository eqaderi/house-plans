"""`house-ai study feasibility` and `house-ai study check` through main(argv) (S13-03, S13-05)."""

from __future__ import annotations

import json

import pytest

from house_ai.cli.main import main
from house_ai.cli.study_cmds import report_json
from house_ai.domain.study import StudyReport

from . import study_twins as T


def _write(tmp_path, name: str, doc: dict) -> str:
    path = tmp_path / name
    path.write_text(json.dumps(doc), encoding="utf-8")
    return str(path)


@pytest.fixture
def files(tmp_path):
    return {
        "export": _write(tmp_path, "export.json", T.export_doc()),
        "targets": _write(tmp_path, "targets.json", T.targets_doc()),
    }


def _limit(doc: dict, quantity: str) -> dict:
    return next(lim for lim in doc["site_limits"] if lim["quantity"] == quantity)


def test_feasibility_prints_the_sums_and_exits_0_when_the_targets_can_hold(files, capsys):
    assert main(["study", "feasibility", files["targets"]]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0] == (
        "Feasibility sheet for twin-house (lower bounds from the targets; nothing drawn)"
    )
    assert (
        "  Smallest floor area: rooms plus halls, stairs and lift: 116.7 m²   [87.5 / (1 - 0.25)]"
        in out
    )
    assert "  Largest lawn the land allows: 371.3 m²   [500 - 66.7 - 12 - 50]" in out
    assert (
        "  Smallest share of the parcel that is built or paved: 15.7%   [(66.7 + 12) / 500]" in out
    )
    assert "  - lawn_m2 at least 90 (agent inference; source: rule b)" in out
    assert out.rstrip().splitlines()[-1] == (
        "No conflict found by arithmetic. This does not prove a layout exists."
    )


def test_feasibility_exits_1_and_names_the_conflict(tmp_path, capsys):
    doc = T.targets_doc()
    _limit(doc, "gross_floor_area_m2")["max"] = 110.0
    assert main(["study", "feasibility", _write(tmp_path, "t.json", doc)]) == 1
    out = capsys.readouterr().out
    assert "CONFLICT: 1 set(s) of targets cannot all hold" in out
    assert (
        "  - floor_area: The rooms at their smallest sizes need at least 116.7 m² of floor" in out
    )


def test_feasibility_compares_studies_on_record_and_says_unproven(tmp_path, files, capsys):
    argv = ["study", "feasibility", files["targets"], "--precedent", files["export"]]
    assert main(argv) == 0
    out = capsys.readouterr().out
    assert (
        "  - twin: gross_floor_area_m2 140, lawn_m2 96, built_and_paved_share 0.214, "
        "circulation_share 0.3571, cut_m3 120: meets all"
    ) in out
    assert "UNPROVEN" not in out

    doc = T.targets_doc()
    _limit(doc, "lawn_m2")["min"] = 100.0
    tight = _write(tmp_path, "tight.json", doc)
    assert main(["study", "feasibility", tight, "--precedent", files["export"]]) == 0
    out = capsys.readouterr().out
    assert "circulation_share 0.3571, cut_m3 120: misses lawn_m2" in out
    assert out.rstrip().splitlines()[-1] == (
        "UNPROVEN: None of the 1 studies on record meets all the site limits together. "
        "Treat the limits as untested: do not promise them before a study meets them."
    )
    assert main(["study", "feasibility", tight, "--precedent", str(tmp_path / "none.json")]) == 2


def test_feasibility_reads_every_precedent_given(tmp_path, files, capsys):
    second = T.export_doc()
    second["study_id"] = "twin-2"
    argv = ["study", "feasibility", files["targets"], "--precedent", files["export"],
            "--precedent", _write(tmp_path, "second.json", second)]  # fmt: skip
    assert main(argv) == 0
    listed = [ln for ln in capsys.readouterr().out.splitlines() if ln.startswith("  - twin")]
    assert [ln.split(":")[0] for ln in listed] == ["  - twin", "  - twin-2"]


def test_a_file_nested_too_deep_is_refused_with_a_usage_exit(tmp_path, files, capsys):
    """Review 3, finding 8: a JSON export nested 100,000 deep ended in a traceback, exit 1."""
    deep = tmp_path / "deep.json"
    deep.write_text("[" * 100_000 + "]" * 100_000, encoding="utf-8")
    assert main(["study", "check", str(deep), "--targets", files["targets"]]) == 2
    assert capsys.readouterr().out.strip() == f"UNREADABLE {deep}: nested too deep to read"
    assert main(["study", "feasibility", str(deep)]) == 2
    assert main(["study", "feasibility", files["targets"], "--precedent", str(deep)]) == 2


def test_feasibility_json(files, capsys):
    assert main(["study", "feasibility", files["targets"], "--json"]) == 0
    sheet = json.loads(capsys.readouterr().out)
    assert sheet["project_id"] == "twin-house"
    assert sheet["conflicts"] == []
    assert sheet["lines"][1] == {
        "key": "gross_min_m2",
        "label": "Smallest floor area: rooms plus halls, stairs and lift",
        "value": 116.7,
        "unit": "m²",
        "how": "87.5 / (1 - 0.25)",
    }


def test_check_passes_the_clean_twin_and_shows_the_result_line_first(files, capsys):
    assert main(["study", "check", files["export"], "--targets", files["targets"]]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith(
        "twin: 0 FAIL, 33 pass, 0 not checked. Limits: 0 confirmed by the owner"
    )
    assert "  floor area by level: ground 80 m², upper 60 m² (measured)" in lines
    assert lines[1] == f"Export sha256: {T.export().digest()}"
    assert not [line for line in lines if line.startswith("Previous export")]
    assert "  lawn_m2: 96 m² (measured)" in lines
    assert "  built_and_paved_share: 21.4% (measured)" in lines
    assert "  cut_m3: 120 m³ (inferred)" in lines
    assert (
        "  pass        export.inside_parcel: every space and outdoor surface lies inside the parcel"
        in lines
    )


def test_check_exits_1_on_a_fail_and_lists_fails_first(tmp_path, files, capsys):
    doc = T.export_doc()
    T.space(doc, "path")["polygon"] = T.rect(-1, 10, 4, 14)
    doc["reported"] = []
    export = _write(tmp_path, "bad.json", doc)
    assert main(["study", "check", export, "--targets", files["targets"]]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("twin: 1 FAIL, 31 pass, 1 not checked.")
    checks = lines[lines.index("Checks:") + 1 :]
    assert (
        checks[0]
        == "  FAIL        export.inside_parcel: reach past the parcel boundary: path (4.00 m²)"
    )
    assert checks[1] == "  not checked site.cut_m3: not checked: the export reports no cut_m3"
    assert checks[2].startswith("  pass ")


def test_check_writes_the_report_and_prints_json(tmp_path, files, capsys):
    out_file = tmp_path / "report.json"
    argv = [
        "study",
        "check",
        files["export"],
        "--targets",
        files["targets"],
        "--out",
        str(out_file),
        "--json",
    ]
    assert main(argv) == 0
    printed = capsys.readouterr().out
    assert printed == out_file.read_text(encoding="utf-8")
    report = StudyReport.model_validate_json(printed)
    assert (report.study_id, report.failed, len(report.checks)) == ("twin", False, 33)
    assert report.floor_area_by_level_m2 == {"ground": 80.0, "upper": 60.0}
    assert printed == report_json(report)


def test_check_with_a_previous_export_applies_the_no_growth_rule(tmp_path, files, capsys):
    doc = T.export_doc()
    doc["levels"][1]["spaces"].append(T.room("den", (2, 8, 6, 10), "bedroom"))
    grown = _write(tmp_path, "grown.json", doc)
    argv = ["study", "check", grown, "--targets", files["targets"], "--previous", files["export"]]
    assert main(argv) == 1
    out = capsys.readouterr().out
    assert (
        "  FAIL        growth.gross_floor_area_m2: gross_floor_area_m2 was 140 m² in twin and is "
        "148 m² now; it may not rise without the owner's word"
    ) in out


def test_check_looks_cited_statements_up_in_the_project(tmp_path, files, capsys):
    project = tmp_path / "proj"
    assert main(["example", "load", str(project), "--actor", "agent:claude-code"]) == 0
    assert main(["statement", "add", str(project), "--subject", "lawn", "--words", "a big lawn",
                 "--channel", "test", "--actor", "agent:claude-code"]) == 0  # fmt: skip
    capsys.readouterr()
    doc = T.targets_doc()
    _limit(doc, "lawn_m2")["basis"] = T.owner("rule b", "stmt-001")
    cited = _write(tmp_path, "cited.json", doc)
    assert main(["statement", "list", str(project)]) == 0
    first_id = capsys.readouterr().out.split()[0]
    assert first_id == "stmt-001"

    argv = ["study", "check", files["export"], "--targets", cited]
    assert main(argv) == 0
    out = capsys.readouterr().out
    assert "  not checked targets.sources: not checked: targets cite stmt-001" in out
    assert (
        "Limits: 0 confirmed by the owner, 1 citing an owner statement that is not verified, "
        "10 agent inferences." in out
    )
    assert main([*argv, "--project", str(project)]) == 0
    out = capsys.readouterr().out
    assert (
        "  pass        targets.sources: every cited owner statement is on record: stmt-001" in out
    )
    assert "Limits: 1 confirmed by the owner, 10 agent inferences." in out

    # Only what the owner said counts: a statement recorded as stated by an agent does not.
    add = ["statement", "add", str(project), "--subject", "lawn", "--words", "90 is fine"]
    assert main([*add, "--stated-by", "agent", "--channel", "x", "--actor", "agent:codex"]) == 0
    _limit(doc, "lawn_m2")["basis"] = T.owner("rule b", "stmt-002")
    by_agent = _write(tmp_path, "by_agent.json", doc)
    capsys.readouterr()
    assert main(["study", "check", files["export"], "--targets", by_agent,
                 "--project", str(project)]) == 1  # fmt: skip
    out = capsys.readouterr().out
    assert "targets cite statements that are not owner statements on record: stmt-002" in out
    assert (
        "Limits: 0 confirmed by the owner, 1 citing an owner statement that is not verified, "
        "10 agent inferences." in out
    )
    _limit(doc, "lawn_m2")["basis"] = T.owner("rule b", "stmt-001")

    sheet = ["study", "feasibility", cited]
    assert main(sheet) == 0
    assert (
        "  - lawn_m2 at least 90 (cited as the owner's, stmt-001 not looked up: no project was "
        "given; source: rule b)" in capsys.readouterr().out
    )
    assert main([*sheet, "--project", str(project)]) == 0
    assert "  - lawn_m2 at least 90 (owner, stmt-001; source: rule b)" in capsys.readouterr().out

    _limit(doc, "lawn_m2")["basis"] = T.owner("rule b", "stmt-777")
    forged = _write(tmp_path, "forged.json", doc)
    assert (
        main(["study", "check", files["export"], "--targets", forged, "--project", str(project)])
        == 1
    )
    assert (
        "  FAIL        targets.sources: targets cite statements that are not owner statements "
        "on record: stmt-777" in capsys.readouterr().out
    )


def test_bad_files_are_refused_with_a_usage_exit(tmp_path, files, capsys):
    assert main(["study", "check", str(tmp_path / "none.json"), "--targets", files["targets"]]) == 2
    assert "no such file" in capsys.readouterr().out
    doc = T.export_doc()
    doc["reported"].append({"quantity": "lawn_m2", "value": 500.0})
    assert (
        main(["study", "check", _write(tmp_path, "x.json", doc), "--targets", files["targets"]])
        == 2
    )
    assert "lawn_m2 is measured by the judge and cannot be reported" in capsys.readouterr().out
    assert main(["study", "feasibility", files["export"]]) == 2
    assert "INVALID" in capsys.readouterr().out


@pytest.mark.filterwarnings("ignore::RuntimeWarning")  # the 1e200 m room overflows in shapely
def test_input_that_cannot_be_read_is_a_usage_error_not_a_fail(tmp_path, files, capsys):
    """Exit 1 means the judge found a FAIL or the sheet a conflict; bad input is exit 2."""
    check = ["study", "check", files["export"], "--targets", files["targets"]]
    assert main([*check, "--project", str(tmp_path / "nosuch")]) == 2
    assert capsys.readouterr().out.startswith("no such project: ")
    assert main(["study", "feasibility", files["targets"], "--project", "nosuch-project"]) == 2
    assert capsys.readouterr().out.strip() == "no such project: nosuch-project"

    broken_yaml = tmp_path / "broken.yaml"
    broken_yaml.write_text("project_id: [unclosed\n", encoding="utf-8")
    assert main(["study", "check", files["export"], "--targets", str(broken_yaml)]) == 2
    assert capsys.readouterr().out.startswith(f"UNREADABLE {broken_yaml}: ")
    assert main(["study", "feasibility", str(broken_yaml)]) == 2
    capsys.readouterr()
    broken_json = tmp_path / "broken.json"
    broken_json.write_text('{"study_id": ', encoding="utf-8")
    assert main(["study", "check", str(broken_json), "--targets", files["targets"]]) == 2
    assert main([*check, "--previous", str(broken_json)]) == 2
    assert main(["study", "feasibility", files["targets"], "--precedent", str(broken_json)]) == 2
    text = tmp_path / "targets.txt"
    text.write_text("{}", encoding="utf-8")
    assert main(["study", "feasibility", str(text)]) == 2
    assert "unsupported document type" in capsys.readouterr().out

    missing = tmp_path / "no-folder" / "report.json"
    assert main([*check, "--out", str(missing)]) == 2
    assert capsys.readouterr().out.strip() == f"no such folder for --out: {missing.parent}"
    assert not missing.parent.exists()
    assert main([*check, "--out", str(tmp_path)]) == 2
    assert capsys.readouterr().out.strip() == f"--out is a folder, not a file: {tmp_path}"

    doc = T.export_doc()
    doc["levels"][1]["spaces"].append(T.room("vast", (0, 0, 1e200, 1e200), None, kind="shaft"))
    vast = _write(tmp_path, "vast.json", doc)
    report = tmp_path / "report.json"
    assert main(["study", "check", vast, "--targets", files["targets"], "--out", str(report)]) == 2
    assert capsys.readouterr().out.startswith(f"UNMEASURABLE {vast}")
    assert not report.exists()  # refused input leaves no report behind, not even an empty one
    assert main([*check, "--project", "nosuch-project", "--out", str(report)]) == 2
    assert capsys.readouterr().out.strip() == "no such project: nosuch-project"
    assert not report.exists()
    assert main(["study", "feasibility", files["targets"], "--precedent", vast]) == 2
    assert capsys.readouterr().out.startswith(
        "UNMEASURABLE: a target or a study on record gives a number that is not finite"
    )
    tiny = T.targets_doc()
    _limit(tiny, "gross_floor_area_m2")["max"] = 5e-324  # a sum divided by it is not finite
    tiny_file = _write(tmp_path, "tiny.json", tiny)
    capsys.readouterr()
    assert main(["study", "feasibility", tiny_file]) == 2
    assert capsys.readouterr().out.splitlines()[0] == (
        "UNMEASURABLE: a target gives a number that is not finite"
    )


def _tree(root) -> dict[str, bytes]:
    return {
        str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()
    }


def test_the_study_commands_store_nothing(tmp_path, files, monkeypatch, capsys):
    """Not beside the inputs, not in the folder they run in, not in the project they read."""
    project, cwd = tmp_path / "proj", tmp_path / "cwd"
    cwd.mkdir()
    assert main(["example", "load", str(project), "--actor", "agent:claude-code"]) == 0
    assert main(["statement", "add", str(project), "--subject", "lawn", "--words", "a big lawn",
                 "--channel", "test", "--actor", "agent:claude-code"]) == 0  # fmt: skip
    monkeypatch.chdir(cwd)
    before = _tree(tmp_path)
    assert len(before) > 3  # the two input files and the project record
    check = ["study", "check", files["export"], "--targets", files["targets"]]
    earlier = T.export_doc()
    earlier["study_id"] = "twin-before"
    previous = _write(tmp_path, "previous.json", earlier)
    before = _tree(tmp_path)
    assert main([*check, "--previous", previous, "--project", str(project)]) == 0
    assert f"Previous export sha256: {T.export(earlier).digest()}" in capsys.readouterr().out
    sheet = ["study", "feasibility", files["targets"], "--precedent", files["export"]]
    assert main([*sheet, "--project", str(project)]) == 0
    assert _tree(tmp_path) == before
    assert list(cwd.iterdir()) == []
    assert main([*check, "--out", "report.json"]) == 0  # --out writes that one file
    assert [p.name for p in cwd.iterdir()] == ["report.json"]
    capsys.readouterr()
