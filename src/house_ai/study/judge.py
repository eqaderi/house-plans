"""The judge: compare one study export with the owner's targets.

Every row is computed here from the export, the targets and, when given, the previous
export and the owner statements on record. The author still writes the export; what the
judge does about that (ADR 0036):

- land is measured on the targets' parcel, and an export that draws another one FAILs;
- a label does not take a space out of the room checks: shafts that touch and exceed
  1 m² are judged as a room, floor that is no room is held to a limit or shown as not
  checked, and a space answers a target only when it is the kind of place the target
  asks for;
- an outdoor surface cannot lie over or under the indoor floor of a level less than 2 m
  from its own height, nor on or under another surface less than 2 m from it (hard on
  soft ground excepted), nor a green roof off the building; two spaces may not share
  floor on one level or on levels less than 2 m apart (a stair, lift or shaft between
  split levels excepted), heights compared to 0.01 m; an outdoor target's size is the
  ground its surfaces give, not their outlines;
- a clear polygon counts only where it cannot help the study: against a maximum the
  clear floor is at least the grid polygon shrunk by the deepest wall face, against a
  minimum at most the clear floor beyond the nearest one;
- a target counts as the owner's only when the statement it cites is on record, in the
  message, the fields and the result line;
- an export judged against itself has not been compared, and what the previous export
  had and this one lacks is named.

ADR 0036 decision 3 also lists what the judge cannot find from polygons.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from house_ai.domain.epistemics import ClaimStatus, Epistemic
from house_ai.domain.geometry import Polygon2D
from house_ai.domain.study import (
    MAY_NOT_RISE,
    MAY_NOT_SHRINK,
    PARCEL_AREA_TOLERANCE,
    QUANTITY_UNITS,
    REPORTED_QUANTITIES,
    SHAFT_MAX_M2,
    AreaBasis,
    Basis,
    CheckCode,
    CheckStatus,
    DesignTargets,
    Quantity,
    SpaceTarget,
    StudyCheck,
    StudyExport,
    StudyOutdoor,
    StudyReport,
    StudySpace,
    TargetPlace,
)

from . import measuring as M

SCOPE = "Exploratory study: size, garden, rooms and growth only; no engineering check."

Item = StudySpace | StudyOutdoor
Statements = frozenset[str] | None

#: What a row's floor is called in its message.
FLOOR_WORDS = {AreaBasis.CLEAR: "clear floor", AreaBasis.GRID: "to the grid lines"}


@dataclass(frozen=True)
class _Ctx:
    """What the room rows are judged on."""

    export: StudyExport
    targets: DesignTargets
    #: The land measured on (``measuring.site_parcel``).
    parcel: Polygon2D
    statements: Statements


def judge(
    export: StudyExport,
    targets: DesignTargets,
    previous: StudyExport | None = None,
    statement_ids: Statements = None,
) -> StudyReport:
    """Judge ``export`` against ``targets``.

    ``previous`` turns on the no-growth rule. ``statement_ids`` are the owner statements
    on record: a target or an allowance is the owner's only when it cites one of them.
    """
    parcel = M.site_parcel(export, targets)
    values = M.quantities(export, parcel)
    rooms = M.room_ids(export)
    wrong = _wrong_kind(export, targets, rooms)
    ctx = _Ctx(export, targets, parcel, statement_ids)
    checks = [
        *_parcel(export, targets, previous, statement_ids),
        *_export_checks(export, targets, parcel, wrong, statement_ids),
        _target_sources(targets, statement_ids),
        *(
            _site_limit(lim.quantity, values, lim.min, lim.max, lim.basis, statement_ids)
            for lim in targets.site_limits
        ),
        *_unlimited_labels(targets, values),
        *_program(ctx, rooms, set(wrong)),
        *_previous_study(export, previous),
        *(_growth(export, previous, targets, statement_ids) if previous is not None else []),
        *([_removed(export, previous)] if previous is not None else []),
    ]
    return StudyReport(
        study_id=export.study_id,
        project_id=targets.project_id,
        previous_study_id=previous.study_id if previous is not None else None,
        export_sha256=export.digest(),
        previous_sha256=previous.digest() if previous is not None else None,
        measurements=M.measurements(export, parcel),
        floor_area_by_level_m2=M.floor_area_by_level(export),
        checks=checks,
        result_line=_result_line(export, checks, targets, previous, statement_ids),
    )


# ------------------------------------------------------------ the owner's word
def _verified(basis: Basis, statements: Statements) -> bool:
    """The entry is the owner's: it cites a statement, and the statement is on record."""
    return basis.owner_confirmed and statements is not None and basis.confirmed_by in statements


def _unverified(basis: Basis, statements: Statements) -> str | None:
    """Why a cited owner statement does not count, or None when nothing is wrong."""
    if not basis.owner_confirmed or _verified(basis, statements):
        return None
    if statements is None:
        return f"{basis.confirmed_by} not looked up: no project was given"
    return f"{basis.confirmed_by} is not an owner statement on record"


def _standing(basis: Basis, statements: Statements) -> str:
    if _verified(basis, statements):
        return f"owner's limit, {basis.confirmed_by}; source: {basis.source}"
    doubt = _unverified(basis, statements)
    if doubt is not None:
        return f"cited as the owner's, {doubt}; source: {basis.source}"
    return f"agent {basis.status.value}, not confirmed by the owner; source: {basis.source}"


def _method(quantity: Quantity) -> ClaimStatus:
    return ClaimStatus.INFERRED if quantity in REPORTED_QUANTITIES else ClaimStatus.MEASURED


def _basis_fields(basis: Basis, statements: Statements) -> dict:
    """A row's limit fields. A cited statement that is not verified makes the limit an
    agent's inference here too, and the source says what was cited."""
    doubt = _unverified(basis, statements)
    if doubt is not None:
        return {
            "limit_source": f"{basis.source} (cited as the owner's: {doubt})",
            "limit_status": Epistemic.INFERENCE,
            "confirmed_by": None,
        }
    return {
        "limit_source": basis.source,
        "limit_status": basis.status,
        "confirmed_by": basis.confirmed_by,
    }


def _range_text(lo: float | None, hi: float | None, unit: str) -> str:
    if lo is not None and hi is not None:
        return f"{lo:g} to {hi:g} {unit}"
    return f"at least {lo:g} {unit}" if lo is not None else f"at most {hi:g} {unit}"


def _row(id_: str, code: CheckCode, ok: bool, message: str, **fields) -> StudyCheck:
    fields.setdefault("method", ClaimStatus.MEASURED)
    status = CheckStatus.PASS if ok else CheckStatus.FAIL
    return StudyCheck(id=id_, code=code, status=status, message=message, **fields)


def _declared(id_: str, code: CheckCode, ok: bool, message: str, **fields) -> StudyCheck:
    """A row that rests on the room mapping the author declared, not on a measurement."""
    return _row(id_, code, ok, message, method=ClaimStatus.INFERRED, **fields)


def _skip(id_: str, code: CheckCode, reason: str, **fields) -> StudyCheck:
    return StudyCheck(
        id=id_,
        code=code,
        status=CheckStatus.NOT_CHECKED,
        method=ClaimStatus.NOT_CHECKED,
        message=f"not checked: {reason}",
        **fields,
    )


def _items(export: StudyExport) -> list[Item]:
    return [x for lv in export.levels for x in (*lv.spaces, *lv.outdoor)]


# ------------------------------------------------------------------ the parcel
def _parcel(
    export: StudyExport,
    targets: DesignTargets,
    previous: StudyExport | None,
    statements: Statements,
) -> list[StudyCheck]:
    id_, code, drawn = "export.parcel", CheckCode.PARCEL, export.parcel.area_m2
    if targets.parcel is not None:
        site = targets.parcel
        off = round(M.parcel_difference(export.parcel, site.polygon), 2)
        ok = M.parcel_matches(export, targets)
        return [
            _row(
                id_,
                code,
                ok,
                f"the parcel drawn is the targets' parcel ({site.polygon.area_m2:.2f} m²)"
                if ok
                else f"the parcel drawn ({drawn:.2f} m²) is not the targets' parcel "
                f"({site.polygon.area_m2:.2f} m²): {off:.2f} m² lies in one and not in the "
                "other. Land is measured on the targets' parcel",
                measured=off,
                unit="m²",
                limit_max=M.AREA_NOISE_M2,
                **_basis_fields(site.basis, statements),
            )
        ]
    rows = []
    if targets.parcel_area_m2 is not None:
        area = targets.parcel_area_m2.value
        ok = M.parcel_matches(export, targets)
        rows.append(
            _row(
                id_,
                code,
                ok,
                f"the parcel drawn is {drawn:.2f} m²; the targets say {area:g} m² "
                f"({'within' if ok else 'more than'} {PARCEL_AREA_TOLERANCE:.1%} of it). "
                "Only the area is compared: the targets hold no parcel polygon",
                measured=round(drawn, 2),
                unit="m²",
                limit_min=round(area * (1 - PARCEL_AREA_TOLERANCE), 2),
                limit_max=round(area * (1 + PARCEL_AREA_TOLERANCE), 2),
                **_basis_fields(targets.parcel_area_m2.basis, statements),
            )
        )
    else:
        rows.append(
            _skip(id_, code, "the targets hold no parcel, so the land is as the author drew it")
        )
    if previous is not None:
        off = round(M.parcel_difference(export.parcel, previous.parcel), 2)
        rows.append(
            _row(
                "export.parcel_previous",
                code,
                off <= M.AREA_NOISE_M2,
                f"the parcel drawn differs from the one in {previous.study_id} by {off:.2f} m²"
                if off > M.AREA_NOISE_M2
                else f"the parcel drawn is the one in {previous.study_id}",
                measured=off,
                unit="m²",
                limit_max=M.AREA_NOISE_M2,
                limit_source=f"previous study {previous.study_id}",
            )
        )
    return rows


# ------------------------------------------------------------ the export itself
def _apart(gap: float) -> str:
    """How far apart in height two places drawn on one another are, when not at one."""
    return "" if gap < M.SAME_FLOOR_M else f", one {gap:.2f} m over the other"


def _export_checks(
    export: StudyExport,
    targets: DesignTargets,
    parcel: Polygon2D,
    wrong: dict[str, str],
    statements: Statements,
) -> list[StudyCheck]:
    rows = []
    outdoor_pairs = M.outdoor_overlaps(export)
    for lv in export.levels:
        pairs = M.overlaps(lv, export)
        pairs += [(a, b, area, gap) for key, a, b, area, gap in outdoor_pairs if key == lv.key]
        shared = round(sum(area for _, _, area, _ in pairs), 2)
        listed = ", ".join(f"{a} and {b} ({area:.2f} m²{_apart(gap)})" for a, b, area, gap in pairs)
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
    beyond = M.outside_parcel(export, parcel)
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
    misplaced = M.misplaced_outdoor(export)
    rows.append(
        _row(
            "export.outdoor",
            CheckCode.OUTDOOR_MISPLACED,
            not misplaced,
            "outdoor surfaces drawn where they cannot be: "
            + ", ".join(f"{i} ({why}, {a:.2f} m²)" for i, why, a in misplaced)
            if misplaced
            else f"no outdoor surface lies over or under the indoor floor of a level less than "
            f"{M.HEADROOM_M:g} m from its height, and every green roof lies on the building",
            measured=round(sum(a for _, _, a in misplaced), 2),
            unit="m²",
        )
    )
    rows.append(_clear_inside_grid(export))
    rows.append(_clear_floor(export, targets, statements))
    known = {t.id for t in targets.spaces}
    unknown = sorted({x.target for x in _items(export) if x.target and x.target not in known})
    rows.append(
        _declared(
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
    rows.append(
        _declared(
            "export.answers",
            CheckCode.WRONG_KIND,
            not wrong,
            "spaces answer to a target they cannot be: " + "; ".join(wrong.values())
            if wrong
            else "every space that answers to a target is the kind of place the target asks for",
            measured=float(len(wrong)),
            unit="spaces",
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


def _clear_floor(export: StudyExport, targets: DesignTargets, statements: Statements) -> StudyCheck:
    id_, code = "export.clear_floor", CheckCode.WALL_TAKE
    if not any(s.clear_polygon is not None for lv in export.levels for s in lv.spaces):
        return _skip(id_, code, "no space in the export gives a clear polygon")
    take = targets.wall_take
    if take is None:
        return _skip(
            id_,
            code,
            "the targets do not say where wall faces lie, so every clear polygon is as the "
            "author drew it",
        )
    fields = {
        "unit": "spaces",
        "limit_min": take.min_m,
        "limit_max": take.max_m,
        **_basis_fields(take.basis, statements),
    }
    bounds = f"{take.min_m:g} to {take.max_m:g} m inside the grid outline"
    off = M.clear_off_bounds(export, take.min_m, take.max_m)
    if not off:
        return _row(
            id_,
            code,
            True,
            f"in every room the clear polygon lies {bounds}",
            measured=0.0,
            **fields,
        )
    listed = "; ".join(
        _off_bounds_words(i, out, near, take.max_m, take.min_m) for i, out, near in off
    )
    return _skip(
        id_,
        code,
        f"these rooms' clear polygons are not taken as drawn, because wall faces lie {bounds}: "
        f"{listed}. Their sizes are judged on the bounds instead (space rows)",
        measured=float(len(off)),
        **fields,
    )


def _off_bounds_words(id_: str, left_out: float, too_near: float, hi: float, lo: float) -> str:
    parts = []
    if left_out:
        parts.append(
            f"leaves out {left_out:.2f} m² of the floor at least {hi:g} m inside its outline, "
            f"notches and slits under {2 * M.OUTLINE_DETAIL_M:g} m filled"
        )
    if too_near:
        parts.append(f"claims {too_near:.2f} m² nearer than {lo:g} m to the outline")
    return f"{id_} ({' and '.join(parts)})"


def _wrong_kind(
    export: StudyExport, targets: DesignTargets, rooms: frozenset[str]
) -> dict[str, str]:
    """Spaces mapped to a target of another kind of place, with the reason in words."""
    by_id = {t.id: t for t in targets.spaces}
    out = {}
    for x in _items(export):
        t = by_id.get(x.target) if x.target else None
        if t is None:
            continue
        outdoor = isinstance(x, StudyOutdoor)
        if t.place is TargetPlace.INDOOR:
            if outdoor:
                out[x.id] = f"{x.id} is an outdoor surface ({x.kind.value}); {t.id} is a room"
            elif x.id not in rooms:
                out[x.id] = f"{x.id} is labelled {x.kind.value}; {t.id} is a room"
        elif not outdoor:
            out[x.id] = f"{x.id} is indoor floor; {t.id} is an outdoor place"
        elif t.surface is not None and x.kind is not t.surface:
            out[x.id] = f"{x.id} is {x.kind.value}; {t.id} asks for {t.surface.value}"
    return out


# ------------------------------------------------------------------ the targets
def _target_sources(targets: DesignTargets, statements: Statements) -> StudyCheck:
    id_, code = "targets.sources", CheckCode.TARGET_SOURCE
    cited = sorted({b.confirmed_by for _, b in targets.bases() if b.confirmed_by is not None})
    if not cited:
        return _row(
            id_,
            code,
            True,
            "no target claims the owner's confirmation; all are agent inferences",
            measured=0.0,
            unit="statements",
        )
    if statements is None:
        return _skip(
            id_,
            code,
            f"targets cite {', '.join(cited)} as the owner's confirmation, and no "
            "project was given to look the statements up in; none counts as the owner's",
        )
    missing = [s for s in cited if s not in statements]
    return _row(
        id_,
        code,
        not missing,
        "targets cite statements that are not owner statements on record: " + ", ".join(missing)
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
    statements: Statements,
) -> StudyCheck:
    id_, unit = f"site.{quantity.value}", QUANTITY_UNITS[quantity]
    fields = {"unit": unit, "limit_min": lo, "limit_max": hi, **_basis_fields(basis, statements)}
    if quantity not in values:
        return _skip(id_, CheckCode.SITE_LIMIT, f"the export reports no {quantity.value}", **fields)
    value = values[quantity]
    ok = M.in_range(value, lo, hi)
    by = " (the author's number, not re-measured)" if quantity in REPORTED_QUANTITIES else ""
    verdict = "within" if ok else "outside"
    return _row(
        id_,
        CheckCode.SITE_LIMIT,
        ok,
        f"{quantity.value} is {value:g} {unit}{by}, {verdict} the limit of "
        f"{_range_text(lo, hi, unit)} ({_standing(basis, statements)})",
        measured=value,
        method=_method(quantity),
        **fields,
    )


def _unlimited_labels(targets: DesignTargets, values: dict[Quantity, float]) -> list[StudyCheck]:
    """Floor the author labelled as no room, when no target limits it: in view."""
    limited = {lim.quantity for lim in targets.site_limits}
    area = values[Quantity.CIRCULATION_M2]
    if area == 0 or limited & {Quantity.CIRCULATION_SHARE, Quantity.CIRCULATION_M2}:
        return []
    share = values[Quantity.CIRCULATION_SHARE]
    return [
        _skip(
            "site.circulation_share",
            CheckCode.SITE_LIMIT,
            f"{area:g} m² of the floor ({share:.1%}) is labelled hall, stair, lift or shaft, "
            "and the targets set no limit on it; the label is the author's",
            measured=share,
            unit="share",
        )
    ]


# ------------------------------------------------------------------ the rooms
def _program(ctx: _Ctx, rooms: frozenset[str], wrong: set[str]) -> list[StudyCheck]:
    export, targets, statements = ctx.export, ctx.targets, ctx.statements
    mapped: dict[str, list[tuple[str, Item]]] = defaultdict(list)
    for lv in export.levels:
        for x in (*lv.spaces, *lv.outdoor):
            if x.target is not None and x.id not in wrong:
                mapped[x.target].append((lv.key, x))
    if not any(x.target is not None for x in _items(export)):
        reason = "the export maps no space to a target"
        return [
            *(
                _skip(
                    f"space.{t.id}.present",
                    CheckCode.SPACE_MISSING,
                    f"{t.name}: {reason}",
                    **_basis_fields(t.basis, statements),
                )
                for t in targets.spaces
                if t.required
            ),
            _skip(
                "program.unlisted",
                CheckCode.SPACE_UNLISTED,
                f"{reason}, so no room was compared with the targets",
            ),
        ]
    rows = []
    for t in targets.spaces:
        rows += _target_rows(t, mapped.get(t.id, []), ctx)
    unlisted = sorted(
        (s.id, s) for lv in export.levels for s in lv.spaces if s.id in rooms and s.target is None
    )
    rows.append(
        _declared(
            "program.unlisted",
            CheckCode.SPACE_UNLISTED,
            not unlisted,
            "rooms that answer to no target (a room nobody asked for needs the owner's word): "
            + ", ".join(_unlisted_name(s) for _, s in unlisted)
            if unlisted
            else "every room answers to a target",
            measured=float(len(unlisted)),
            unit="rooms",
        )
    )
    return rows


def _unlisted_name(s: StudySpace) -> str:
    if s.kind.value == "room":
        return s.id
    return (
        f"{s.id} (labelled {s.kind.value}, {s.polygon.area_m2:.2f} m²: a shaft or shafts that "
        f"touch, above {SHAFT_MAX_M2:g} m², are judged as a room)"
    )


def _target_rows(t: SpaceTarget, found: list[tuple[str, Item]], ctx: _Ctx) -> list[StudyCheck]:
    fields = _basis_fields(t.basis, ctx.statements)
    if not found:
        if not t.required:
            return []
        return [
            _declared(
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
        _declared(
            f"space.{t.id}.present",
            CheckCode.SPACE_MISSING,
            True,
            f"{t.name}: answered by {ids}",
            measured=float(len(found)),
            unit="spaces",
            **fields,
        ),
        _declared(
            f"space.{t.id}.count",
            CheckCode.SPACE_COUNT,
            len(found) <= t.max_count,
            f"{t.name}: {len(found)} space(s) answer to it ({ids}); at most {t.max_count} may",
            measured=float(len(found)),
            unit="spaces",
            limit_max=float(t.max_count),
            **fields,
        ),
    ]
    if t.level is not None:
        off = [x.id for key, x in found if key != t.level]
        rows.append(
            _declared(
                f"space.{t.id}.level",
                CheckCode.SPACE_LEVEL,
                not off,
                f"{t.name}: must be on level {t.level}; "
                + (f"not there: {', '.join(off)}" if off else "it is"),
                measured=float(len(off)),
                unit="spaces",
                **fields,
            )
        )
    if t.min_area_m2 is not None or t.max_area_m2 is not None:
        area = _outdoor_area_row if t.place is TargetPlace.OUTDOOR else _area_row
        rows.append(area(t, found, ctx))
    if t.min_rectangle_m is not None:
        rows.append(_rectangle_row(t, found, ctx))
    return rows


def _on_clear(t: SpaceTarget, x: Item) -> bool:
    return isinstance(x, StudySpace) and t.area_basis is AreaBasis.CLEAR


def _floors(t: SpaceTarget, x: Item, ctx: _Ctx):
    """The floor a target's sizes are measured on, as (at most, at least): the most floor
    the judge allows the space against a minimum or a rectangle, and the least it counts
    against a maximum. Equal unless the floor is clear and the targets bound the walls;
    with the bounds, a room that gives no clear polygon is measured on the bounds alone.
    An outdoor surface gives the ground ``measuring.outdoor_floor`` counts."""
    if isinstance(x, StudyOutdoor):
        shape = M.outdoor_floor([x], ctx.export, ctx.parcel)
        return shape, shape
    if not _on_clear(t, x):
        shape = x.polygon.to_shapely()
        return shape, shape
    take = ctx.targets.wall_take
    if take is None:
        shape = x.clear_polygon.to_shapely()
        return shape, shape
    return M.floor_at_most(x, take.min_m), M.floor_at_least(x, take.max_m)


def _floor_words(t: SpaceTarget, found: list[tuple[str, Item]]) -> str:
    """The floor measured, in words; an outdoor surface has only its outline."""
    return "outline" if isinstance(found[0][1], StudyOutdoor) else FLOOR_WORDS[t.area_basis]


def _lacks_clear(t: SpaceTarget, x: Item) -> bool:
    return _on_clear(t, x) and x.clear_polygon is None


def _unmeasurable(t: SpaceTarget, found: list[tuple[str, Item]]) -> str | None:
    """Why a target's sizes cannot be measured as drawn on the spaces found, or None."""
    lacking = [x.id for _, x in found if _lacks_clear(t, x)]
    if lacking:
        return f"{t.name} is sized on clear floor and {', '.join(lacking)} gives no clear polygon"
    return None


def _area_row(t: SpaceTarget, found: list[tuple[str, Item]], ctx: _Ctx) -> StudyCheck:
    id_, fields = f"space.{t.id}.area", _basis_fields(t.basis, ctx.statements)
    fields.update(unit="m²", limit_min=t.min_area_m2, limit_max=t.max_area_m2)
    limits = (
        f"{_range_text(t.min_area_m2, t.max_area_m2, 'm²')} ({_standing(t.basis, ctx.statements)})"
    )
    why_not = _unmeasurable(t, found)
    if why_not is not None and ctx.targets.wall_take is None:
        return _skip(id_, CheckCode.SPACE_AREA, why_not, **fields)
    floors = [_floors(t, x, ctx) for _, x in found]
    most = round(sum(f.area for f, _ in floors), 2)
    least = round(sum(f.area for _, f in floors), 2)
    low_ok = t.min_area_m2 is None or most >= t.min_area_m2
    high_ok = t.max_area_m2 is None or least <= t.max_area_m2
    ok = low_ok and high_ok
    if why_not is not None:  # no clear polygon: only the bounds can show a miss
        if ok:
            return _skip(
                id_,
                CheckCode.SPACE_AREA,
                f"{why_not}; within the wall faces' bounds its clear floor is {least:g} to "
                f"{most:g} m², which may meet {limits}",
                **fields,
            )
        side = (
            f"at least {least:g} m² against the maximum"
            if not high_ok
            else f"at most {most:g} m² against the minimum"
        )
        return _row(
            id_,
            CheckCode.SPACE_AREA,
            False,
            f"{why_not}; within the wall faces' bounds it counts as {side}, outside {limits}",
            measured=least if not high_ok else most,
            **fields,
        )
    drawn = round(sum(_drawn(t, x).area for _, x in found), 2)
    shown = drawn if ok else (least if not high_ok else most)
    counted = []
    if t.min_area_m2 is not None and most != drawn:
        counted.append(f"at most {most:g} m² against the minimum")
    if t.max_area_m2 is not None and least != drawn:
        counted.append(f"at least {least:g} m² against the maximum")
    bounded = (
        f"; within the wall faces' bounds it counts as {' and '.join(counted)}" if counted else ""
    )
    return _row(
        id_,
        CheckCode.SPACE_AREA,
        ok,
        f"{t.name}: {drawn:g} m² ({_floor_words(t, found)}{' as drawn' if counted else ''})"
        f"{bounded}, {'within' if ok else 'outside'} {limits}",
        measured=shown,
        **fields,
    )


def _outdoor_area_row(t: SpaceTarget, found: list[tuple[str, Item]], ctx: _Ctx) -> StudyCheck:
    """An outdoor target's size: the ground its surfaces give together, not the sum of
    their outlines (``measuring.outdoor_floor``)."""
    id_, fields = f"space.{t.id}.area", _basis_fields(t.basis, ctx.statements)
    fields.update(unit="m²", limit_min=t.min_area_m2, limit_max=t.max_area_m2)
    items = [x for _, x in found]
    drawn = round(sum(x.polygon.area_m2 for x in items), 2)
    counted = round(M.outdoor_floor(items, ctx.export, ctx.parcel).area, 2)
    ok = M.in_range(counted, t.min_area_m2, t.max_area_m2)
    how = (
        "outline"
        if counted == drawn
        else f"outlines as drawn; {counted:g} m² of ground counts: inside the parcel, a place "
        "drawn twice once, lawn and planting only where nothing hard lies on or over them"
    )
    return _row(
        id_,
        CheckCode.SPACE_AREA,
        ok,
        f"{t.name}: {drawn:g} m² ({how}), {'within' if ok else 'outside'} "
        f"{_range_text(t.min_area_m2, t.max_area_m2, 'm²')} ({_standing(t.basis, ctx.statements)})",
        measured=counted,
        **fields,
    )


def _drawn(t: SpaceTarget, x: Item):
    return x.clear_polygon.to_shapely() if _on_clear(t, x) else x.polygon.to_shapely()


def _rectangle_row(t: SpaceTarget, found: list[tuple[str, Item]], ctx: _Ctx) -> StudyCheck:
    id_, code = f"space.{t.id}.rectangle", CheckCode.SPACE_CLEAR_RECTANGLE
    fields = _basis_fields(t.basis, ctx.statements)
    a, b = t.min_rectangle_m
    why_not = _unmeasurable(t, found)
    if why_not is not None and ctx.targets.wall_take is None:
        return _skip(id_, code, why_not, **fields)
    floors = [(x.id, x, _floors(t, x, ctx)[0]) for _, x in found]
    fitting = [i for i, _, f in floors if _fits(f, a, b)]
    unproven = [i for i, x, _ in floors if i in fitting and _lacks_clear(t, x)]
    if fitting and len(unproven) == len(fitting):  # it fits only where no clear polygon says so
        return _skip(
            id_,
            code,
            f"{why_not}; within the wall faces' bounds a {a:g} x {b:g} m rectangle may fit in "
            f"{', '.join(unproven)}",
            **fields,
        )
    slanted = [i for i, _, f in floors if not all(M.along_the_axes(p) for p in _parts(f))]
    if not fitting and slanted:
        return _skip(
            id_,
            code,
            f"{t.name}: {', '.join(slanted)} has sides off the frame's axes, and the rectangle "
            "test is exact only along them",
            **fields,
        )
    return _row(
        id_,
        code,
        bool(fitting),
        f"{t.name}: a {a:g} x {b:g} m rectangle ({_floor_words(t, found)}, sides along the "
        "frame's axes) "
        + (
            f"fits in {', '.join(fitting)}"
            if fitting
            else f"fits in none of {', '.join(i for i, _, _ in floors)}"
        )
        + (f"; {why_not}, so it is fitted on the wall faces' bounds" if why_not else "")
        + f" ({_standing(t.basis, ctx.statements)})",
        measured=float(len(fitting)),
        unit="spaces",
        **fields,
    )


def _parts(shape) -> list:
    """The polygons of a shape, so a floor cut in two by the bounds is tested piece by piece."""
    return [g for g in getattr(shape, "geoms", [shape]) if g.geom_type == "Polygon" and g.area > 0]


def _fits(shape, a: float, b: float) -> bool:
    return any(M.fits_rectangle(p, a, b) for p in _parts(shape))


# ------------------------------------------------------------------ no growth
def _previous_study(export: StudyExport, previous: StudyExport | None) -> list[StudyCheck]:
    """Whether the previous export given is the study this one says it revises, or an
    earlier export of this study itself (a fix round)."""
    id_, code = "growth.previous", CheckCode.PREVIOUS_STUDY
    if previous is not None and previous.digest() == export.digest():
        message = "the previous export is this export itself: nothing was compared"
        return [_row(id_, code, False, message)]
    if export.revises is None:
        return []
    given = previous.study_id if previous is not None else None
    if previous is None:
        message = (
            f"the study says it revises {export.revises} and no previous export was given: "
            "growth was not checked"
        )
    elif given == export.revises:
        message = f"the previous export is {given}, the study this one revises"
    elif given == export.study_id:
        message = f"the previous export is an earlier export of {given} itself"
    else:
        message = f"the study says it revises {export.revises}; the previous export is {given}"
    return [_declared(id_, code, given in (export.revises, export.study_id), message)]


def _growth(
    export: StudyExport,
    previous: StudyExport,
    targets: DesignTargets,
    statements: Statements,
) -> list[StudyCheck]:
    parcel = M.site_parcel(export, targets)
    now, before = M.quantities(export, parcel), M.quantities(previous, parcel)
    allowed = {g.quantity: g for g in targets.growth_allowances if g.study_id == export.study_id}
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
        allowance, extra = allowed.get(quantity), ""
        if allowance is not None:
            doubt = _unverified(allowance.basis, statements)
            if doubt is None:
                bound, fields = allowance.limit, _basis_fields(allowance.basis, statements)
                extra = f"; the owner allows {bound:g} ({allowance.basis.confirmed_by})"
            else:
                extra = f"; an allowance of {allowance.limit:g} was not applied: {doubt}"
        value = now[quantity]
        ok = value <= bound if rising else value >= bound
        fields["limit_max" if rising else "limit_min"] = bound
        rule = "may not rise" if rising else "may not shrink"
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


def _removed(export: StudyExport, previous: StudyExport) -> StudyCheck:
    """Spaces and outdoor surfaces of the previous export that this one leaves out. Taking
    one out of the drawings is allowed; taking it out of the export alone hides growth, and
    only the drawings can tell the two apart."""
    id_, code = "growth.removed", CheckCode.GROWTH
    now = {x.id for x in _items(export)}
    gone = sorted(x.id for x in _items(previous) if x.id not in now)
    if not gone:
        return _row(
            id_,
            code,
            True,
            f"every space and outdoor surface of {previous.study_id} is in this export",
            measured=0.0,
            unit="items",
        )
    return _skip(
        id_,
        code,
        f"{len(gone)} of the spaces and outdoor surfaces of {previous.study_id} "
        f"{'is' if len(gone) == 1 else 'are'} not in this export: {', '.join(gone)}. Whether "
        "each is gone from the drawings too is for the export auditor of this round",
        measured=float(len(gone)),
        unit="items",
    )


# ------------------------------------------------------------------ result line
def _result_line(
    export: StudyExport,
    checks: list[StudyCheck],
    targets: DesignTargets,
    previous: StudyExport | None,
    statements: Statements,
) -> str:
    n = {s: sum(1 for c in checks if c.status is s) for s in CheckStatus}
    bases = _judged_bases(targets, export.study_id)
    owner = sum(1 for b in bases if _verified(b, statements))
    doubted = sum(1 for b in bases if _unverified(b, statements) is not None)
    assumed = sum(1 for b in bases if b.status is Epistemic.ASSUMPTION)
    limits = f"{owner} confirmed by the owner, "
    if doubted:
        limits += f"{doubted} citing an owner statement that is not verified, "
    limits += _count(len(bases) - owner - doubted - assumed, "agent inference")
    if assumed:
        limits += ", " + _count(assumed, "agent assumption")
    growth = (
        f"checked against {previous.study_id}"
        if previous is not None
        else "not checked (no previous study given)"
    )
    rooms = (
        ""
        if any(x.target is not None for x in _items(export))
        else " Rooms: not compared with the targets (the export maps none)."
    )
    return (
        f"{export.study_id}: {n[CheckStatus.FAIL]} FAIL, {n[CheckStatus.PASS]} pass, "
        f"{n[CheckStatus.NOT_CHECKED]} not checked. Limits: {limits}. Growth: {growth}."
        f"{rooms} {SCOPE}"
    )


def _count(n: int, noun: str) -> str:
    return f"{n} {noun}{'' if n == 1 else 's'}"


def _judged_bases(targets: DesignTargets, study_id: str) -> list[Basis]:
    """The basis of every entry the judge compares this study with: the parcel, the wall
    faces, the site limits, the space targets and the study's growth allowances. Planning
    figures are the feasibility sheet's and are left out."""
    out = [targets.parcel.basis] if targets.parcel is not None else []
    if targets.parcel is None and targets.parcel_area_m2 is not None:
        out.append(targets.parcel_area_m2.basis)
    if targets.wall_take is not None:
        out.append(targets.wall_take.basis)
    out += [lim.basis for lim in targets.site_limits]
    out += [t.basis for t in targets.spaces]
    out += [g.basis for g in targets.growth_allowances if g.study_id == study_id]
    return out
