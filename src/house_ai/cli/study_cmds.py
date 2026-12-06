"""CLI commands for design studies: the feasibility sheet and the judge (ADR 0036).

Both read files and store nothing: a design study is exploratory.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from pydantic import ValidationError

from house_ai.domain.study import CheckStatus, DesignTargets, StudyExport, StudyReport
from house_ai.orchestration.statements import owner_statements
from house_ai.storage import ProjectStore
from house_ai.storage.hashing import load_document
from house_ai.storage.projects import resolve_project_dir
from house_ai.study import FeasibilitySheet, feasibility, judge

from .exit_codes import EXIT_FAIL, EXIT_OK, EXIT_USAGE

#: Who a statement must be stated by to count as the owner's word.
OWNER = "owner"

_WORD = {CheckStatus.PASS: "pass", CheckStatus.FAIL: "FAIL", CheckStatus.NOT_CHECKED: "not checked"}


def _out(text: str = "") -> None:
    print(text)


class _BadFile(Exception):
    pass


def _load(path: str, model):
    file = Path(path)
    if not file.is_file():
        raise _BadFile(f"no such file: {path}")
    try:
        document = load_document(file)
    except (ValueError, yaml.YAMLError) as exc:  # a JSON error is a ValueError
        raise _BadFile(f"UNREADABLE {path}: {exc}") from exc
    except RecursionError as exc:
        raise _BadFile(f"UNREADABLE {path}: nested too deep to read") from exc
    try:
        return model.model_validate(document)
    except ValidationError as exc:
        raise _BadFile(f"INVALID {path}\n{exc}") from exc
    except RecursionError as exc:
        raise _BadFile(f"INVALID {path}: nested too deep to validate") from exc


def _statement_ids(project: str | None) -> frozenset[str] | None:
    if project is None:
        return None
    folder = resolve_project_dir(project)
    if not (folder / "project.json").is_file():
        raise _BadFile(f"no such project: {project}")
    statements = owner_statements(ProjectStore(folder))
    return frozenset(st.id for st in statements if st.stated_by == OWNER)


def report_json(report: StudyReport) -> str:
    """The report as the file ``--out`` writes; every writer of a report uses this."""
    return json.dumps(report.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n"


def render_sheet(sheet: FeasibilitySheet) -> str:
    out = [
        f"Feasibility sheet for {sheet.project_id} (lower bounds from the targets; nothing drawn)",
        "",
    ]
    for ln in sheet.lines:
        value = f"{ln.value:.1%}" if ln.unit == "share" else f"{ln.value:g} {ln.unit}"
        out.append(f"  {ln.label}: {value}   [{ln.how}]")
    out += ["", "Based on:"] + [f"  - {b}" for b in sheet.based_on]
    if sheet.precedents:
        out += ["", "Studies on record against the site limits:"]
        for p in sheet.precedents:
            values = ", ".join(f"{k} {v:g}" for k, v in p.values.items())
            verdict = "meets all" if p.meets_all else "misses " + ", ".join(p.misses or ["nothing"])
            if p.not_reported:
                verdict += "; does not report " + ", ".join(p.not_reported)
            out.append(f"  - {p.study_id}: {values}: {verdict}")
    if sheet.not_counted:
        out += ["", "Not counted:"] + [f"  - {n}" for n in sheet.not_counted]
    out.append("")
    if sheet.conflicts:
        out.append(
            f"CONFLICT: {len(sheet.conflicts)} set(s) of targets cannot all hold, "
            'given the figures under "Based on"'
        )
        out += [f"  - {c.key}: {c.message}" for c in sheet.conflicts]
    else:
        out.append("No conflict found by arithmetic. This does not prove a layout exists.")
    if sheet.unproven:
        out.append(f"UNPROVEN: {sheet.unproven}")
    return "\n".join(out)


def render_report(report: StudyReport) -> str:
    out = [report.result_line, f"Export sha256: {report.export_sha256}"]
    if report.previous_sha256:
        out.append(f"Previous export sha256: {report.previous_sha256}")
    out += ["", "Measured:"]
    for m in report.measurements:
        value = f"{m.value:.1%}" if m.unit == "share" else f"{m.value:g} {m.unit}"
        out.append(f"  {m.quantity.value}: {value} ({m.method.value})")
    if report.floor_area_by_level_m2:
        levels = ", ".join(f"{k} {v:g} m²" for k, v in report.floor_area_by_level_m2.items())
        out.append(f"  floor area by level: {levels} (measured)")
    out += ["", "Checks:"]
    order = {CheckStatus.FAIL: 0, CheckStatus.NOT_CHECKED: 1, CheckStatus.PASS: 2}
    for c in sorted(report.checks, key=lambda c: order[c.status]):
        out.append(f"  {_WORD[c.status]:11} {c.id}: {c.message}")
    return "\n".join(out)


def cmd_study_feasibility(args: argparse.Namespace) -> int:
    try:
        targets = _load(args.targets, DesignTargets)
    except _BadFile as exc:
        print(exc)
        return EXIT_USAGE
    try:
        precedents = [_load(path, StudyExport) for path in args.precedent or []]
        statements = _statement_ids(args.project)
    except _BadFile as exc:
        print(exc)
        return EXIT_USAGE
    try:
        sheet = feasibility(targets, precedents, statements)
    except ValidationError as exc:  # a sum or a measurement that is not a finite number
        source = "a target or a study on record" if precedents else "a target"
        print(f"UNMEASURABLE: {source} gives a number that is not finite\n{exc}")
        return EXIT_USAGE
    _out(sheet.model_dump_json(indent=2) if args.json else render_sheet(sheet))
    return EXIT_FAIL if sheet.conflicts else EXIT_OK


def cmd_study_check(args: argparse.Namespace) -> int:
    try:
        export = _load(args.export, StudyExport)
        targets = _load(args.targets, DesignTargets)
        previous = _load(args.previous, StudyExport) if args.previous else None
        statements = _statement_ids(args.project)
        if args.out and not Path(args.out).resolve().parent.is_dir():
            raise _BadFile(f"no such folder for --out: {Path(args.out).parent}")
        if args.out and Path(args.out).is_dir():
            raise _BadFile(f"--out is a folder, not a file: {args.out}")
        try:
            report = judge(export, targets, previous, statements)
        except ValidationError as exc:  # a measurement that is not a finite number
            raise _BadFile(f"UNMEASURABLE {args.export}\n{exc}") from exc
    except _BadFile as exc:
        print(exc)
        return EXIT_USAGE
    text = report_json(report)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    _out(text.rstrip("\n") if args.json else render_report(report))
    return EXIT_FAIL if report.failed else EXIT_OK


def register(sub, actor_arg=None) -> None:
    st = sub.add_parser(
        "study", help="judge a hand-made design study against the owner's targets (exploratory)"
    )
    st = st.add_subparsers(dest="sub", required=True)

    s = st.add_parser(
        "feasibility", help="add up the targets before drawing; exit 1 when they cannot all hold"
    )
    s.add_argument("targets", help="design targets file (YAML or JSON)")
    s.add_argument(
        "--precedent",
        action="append",
        help="export of a study on record; repeat it. Shows whether any study meets the limits",
    )
    s.add_argument(
        "--project", help="project directory or name: cited owner statements are looked up in it"
    )
    s.add_argument("--json", action="store_true", help="print the sheet as JSON")
    s.set_defaults(func=cmd_study_feasibility)

    s = st.add_parser(
        "check", help="measure a study export and compare it with the targets; exit 1 on any FAIL"
    )
    s.add_argument("export", help="study export file (JSON or YAML)")
    s.add_argument("--targets", required=True, help="design targets file (YAML or JSON)")
    s.add_argument(
        "--previous", help="export of the study before this one: turns on the no-growth rule"
    )
    s.add_argument(
        "--project", help="project directory or name: cited owner statements are looked up in it"
    )
    s.add_argument("--out", help="also write the report as JSON to this file")
    s.add_argument("--json", action="store_true", help="print the report as JSON")
    s.set_defaults(func=cmd_study_check)
