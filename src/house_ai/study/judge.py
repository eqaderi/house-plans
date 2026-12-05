"""The judge: compare one study export with the owner's targets.

Every row is computed here from the export, the targets and, when given, the previous
export. Nothing in the inputs lets a study's author set a row to pass (ADR 0036).
"""

from __future__ import annotations

from collections import defaultdict

from house_ai.domain.epistemics import ClaimStatus
from house_ai.domain.study import (
    QUANTITY_UNITS,
    REPORTED_QUANTITIES,
    AreaBasis,
    Basis,
    CheckCode,
    CheckStatus,
    DesignTargets,
    Quantity,
    SpaceKind,
    SpaceTarget,
    StudyCheck,
    StudyExport,
    StudyOutdoor,
    StudyReport,
    StudySpace,
)

from . import measuring as M

#: Quantities a later study may not raise against the one before it.
MAY_NOT_RISE = (
    Quantity.GROSS_FLOOR_AREA_M2,
    Quantity.BUILT_AND_PAVED_M2,
    Quantity.ROOM_COUNT,
    Quantity.CUT_M3,
    Quantity.RETAINING_WALL_M,
)
#: Quantities a later study may not lower.
MAY_NOT_SHRINK = (Quantity.LAWN_M2,)

SCOPE = "Exploratory study: size, garden, rooms and growth only; no engineering check."

Item = StudySpace | StudyOutdoor


def judge(
    export: StudyExport,
    targets: DesignTargets,
    previous: StudyExport | None = None,
    statement_ids: frozenset[str] | None = None,
) -> StudyReport:
    """Judge ``export`` against ``targets``.

    ``previous`` turns on the no-growth rule. ``statement_ids`` are the owner statements
    on record; with them, a target that claims the owner's confirmation must cite one.
    """
    values = _values(export)
    checks = [
        *_export_checks(export, targets),
        _target_sources(targets, statement_ids),
        *(
            _site_limit(lim.quantity, values, lim.min, lim.max, lim.basis)
            for lim in targets.site_limits
        ),
        *_program(export, targets),
        *(_growth(export, previous, targets) if previous is not None else []),
    ]
    return StudyReport(
        study_id=export.study_id,
        project_id=targets.project_id,
        previous_study_id=previous.study_id if previous is not None else None,
        measurements=M.measurements(export),
        checks=checks,
        result_line=_result_line(export.study_id, checks, targets),
    )


def _values(export: StudyExport) -> dict[Quantity, float]:
    """Measured quantities and the author's reported ones, rounded as the report shows them."""
    values = {q: M.rounded(q, v) for q, v in M.measure(export).items()}
    values.update({r.quantity: M.rounded(r.quantity, r.value) for r in export.reported})
    return values


def _method(quantity: Quantity) -> ClaimStatus:
    return ClaimStatus.INFERRED if quantity in REPORTED_QUANTITIES else ClaimStatus.MEASURED


def _standing(basis: Basis) -> str:
    if basis.owner_confirmed:
        return f"owner's limit, {basis.confirmed_by}; source: {basis.source}"
    return f"agent {basis.status.value}, not confirmed by the owner; source: {basis.source}"


def _basis_fields(basis: Basis) -> dict:
    return {
        "limit_source": basis.source,
        "limit_status": basis.status,
        "confirmed_by": basis.confirmed_by,
    }


def _range_text(lo: float | None, hi: float | None, unit: str) -> str:
    if lo is not None and hi is not None:
        return f"{lo:g} to {hi:g} {unit}"
    return f"at least {lo:g} {unit}" if lo is not None else f"at most {hi:g} {unit}"


def _in_range(value: float, lo: float | None, hi: float | None) -> bool:
    return (lo is None or value >= lo) and (hi is None or value <= hi)


def _row(id_: str, code: CheckCode, ok: bool, message: str, **fields) -> StudyCheck:
    fields.setdefault("method", ClaimStatus.MEASURED)
    status = CheckStatus.PASS if ok else CheckStatus.FAIL
    return StudyCheck(id=id_, code=code, status=status, message=message, **fields)


def _skip(id_: str, code: CheckCode, reason: str, **fields) -> StudyCheck:
    return StudyCheck(
        id=id_,
        code=code,
        status=CheckStatus.NOT_CHECKED,
        method=ClaimStatus.NOT_CHECKED,
        message=f"not checked: {reason}",
        **fields,
    )


# ------------------------------------------------------------ the export itself
def _export_checks(export: StudyExport, targets: DesignTargets) -> list[StudyCheck]:
    rows = []
    for lv in export.levels:
        pairs = M.overlaps(lv)
        shared = round(sum(a for _, _, a in pairs), 2)
        listed = ", ".join(f"{a} and {b} ({area:.2f} m²)" for a, b, area in pairs)
        rows.append(
            _row(
                f"export.overlap.{lv.key}",
                CheckCode.SPACES_OVERLAP,
                not pairs,
                f"level {lv.key}: spaces share floor: {listed}"
                if pairs
                else f"level {lv.key}: no two spaces share floor",
                measured=shared,
                unit="m²",
            )
        )
    beyond = M.outside_parcel(export)
    rows.append(
        _row(
            "export.inside_parcel",
            CheckCode.OUTSIDE_PARCEL,
            not beyond,
            "reach past the parcel boundary: " + ", ".join(f"{i} ({a:.2f} m²)" for i, a in beyond)
            if beyond
            else "every space and outdoor surface lies inside the parcel",
            measured=round(sum(a for _, a in beyond), 2),
            unit="m²",
        )
    )
    rows.append(_clear_inside_grid(export))
    known = {t.id for t in targets.spaces}
    unknown = sorted({x.target for x in _items(export) if x.target and x.target not in known})
    rows.append(
        _row(
            "export.targets_known",
            CheckCode.UNKNOWN_TARGET,
            not unknown,
            "spaces answer to targets that are not in the targets file: " + ", ".join(unknown)
            if unknown
            else "every target a space answers to is in the targets file",
            measured=float(len(unknown)),
            unit="targets",
        )
    )
    return rows


def _clear_inside_grid(export: StudyExport) -> StudyCheck:
    id_, code = "export.clear_inside_grid", CheckCode.CLEAR_OUTSIDE_GRID
    if not any(s.clear_polygon is not None for lv in export.levels for s in lv.spaces):
        return _skip(id_, code, "no space in the export gives a clear polygon")
    beyond = M.clear_outside_grid(export)
    return _row(
        id_,
        code,
        not beyond,
        "clear floor drawn outside the room's own outline: "
        + ", ".join(f"{i} ({a:.2f} m²)" for i, a in beyond)
        if beyond
        else "every clear polygon lies inside its room's outline",
        measured=round(sum(a for _, a in beyond), 2),
        unit="m²",
    )


def _items(export: StudyExport) -> list[Item]:
    return [x for lv in export.levels for x in (*lv.spaces, *lv.outdoor)]


# ------------------------------------------------------------------ the targets
def _target_sources(targets: DesignTargets, statement_ids: frozenset[str] | None) -> StudyCheck:
    id_, code = "targets.sources", CheckCode.TARGET_SOURCE
    bases = [
        *(lim.basis for lim in targets.site_limits),
        *(t.basis for t in targets.spaces),
        *(g.basis for g in targets.growth_allowances),
    ]
    cited = sorted({b.confirmed_by for b in bases if b.confirmed_by is not None})
    if not cited:
        return _row(
            id_,
            code,
            True,
            "no target claims the owner's confirmation; all are agent inferences",
            measured=0.0,
            unit="statements",
        )
    if statement_ids is None:
        return _skip(
            id_,
            code,
            f"targets cite {', '.join(cited)} as the owner's confirmation, and no "
            "project was given to look the statements up in",
        )
    missing = [s for s in cited if s not in statement_ids]
    return _row(
        id_,
        code,
        not missing,
        "targets cite owner statements that are not on record: " + ", ".join(missing)
        if missing
        else f"every cited owner statement is on record: {', '.join(cited)}",
        measured=float(len(missing)),
        unit="statements",
    )


def _site_limit(
    quantity: Quantity,
    values: dict[Quantity, float],
    lo: float | None,
    hi: float | None,
    basis: Basis,
) -> StudyCheck:
    id_, unit = f"site.{quantity.value}", QUANTITY_UNITS[quantity]
    fields = {"unit": unit, "limit_min": lo, "limit_max": hi, **_basis_fields(basis)}
    if quantity not in values:
        return _skip(id_, CheckCode.SITE_LIMIT, f"the export reports no {quantity.value}", **fields)
    value = values[quantity]
    ok = _in_range(value, lo, hi)
    by = " (the author's number, not re-measured)" if quantity in REPORTED_QUANTITIES else ""
    verdict = "within" if ok else "outside"
    return _row(
        id_,
        CheckCode.SITE_LIMIT,
        ok,
        f"{quantity.value} is {value:g} {unit}{by}, {verdict} the limit of "
        f"{_range_text(lo, hi, unit)} ({_standing(basis)})",
        measured=value,
        method=_method(quantity),
        **fields,
    )


# ------------------------------------------------------------------ the rooms
def _program(export: StudyExport, targets: DesignTargets) -> list[StudyCheck]:
    mapped: dict[str, list[tuple[str, Item]]] = defaultdict(list)
    for lv in export.levels:
        for x in (*lv.spaces, *lv.outdoor):
            if x.target is not None:
                mapped[x.target].append((lv.key, x))
    if not mapped:
        return [
            _skip(
                "program.unlisted",
                CheckCode.SPACE_UNLISTED,
                "the export maps no space to a target, so no room was compared with the targets",
            )
        ]
    rows = []
    for t in targets.spaces:
        rows += _target_rows(t, mapped.get(t.id, []))
    unlisted = sorted(
        s.id
        for lv in export.levels
        for s in lv.spaces
        if s.kind is SpaceKind.ROOM and s.target is None
    )
    rows.append(
        _row(
            "program.unlisted",
            CheckCode.SPACE_UNLISTED,
            not unlisted,
            "rooms that answer to no target (a room nobody asked for needs the owner's word): "
            + ", ".join(unlisted)
            if unlisted
            else "every room answers to a target",
            measured=float(len(unlisted)),
            unit="rooms",
        )
    )
    return rows


def _target_rows(t: SpaceTarget, found: list[tuple[str, Item]]) -> list[StudyCheck]:
    fields = _basis_fields(t.basis)
    if not found:
        if not t.required:
            return []
        return [
            _row(
                f"space.{t.id}.present",
                CheckCode.SPACE_MISSING,
                False,
                f"{t.name}: required, and no space in the export answers to it",
                measured=0.0,
                unit="spaces",
                **fields,
            )
        ]
    ids = ", ".join(x.id for _, x in found)
    rows = [
        _row(
            f"space.{t.id}.present",
            CheckCode.SPACE_MISSING,
            True,
            f"{t.name}: answered by {ids}",
            measured=float(len(found)),
            unit="spaces",
            **fields,
        ),
        _row(
            f"space.{t.id}.count",
            CheckCode.SPACE_COUNT,
            len(found) == t.count,
            f"{t.name}: {len(found)} space(s) answer to it ({ids}); the target is {t.count}",
            measured=float(len(found)),
            unit="spaces",
            limit_min=float(t.count),
            limit_max=float(t.count),
            **fields,
        ),
    ]
    if t.level is not None:
        wrong = [x.id for key, x in found if key != t.level]
        rows.append(
            _row(
                f"space.{t.id}.level",
                CheckCode.SPACE_LEVEL,
                not wrong,
                f"{t.name}: must be on level {t.level}; "
                + (f"not there: {', '.join(wrong)}" if wrong else "it is"),
                measured=float(len(wrong)),
                unit="spaces",
                **fields,
            )
        )
    if t.min_area_m2 is not None or t.max_area_m2 is not None:
        rows.append(_area_row(t, found))
    if t.clear_rectangle_m is not None:
        rows.append(_rectangle_row(t, found))
    return rows


def _floor(t: SpaceTarget, x: Item):
    """The polygon a target's sizes are measured on, or None when the export lacks it."""
    if isinstance(x, StudyOutdoor) or t.area_basis is AreaBasis.GRID:
        return x.polygon
    return x.clear_polygon


def _area_row(t: SpaceTarget, found: list[tuple[str, Item]]) -> StudyCheck:
    id_, fields = f"space.{t.id}.area", _basis_fields(t.basis)
    fields.update(unit="m²", limit_min=t.min_area_m2, limit_max=t.max_area_m2)
    floors = [(x.id, _floor(t, x)) for _, x in found]
    lacking = [i for i, f in floors if f is None]
    if lacking:
        return _skip(
            id_,
            CheckCode.SPACE_AREA,
            f"{t.name} is sized on clear floor and {', '.join(lacking)} gives no clear polygon",
            **fields,
        )
    area = round(sum(f.area_m2 for _, f in floors), 2)
    ok = _in_range(area, t.min_area_m2, t.max_area_m2)
    basis = "" if isinstance(found[0][1], StudyOutdoor) else f" {t.area_basis.value}"
    return _row(
        id_,
        CheckCode.SPACE_AREA,
        ok,
        f"{t.name}: {area:g} m²{basis}, {'within' if ok else 'outside'} "
        f"{_range_text(t.min_area_m2, t.max_area_m2, 'm²')} ({_standing(t.basis)})",
        measured=area,
        **fields,
    )


def _rectangle_row(t: SpaceTarget, found: list[tuple[str, Item]]) -> StudyCheck:
    id_, fields = f"space.{t.id}.rectangle", _basis_fields(t.basis)
    a, b = t.clear_rectangle_m
    floors = [(x.id, _floor(t, x)) for _, x in found]
    lacking = [i for i, f in floors if f is None]
    if lacking:
        return _skip(
            id_,
            CheckCode.SPACE_CLEAR_RECTANGLE,
            f"{t.name} needs a clear polygon and {', '.join(lacking)} gives none",
            **fields,
        )
    fitting = [i for i, f in floors if M.fits_rectangle(f.to_shapely(), a, b)]
    return _row(
        id_,
        CheckCode.SPACE_CLEAR_RECTANGLE,
        bool(fitting),
        f"{t.name}: a {a:g} x {b:g} m rectangle "
        + (
            f"fits in {', '.join(fitting)}"
            if fitting
            else f"fits in none of {', '.join(i for i, _ in floors)}"
        )
        + f" ({_standing(t.basis)})",
        measured=float(len(fitting)),
        unit="spaces",
        **fields,
    )


# ------------------------------------------------------------------ no growth
def _growth(export: StudyExport, previous: StudyExport, targets: DesignTargets) -> list[StudyCheck]:
    now, before = _values(export), _values(previous)
    allowed = {g.quantity: g for g in targets.growth_allowances}
    rows = []
    for quantity, rising in [
        *((q, True) for q in MAY_NOT_RISE),
        *((q, False) for q in MAY_NOT_SHRINK),
    ]:
        id_, unit = f"growth.{quantity.value}", QUANTITY_UNITS[quantity]
        if quantity not in now or quantity not in before:
            lacking = export.study_id if quantity not in now else previous.study_id
            rows.append(
                _skip(id_, CheckCode.GROWTH, f"{lacking} reports no {quantity.value}", unit=unit)
            )
            continue
        bound, fields = before[quantity], {"limit_source": f"previous study {previous.study_id}"}
        allowance = allowed.get(quantity)
        if allowance is not None:
            bound, fields = allowance.limit, _basis_fields(allowance.basis)
        value = now[quantity]
        ok = value <= bound if rising else value >= bound
        fields["limit_max" if rising else "limit_min"] = bound
        rule = "may not rise" if rising else "may not shrink"
        extra = (
            f"; the owner allows {bound:g} ({allowance.basis.confirmed_by})" if allowance else ""
        )
        rows.append(
            _row(
                id_,
                CheckCode.GROWTH,
                ok,
                f"{quantity.value} was {before[quantity]:g} {unit} in {previous.study_id} and is "
                f"{value:g} {unit} now; it {rule} without the owner's word{extra}",
                measured=value,
                unit=unit,
                method=_method(quantity),
                **fields,
            )
        )
    return rows


# ------------------------------------------------------------------ result line
def _result_line(study_id: str, checks: list[StudyCheck], targets: DesignTargets) -> str:
    n = {s: sum(1 for c in checks if c.status is s) for s in CheckStatus}
    bases = [*(lim.basis for lim in targets.site_limits), *(t.basis for t in targets.spaces)]
    owner = sum(1 for b in bases if b.owner_confirmed)
    return (
        f"{study_id}: {n[CheckStatus.FAIL]} FAIL, {n[CheckStatus.PASS]} pass, "
        f"{n[CheckStatus.NOT_CHECKED]} not checked. Limits: {owner} confirmed by the owner, "
        f"{len(bases) - owner} agent inferences. {SCOPE}"
    )
