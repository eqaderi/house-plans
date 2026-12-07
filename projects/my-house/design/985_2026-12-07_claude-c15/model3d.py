"""3D model of the field and of C15 on it, for the viewer in 3d.html (three.js, see viewer_template.html and vendor/).

C15 (stmt-059, stmt-066), what changed here:
- Railings stand only on the plans' guard lines (the `guards` argument of build_model), at the height of the surface or the wall top
  they stand on; a stair's railing follows the stair's slope. They are ordinary open railings: posts, a handrail, thin balusters.
  No rail is drawn along a joint: two outdoor surfaces that meet at one height, or an outside door (blocked_joints lists any).
- Garden and site walls are drawn piece by piece up to the ground they hold, so a wall beside a flight follows its steps.
- "Digging and filling" is the field alone: the surveyed ground with every dug area cut into it and every filled area raised on it.
- "What stands on what" is one floor at a time: its plate coloured by what carries each part (structure.classify), and under it only
  the walls, columns and beams that carry it, the floor they stand on, and the ground.
- "The bare field": height colours, a contour line every metre with its height, the two slopes, road, boundary, highest and lowest point.
- Eye-level views (model["eyes"]) and the lower floor with its walls at full height (group wallfull-lower) for the view of the stair's foot.

C14 (stmt-056): each floor view shows that floor alone, with nothing of the storeys above it; the indoor stair is built step by
step from design.indoor_stair(); the lift car and the people in it come from design.lift_car_rect() and design.LIFT_PEOPLE.

Everything is derived from the same Option and GroundModel that draw the plans and sections, and from the same structure lists
(structure.py); nothing is invented here.

Batches are keyed (group, colour) or (group, colour, surface): the viewer shows groups by mode and gives each surface its own
material (boards, tiles, paving, grass, plaster, concrete, stone, glass, metal). Groups: plan-<floor> (the opened floor),
wallcut-<floor> (its walls cut at 1.3 m), wallfull-lower, shell-<floor> and shellw-<floor> (closed, without and with the stair well
open in its roof), terr-<floor>, base-<floor>, cols-<floor> and colcut-<floor>, st-<floor>-up and st-<floor>-dn (the stair flights
seen on that floor), core (stair and lift alone), fin (finished ground), sitewall, found, rail, garden, trees, people,
nat and field (the bare field), dig, sup-<floor>.

Model axes: x = u (field east), y = height above 1664 m, z = v (field south). Lengths are sent as whole centimetres (int16, base64).
"""

from __future__ import annotations

import base64
import math
import sys
from array import array

import engine as E
import structure as S
from shapely import constrained_delaunay_triangles
from shapely.affinity import rotate, scale
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

Z0 = 1664.0
CELL = 0.5
WALL_CUT = 1.3  # dollhouse walls are cut at this height above the floor
EYE = 1.6  # eye height of the standing views
RAIL_H = 1.1  # a railing's handrail above what people stand on
STOREY = {"road": 3.0, "main": 3.6, "lower": 3.3}  # clear height drawn; the slab above adds 0.3
SHELL = {"road": (0.78, 0.79, 0.78), "main": (0.96, 0.95, 0.92), "lower": (0.85, 0.78, 0.68)}
ROOM = {"day": (0.96, 0.92, 0.85), "kitchen": (0.96, 0.89, 0.77), "sleep": (0.89, 0.92, 0.95), "wet": (0.85, 0.93, 0.92),
        "hall": (0.96, 0.96, 0.94), "core": (0.95, 0.93, 0.91), "service": (0.91, 0.90, 0.87), "garage": (0.89, 0.90, 0.89),
        "lift": (0.83, 0.87, 0.89), "stair": (0.95, 0.93, 0.91), "study": (0.91, 0.89, 0.94)}
GROUND = {"paved": (0.87, 0.81, 0.70), "lawn": (0.55, 0.72, 0.40), "court": (0.80, 0.78, 0.73), "stair": (0.78, 0.75, 0.69),
          "pit": (0.66, 0.55, 0.42), "void": (0.66, 0.55, 0.42), "landing": (0.82, 0.78, 0.70), "bank": (0.50, 0.63, 0.38)}
SLAB = {"terrace": (0.88, 0.82, 0.70), "deck": (0.85, 0.79, 0.69), "green": (0.60, 0.74, 0.48)}
FURN = {"furn": ((0.99, 0.98, 0.95), 0.45), "bench": ((0.80, 0.74, 0.64), 0.9), "car": ((0.60, 0.71, 0.80), 0.95),
        "fixture": ((0.97, 0.97, 0.96), 0.4), "mat": ((0.80, 0.87, 0.76), 0.03)}
WOOD = (0.74, 0.60, 0.44)
WOOD_DARK = (0.58, 0.46, 0.34)
FABRIC = (0.58, 0.66, 0.70)
LINEN = (0.98, 0.97, 0.94)
BLANKET = ((0.72, 0.80, 0.86), (0.90, 0.78, 0.68), (0.78, 0.86, 0.76))
STEEL = (0.80, 0.82, 0.84)
TREAD = (0.83, 0.72, 0.56)
STAIR_BODY = (0.90, 0.89, 0.86)
RAIL = (0.17, 0.19, 0.22)  # painted steel: posts, handrails, balusters
GLASS_CLEAR = (0.55, 0.76, 0.86, 0.38)
EARTH = (0.64, 0.53, 0.39)
SKIN = ((0.87, 0.72, 0.60), (0.78, 0.60, 0.46), (0.93, 0.80, 0.69))
SHIRT = ((0.80, 0.36, 0.30), (0.27, 0.45, 0.62), (0.92, 0.75, 0.33), (0.36, 0.56, 0.44), (0.62, 0.45, 0.66), (0.90, 0.90, 0.88))
TROUSERS = ((0.20, 0.24, 0.30), (0.33, 0.31, 0.28), (0.24, 0.30, 0.42))
CONCRETE = (0.74, 0.74, 0.72)
CUT_FACE = (0.68, 0.53, 0.40)
FRAME = (0.93, 0.93, 0.91)  # window frames
SILL = (0.80, 0.78, 0.74)
# The third item of a batch key names the surface: the viewer gives each its own pattern and shine (C14, stmt-057)
FLOOR_MAT = {"day": "timber", "sleep": "timber", "hall": "timber", "study": "timber", "stair": "timber", "kitchen": "tile", "wet": "tile",
             "service": "tile", "garage": "concrete", "lift": "concrete", "core": "timber"}
# floor finishes of the opened floors: oak boards in the rooms people live in, tiles where there is water, concrete in the garage
FLOOR = {"day": (0.79, 0.65, 0.47), "sleep": (0.76, 0.66, 0.53), "hall": (0.83, 0.72, 0.57), "study": (0.74, 0.61, 0.46), "stair": (0.83, 0.72, 0.57),
         "core": (0.83, 0.72, 0.57), "kitchen": (0.84, 0.81, 0.75), "wet": (0.76, 0.85, 0.86), "service": (0.80, 0.80, 0.77),
         "garage": (0.70, 0.70, 0.68), "lift": (0.68, 0.70, 0.72)}
GROUND_MAT = {"paved": "paving", "lawn": "grass", "court": "paving", "stair": "paving", "pit": "earth", "void": "earth", "landing": "paving",
              "bank": "grass"}
SLAB_MAT = {"terrace": "paving", "deck": "deck", "green": "grass"}
STONE = (0.62, 0.58, 0.52)
GLASS = (0.33, 0.52, 0.64)
# height colours of the bare field (low to high) and of the ground everywhere else; the viewer colours "hyps" and "terrain" batches
HYPS = [(0.42, 0.66, 0.52), (0.62, 0.78, 0.50), (0.86, 0.88, 0.52), (0.95, 0.80, 0.46), (0.90, 0.64, 0.40), (0.78, 0.49, 0.36), (0.64, 0.38, 0.33)]
EARTHY = [(0.60, 0.64, 0.42), (0.66, 0.68, 0.46), (0.72, 0.71, 0.50), (0.76, 0.73, 0.54)]
ZRANGE = (1664.5, 1678.2)
# digging and filling: metres dug (light to dark orange), metres filled (light to dark green)
CUT_STEPS = [(1.0, (1.00, 0.87, 0.64), "less than 1 m deep"), (2.0, (0.99, 0.73, 0.42), "1 to 2 m deep"), (3.0, (0.94, 0.56, 0.25), "2 to 3 m deep"),
             (4.0, (0.82, 0.39, 0.13), "3 to 4 m deep"), (99.0, (0.60, 0.24, 0.07), "more than 4 m deep")]
FILL_STEPS = [(1.0, (0.74, 0.88, 0.64), "less than 1 m high"), (2.0, (0.47, 0.73, 0.43), "1 to 2 m high"), (99.0, (0.22, 0.52, 0.27), "more than 2 m high")]
UNTOUCHED = (0.84, 0.82, 0.77)
# what stands on what: the four classes of structure.classify, in plain words
SUP_WORDS = {"ground": "Rests on the ground", "wall": "Sits directly on a wall or a beam", "span": "Spans from one wall or beam to the next",
             "cantilever": "Sticks out past its last support (1.4 m at most)", "unsupported": "STANDS ON NOTHING"}
SUP_WALL = (0.47, 0.49, 0.52)
SUP_BEAM = (0.30, 0.29, 0.34)
SUP_COL = (0.14, 0.15, 0.17)
SUP_BASE = (0.68, 0.68, 0.66)
WALKABLE = ("terrace", "deck", "green", "court", "paved", "landing", "stair", "lawn")
JOINT_MIN = 0.9  # two surfaces are joined where they share at least this much edge at one height
JOINT_DZ = 0.03
BLOCK_MIN = 0.3  # a rail along more than this much of a joint closes it


# ---------------------------------------------------------------- plan geometry of rails and joints
def _segs(geom) -> list[tuple]:
    """Straight pieces ((u0, v0), (u1, v1)) of any line or polygon outline."""
    out = []
    for ln in S._lines(geom):
        cs = [c[:2] for c in ln.coords]
        out += [(a, b) for a, b in zip(cs, cs[1:]) if math.dist(a, b) > 1e-6]
    return out


def _merge(iv: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out: list[list[float]] = []
    for lo, hi in sorted(iv):
        if out and lo <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return [(a, c) for a, c in out]


def _along(seg, others, dist: float, sin_max: float = 0.26) -> list[tuple[float, float]]:
    """The stretches (metres from seg's start) of seg that a segment of `others` runs along: parallel to it and no further than dist."""
    (ax, ay), (bx, by) = seg
    L = math.hypot(bx - ax, by - ay)
    if L < 1e-9:
        return []
    ux, uy = (bx - ax) / L, (by - ay) / L
    out = []
    for (cx, cy), (dx, dy) in others:
        m = math.hypot(dx - cx, dy - cy)
        if m < 1e-9 or abs(ux * (dy - cy) - uy * (dx - cx)) / m > sin_max:
            continue
        s0, s1 = (cx - ax) * ux + (cy - ay) * uy, (dx - ax) * ux + (dy - ay) * uy
        o0, o1 = (cy - ay) * ux - (cx - ax) * uy, (dy - ay) * ux - (dx - ax) * uy
        if s0 > s1:
            s0, s1, o0, o1 = s1, s0, o1, o0
        lo, hi = max(0.0, s0), min(L, s1)
        if abs(o1 - o0) < 1e-9 or s1 - s0 < 1e-9:
            if abs(o0) > dist:
                continue
        else:  # the other piece drifts away: keep the stretch where it is still within dist
            k = (o1 - o0) / (s1 - s0)
            sa, sb = sorted((s0 + (-dist - o0) / k, s0 + (dist - o0) / k))
            lo, hi = max(lo, sa), min(hi, sb)
        if hi - lo > 1e-6:
            out.append((lo, hi))
    return _merge(out)


def _sub(seg, lo: float, hi: float):
    (ax, ay), (bx, by) = seg
    L = math.hypot(bx - ax, by - ay)
    return ((ax + (bx - ax) * lo / L, ay + (by - ay) * lo / L), (ax + (bx - ax) * hi / L, ay + (by - ay) * hi / L))


def _minus(seg, iv, keep_min: float = 0.12) -> list[tuple]:
    """seg without the stretches iv; leftovers shorter than keep_min are dropped."""
    L = math.dist(*seg)
    out, at = [], 0.0
    for lo, hi in [*_merge(iv), (L, L)]:
        if lo - at >= keep_min:
            out.append(_sub(seg, at, lo))
        at = max(at, hi)
    return out


def surfaces(opt) -> list[tuple]:
    """(level key, terrace) of every outdoor surface people walk on, on all levels."""
    return [(k, t) for k, lv in opt.levels.items() for t in lv.terraces if t.kind in WALKABLE]


def surface_level(t, u: float, v: float) -> float:
    """Height of a surface at a point: a flight slopes from z at its top edge to z_end at its bottom edge."""
    if t.kind == "stair" and t.z_end is not None:
        return t.z + (t.z_end - t.z) * min(1.0, max(0.0, E.stair_t(t.geom, t.run, u, v)))
    return t.z


def _crossing_edges(t) -> list[tuple]:
    """(segment, height) of the edges people cross: every edge of a level surface; of a flight only its top and its bottom edge."""
    out = []
    flight = t.kind == "stair" and t.z_end is not None
    for a, c in _segs(t.geom):
        if not flight:
            out.append(((a, c), t.z))
            continue
        ta, tc = E.stair_t(t.geom, t.run, *a), E.stair_t(t.geom, t.run, *c)
        if abs(ta) < 0.03 and abs(tc) < 0.03:
            out.append(((a, c), t.z))
        elif abs(ta - 1) < 0.03 and abs(tc - 1) < 0.03:
            out.append(((a, c), t.z_end))
    return out


def _plan_key(opt, z: float) -> str:
    """The plan a thing at height z is drawn on (structure.plan_for), as a level key."""
    pz = S.plan_for(z)
    return min(opt.levels.values(), key=lambda lv: abs(lv.z - pz)).key


def joints(opt) -> list[dict]:
    """Every pair of outdoor surfaces that share at least 0.9 m of edge at one height: people walk from one onto the other there.

    All terraces of all levels are compared by their own height, not by the level they are filed under; a flight joins at its top
    edge (height z) and at its bottom edge (height z_end). Each joint: ids a and b, parts [(segment, height)], length, and keys,
    the plans a guard line across it would be drawn on.
    """
    surfs = surfaces(opt)
    edges = {t.id: _crossing_edges(t) for _, t in surfs}
    out = []
    for i, (ka, a) in enumerate(surfs):
        for kb, b in surfs[i + 1:]:
            if a.geom.distance(b.geom) > 0.05:
                continue
            parts = []
            for sa, za in edges[a.id]:
                for sb, zb in edges[b.id]:
                    if abs(za - zb) > JOINT_DZ:
                        continue
                    for lo, hi in _along(sa, [sb], 0.03, 0.02):
                        if hi - lo > 0.02:
                            parts.append((_sub(sa, lo, hi), (za + zb) / 2))
            total = sum(math.dist(*s) for s, _ in parts)
            if total >= JOINT_MIN:
                out.append({"a": a.id, "b": b.id, "parts": parts, "length": total,
                            "keys": {ka, kb} | {_plan_key(opt, z) for _, z in parts}})
    return out


def door_joints(opt) -> list[dict]:
    """Every outside door that opens onto an outdoor surface at its floor's height: the same kind of joint, between a room and a surface."""
    surfs = surfaces(opt)
    out = []
    for k, lv in opt.levels.items():
        for d in lv.doors:
            if "ext" not in (d.a, d.b):
                continue
            seg = ((d.u - d.w / 2, d.v), (d.u + d.w / 2, d.v)) if d.axis == "u" else ((d.u, d.v - d.w / 2), (d.u, d.v + d.w / 2))
            mid = Point(d.u, d.v)
            onto = [t.id for _, t in surfs if abs(surface_level(t, d.u, d.v) - lv.z) <= 0.06 and t.geom.distance(mid) < 0.45]
            if onto:
                room = d.a if d.b == "ext" else d.b
                out.append({"a": f"door of {room}", "b": onto[0], "parts": [(seg, lv.z)], "length": d.w, "keys": {k}})
    return out


def blocked_joints(opt, guards) -> list[str]:
    """Every joint that a rail closes: a guard line that runs along more than 0.3 m of the edge two surfaces share at one height.

    `guards` is {level key: [LineString]}: the plans' guard lines (checks.guards(...)["lines"]) or the rails this model draws
    (rail_lines). A guard line counts on the plans of the two surfaces and on the plan of the joint's height. Outside doors that
    open onto a surface are tested the same way and reported as "door of <room>". [] means every joint is open.
    """
    by_key = {k: [s for ln in lines for s in _segs(ln)] for k, lines in (guards or {}).items()}
    out = []
    for j in joints(opt) + door_joints(opt):
        segs = [s for k in sorted(j["keys"]) for s in by_key.get(k, [])]
        covered, where = 0.0, None
        for seg, z in j["parts"]:
            for lo, hi in _along(seg, segs, 0.25):
                covered += hi - lo
                if where is None:
                    (pu, pv), _ = _sub(seg, lo, hi)
                    where = (pu, pv, z)
        if covered > BLOCK_MIN:
            out.append(f"{j['a']} ↔ {j['b']}: a rail runs along {covered:.2f} m of the {j['length']:.2f} m they share at {where[2]:.2f} m "
                       f"(from u {where[0]:.2f}, v {where[1]:.2f})")
    return out


def _rail_runs(opt, gm, guards, elements=()) -> list[dict]:
    """The railings this model draws: [{key, group, pts}] with pts = [(u, v, z it stands on, z of the handrail's top)] every 0.11 m or so.

    Only on the plans' guard lines. In this order: (1) walls of the structure list that carry a guard line of their own stand first,
    with the rail on the wall's top; (2) the other guard lines are laid on the true edges of the surfaces of their plan; (3) what is
    left is a wall derived from the ground. Then a line that runs beside an earlier one at about the same height is the same rail;
    no rail along a joint or an outside door; none where a wall rises beside it; and where the wall is already 1.1 m above what
    people stand on, the wall is the guard.
    """
    if not guards:
        return []
    surfs = surfaces(opt)
    wall_els = [e for e in elements if e.geom.geom_type == "LineString" and e.kind in ("wall", "retaining")]
    openings = [(seg, z) for j in joints(opt) + door_joints(opt) for seg, z in j["parts"]]
    wall_solid = prep(unary_union([e.geom.buffer(e.t / 2 + 0.01, cap_style=2) for e in wall_els] or [Polygon()]))

    def ground(u, v):
        """Finished ground at a point, or nothing where a wall of the structure list stands."""
        return None if wall_solid.contains(Point(u, v)) else gm.finished(u, v)

    def near_surfaces(u, v, reach):
        p = Point(u, v)
        return [(kk, t) for kk, t in surfs if t.geom.distance(p) <= reach]

    def heights(k, seg, el, u, v):
        """(what the rail stands on, what people stand on, its surface or None) at a point of a piece; None where there is nothing."""
        (ax, ay), (bx, by) = seg
        L = math.hypot(bx - ax, by - ay)
        nu, nv = -(by - ay) / L, (bx - ax) / L
        if el is not None:  # on a wall's top: people stand on the highest surface or ground within reach of it
            off = el.t / 2 + 0.15
            cand = [(surface_level(t, u, v), t) for _, t in near_surfaces(u, v, el.t / 2 + 0.2)]
            cand = [c for c in cand if c[0] <= el.z_top + 0.3]
            near = [z for z in (ground(u + nu * off, v + nv * off), ground(u - nu * off, v - nv * off)) if z is not None and z <= el.z_top + 0.3]
            stand = max([c[0] for c in cand] + near, default=el.z_top - RAIL_H)
            top_s = max(cand, key=lambda c: c[0], default=(None, None))
            return el.z_top, stand, top_s[1] if (top_s[1] is not None and top_s[0] >= stand - 0.05) else None
        p = Point(u, v)
        cand = [(surface_level(t, u, v), t) for kk, t in surfs
                if (kk == k or _plan_key(opt, surface_level(t, u, v)) == k) and t.geom.boundary.distance(p) < 0.05]
        near = max([z for z in (ground(u + nu * 0.15, v + nv * 0.15), ground(u - nu * 0.15, v - nv * 0.15)) if z is not None], default=None)
        best = max(cand, key=lambda c: c[0], default=(None, None))
        if best[1] is not None and (near is None or best[0] >= near - 0.05):
            return best[0], best[0], best[1]
        return (near, near, None) if near is not None else None

    # 1. walls with a guard line of their own, 2. guard lines on surface edges, 3. the rest
    pieces = []  # (key, segment, wall element or None)
    # a wall's guard line may be drawn on the plan of the floor that draws the flight beside it, not on the plan of the wall's top
    # (checks.guards, fix-round audit F-06): the wall's rail is looked for on every plan and built once
    all_gsegs = [s for lines in guards.values() for ln in lines for s in _segs(ln)]
    for e in wall_els if all_gsegs else []:
        k = _plan_key(opt, e.z_top)
        for seg in _segs(e.geom):
            pieces += [(k, _sub(seg, lo, hi), e) for lo, hi in _along(seg, all_gsegs, 0.03, 0.05) if hi - lo > 0.3]
    walls_n = len(pieces)
    for k, lines in guards.items():
        if not lines:
            continue
        cover = unary_union(lines).buffer(0.13)
        seen = []
        for kk, t in surfs:
            if kk != k and _plan_key(opt, t.z) != k and (t.z_end is None or _plan_key(opt, t.z_end) != k):
                continue
            for seg in _segs(t.geom):
                for part in _segs(LineString(seg).intersection(cover)):
                    if math.dist(*part) >= 0.2:
                        pieces.append((k, part, None))
                        seen.append(LineString(part))
        done = unary_union(seen + [LineString(s) for _, s, _ in pieces[:walls_n]] or [Point(-99, -99)]).buffer(0.3)
        for part in _segs(unary_union(lines).difference(done)):
            if math.dist(*part) >= 0.3:
                pieces.append((k, part, None))

    rail_walls = {e.id for _, _, e in pieces[:walls_n]}
    kept: list[tuple] = []
    for k, seg, el in pieces:
        (ax, ay), (bx, by) = seg
        L = math.dist(*seg)
        cut = []
        mid = ((ax + bx) / 2, (ay + by) / 2)
        h_mid, h_a = heights(k, seg, el, *mid), heights(k, seg, el, ax, ay)
        if h_mid is None:
            continue
        base_mid = h_mid[0]
        sloped = h_a is None or abs(base_mid - h_a[0]) > 0.05
        # the same rail drawn already, a little to the side
        for kk, s2, e2 in kept:
            for lo, hi in _along(seg, [s2], 0.3):
                m = _sub(seg, (lo + hi) / 2, (lo + hi) / 2)[0]
                h1, h2 = heights(k, seg, el, *m), heights(kk, s2, e2, *m)
                if h1 is None or h2 is None or abs(h1[0] - h2[0]) < 2.0:
                    cut.append((lo, hi))
        # joints and outside doors stay open
        for s2, z in openings:
            for lo, hi in _along(seg, [s2], 0.25):
                h1 = heights(k, seg, el, *_sub(seg, (lo + hi) / 2, (lo + hi) / 2)[0])
                if h1 is not None and abs(h1[1] - z) < 0.6:
                    cut.append((lo, hi))
        # a wall rising beside it: a house wall of that storey, or a wall of the structure list at least 0.5 m higher
        n = max(1, round(L / 0.125))
        for i in range(n):
            lo, hi = L * i / n, L * (i + 1) / n
            m = _sub(seg, (lo + hi) / 2, (lo + hi) / 2)[0]
            p = Point(m)
            h1 = heights(k, seg, el, *m) if sloped else h_mid
            if h1 is None:
                cut.append((lo, hi))
                continue
            base = h1[0]
            house = any(lv.z < base + 0.35 and lv.z + STOREY[lv.key] + 0.3 > base + 0.5 and lv.footprint.buffer(E.EXT_OUT + 0.03, join_style=2).contains(p)
                        for lv in opt.levels.values())
            wall = any(e is not el and not (el is not None and e.id in rail_walls) and e.z_top >= base + 0.5 and e.z_bot <= base + 0.3
                       and e.geom.distance(p) < e.t / 2 + 0.08 for e in wall_els)
            if house or wall:
                cut.append((lo, hi))
        kept += [(k, part, el) for part in _minus(seg, cut, 0.15)]
    # a short piece that touches no other piece is a leftover, not a railing
    ends = [q for _, sg, _ in kept for q in sg]
    kept = [(k, sg, el) for k, sg, el in kept
            if math.dist(*sg) >= 0.45 or any(sum(math.dist(q, x) < 0.12 for x in ends) > 1 for q in sg)]

    runs = []
    for k, seg, el in kept:
        L = math.dist(*seg)
        n = max(1, math.ceil(L / 0.11))
        pts = []
        for i in range(n + 1):
            u, v = _sub(seg, L * i / n, L * i / n)[0]
            h1 = heights(k, seg, el, u, v)
            pts.append((u, v, h1[0], max(h1[0], h1[1] + RAIL_H)) if h1 is not None else None)
        h_mid = heights(k, seg, el, *_sub(seg, L / 2, L / 2)[0])
        surf = h_mid[2] if h_mid is not None else None
        slab = surf is not None and surf.kind in SLAB and not getattr(surf, "finish", "")
        group = f"terr-{next(kk for kk, t in surfs if t is surf)}" if slab else "rail"
        # where the wall is already as high as a guard, the wall is the guard: no rail on it
        cur: list = []
        for p in [*pts, None]:
            if p is not None and p[3] - p[2] >= 0.05:
                cur.append(p)
                continue
            if len(cur) > 3:
                runs.append({"key": k, "group": group, "pts": cur, "wall": el.id if el is not None else ""})
            cur = []
    return runs


SOLID_GROUPS = ("base-", "shell-", "shellw-", "cols-", "sitewall", "found")


def standing_on_surfaces(opt, model: dict) -> list[str]:
    """Anything solid of the finished model (a storey's body or plinth, a column, a site or foundation wall) that stands on an outdoor
    surface where people walk: [] means none.

    Read from the model's own triangles, after it is built: every upright triangle of those groups whose middle lies more than 0.35 m
    inside a walkable surface of the plans, between 0.2 and 1.9 m above it. It can fail: the main floor's plinth, drawn round the part
    of the lounge's porch under the living room, is reported as "base-main on loggia" (the owner saw it on 2026-12-07; the rails
    were tested, the walls were not)."""
    import base64
    import struct

    surfs = [(t, prep(t.geom.buffer(-0.35))) for _, t in surfaces(opt) if not t.geom.buffer(-0.35).is_empty]
    found: dict = {}
    for item in model["tris"]:
        g = item["g"]
        if not g.startswith(SOLID_GROUPS):
            continue
        raw = base64.b64decode(item["p"])
        vals = struct.unpack(f"<{len(raw) // 2}h", raw)
        for i in range(0, len(vals) - 8, 9):
            us, hs, vs = vals[i:i + 9:3], vals[i + 1:i + 9:3], vals[i + 2:i + 9:3]
            if max(hs) - min(hs) < 30:  # centimetres: not upright
                continue
            cu, ch, cv = sum(us) / 300.0, sum(hs) / 300.0 + model["z0"], sum(vs) / 300.0
            p = Point(cu, cv)
            for t, inner in surfs:
                if inner.contains(p) and 0.2 < ch - surface_level(t, cu, cv) < 1.9:
                    found[(g, t.id)] = found.get((g, t.id), 0) + 1
    return [f"{g} stands on {tid} ({n} faces)" for (g, tid), n in sorted(found.items())]


def rail_lines(opt, gm, guards, elements=()) -> dict:
    """The railings this model draws, as plan lines under the same keys as `guards`: blocked_joints(opt, rail_lines(...)) must be []."""
    out: dict[str, list] = {}
    for r in _rail_runs(opt, gm, guards, elements):
        out.setdefault(r["key"], []).append(LineString([p[:2] for p in r["pts"]]))
    return out


# ---------------------------------------------------------------- triangles
def _kinks(pts, tol: float = 0.012) -> list[int]:
    """Indices of the points where a 3D polyline bends: the straight pieces between them are drawn as one bar each."""
    keep, i = [0], 0
    while i < len(pts) - 1:
        j = i + 1
        while j + 1 < len(pts):
            a, c = pts[i], pts[j + 1]
            L = math.dist(a, c) or 1.0
            ok = True
            for q in pts[i + 1:j + 1]:
                t = sum((q[d] - a[d]) * (c[d] - a[d]) for d in range(3)) / (L * L)
                if math.dist(q, [a[d] + (c[d] - a[d]) * t for d in range(3)]) > tol:
                    ok = False
                    break
            if not ok:
                break
            j += 1
        keep.append(j)
        i = j
    return keep


class Builder:
    def __init__(self) -> None:
        self.tris: dict[tuple, list[int]] = {}
        self.lines: dict[tuple, list[int]] = {}
        self.labels: list[dict] = []
        self._z: dict[tuple[int, int], float] = {}

    # -- primitives
    def zn(self, u: float, v: float) -> float:
        k = (round(u * 100), round(v * 100))
        if k not in self._z:
            self._z[k] = E.zg_safe(u, v)
        return self._z[k]

    @staticmethod
    def _p(u: float, v: float, z: float) -> list[int]:
        return [round(u * 100), round((z - Z0) * 100), round(v * 100)]

    def tri(self, key: tuple, a, b, c, n) -> None:
        """Triangle (u, v, z) x 3, wound so its normal agrees with the hint n = (nu, nv, nz)."""
        ax, ay, az = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        bx, by, bz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        # normal in model axes (x=u, y=z, z=v)
        mx, my, mz = ax, az, ay
        nx, ny, nz_ = bx, bz, by
        cx, cy, cz = my * nz_ - mz * ny, mz * nx - mx * nz_, mx * ny - my * nx
        if cx * n[0] + cy * n[2] + cz * n[1] < 0:
            b, c = c, b
        self.tris.setdefault(key, []).extend(self._p(*a) + self._p(*b) + self._p(*c))

    def quad(self, key: tuple, a, b, c, d, n) -> None:
        self.tri(key, a, b, c, n)
        self.tri(key, a, c, d, n)

    def line(self, key: tuple, pts) -> None:
        """key = (group, (r, g, b, a)) or (group, (r, g, b, a), width in pixels)."""
        out = self.lines.setdefault(key, [])
        for a, b in zip(pts, pts[1:]):
            out.extend(self._p(*a) + self._p(*b))

    def label(self, group: str, text: str, u: float, v: float, z: float, sub: str = "", cls: str = "", rank: float = 0.0) -> None:
        self.labels.append({"g": group, "t": text, "s": sub, "k": cls, "p": [round(u, 2), round(z - Z0, 2), round(v, 2)], "r": round(rank, 1)})

    # -- solids
    def flat(self, key: tuple, poly, zf, up: bool = True) -> None:
        for g in E.polys(poly):
            for t in constrained_delaunay_triangles(g).geoms:
                a, b, c = [(x, y, zf(x, y) if callable(zf) else zf) for x, y in t.exterior.coords[:3]]
                self.tri(key, a, b, c, (0, 0, 1 if up else -1))

    def sides(self, key: tuple, poly, z0, z1) -> None:
        """Vertical faces around a polygon between z0 and z1 (numbers or functions of u, v)."""
        for g in E.polys(poly):
            pg = prep(g)
            for ring in [g.exterior, *g.interiors]:
                cs = list(ring.coords)
                for (u0, v0), (u1, v1) in zip(cs, cs[1:]):
                    d = math.hypot(u1 - u0, v1 - v0)
                    if d < 1e-6:
                        continue
                    n = ((v1 - v0) / d, -(u1 - u0) / d)
                    m = ((u0 + u1) / 2, (v0 + v1) / 2)
                    if pg.contains(Point(m[0] + n[0] * 0.01, m[1] + n[1] * 0.01)):
                        n = (-n[0], -n[1])

                    def f(z, u, v):
                        return z(u, v) if callable(z) else z

                    a, b = (u0, v0, f(z0, u0, v0)), (u1, v1, f(z0, u1, v1))
                    c, e = (u1, v1, f(z1, u1, v1)), (u0, v0, f(z1, u0, v0))
                    self.tri(key, a, b, c, (n[0], n[1], 0))
                    self.tri(key, a, c, e, (n[0], n[1], 0))

    def wall(self, key: tuple, lines, inside, z0, z1) -> None:
        """Vertical faces along loose line segments; `inside` is the polygon they bound."""
        pg = prep(inside)
        for ln in lines:
            cs = list(ln.coords)
            for (u0, v0), (u1, v1) in zip(cs, cs[1:]):
                d = math.hypot(u1 - u0, v1 - v0)
                if d < 1e-6:
                    continue
                n = ((v1 - v0) / d, -(u1 - u0) / d)
                if pg.contains(Point((u0 + u1) / 2 + n[0] * 0.02, (v0 + v1) / 2 + n[1] * 0.02)):
                    n = (-n[0], -n[1])
                m = max(1, int(d / 0.5))
                for k in range(m):
                    p0 = (u0 + (u1 - u0) * k / m, v0 + (v1 - v0) * k / m)
                    p1 = (u0 + (u1 - u0) * (k + 1) / m, v0 + (v1 - v0) * (k + 1) / m)
                    a, c = (*p0, z0(*p0)), (*p1, z0(*p1))
                    e, f = (*p1, z1), (*p0, z1)
                    self.tri(key, a, c, e, (n[0], n[1], 0))
                    self.tri(key, a, e, f, (n[0], n[1], 0))

    def prism(self, key: tuple, poly, z0: float, z1: float, edges: tuple | None = None, bottom: bool = False,
              top_key: tuple | None = None) -> None:
        self.flat(top_key or key, poly, z1)
        if bottom:
            self.flat(key, poly, z0, up=False)
        self.sides(key, poly, z0, z1)
        if edges:
            for g in E.polys(poly):
                for ring in [g.exterior, *g.interiors]:
                    cs = list(ring.simplify(0.01).coords)
                    self.line(edges, [(u, v, z1) for u, v in cs])
                    self.line(edges, [(u, v, z0) for u, v in cs])
                    for u, v in cs[:-1]:
                        self.line(edges, [(u, v, z0), (u, v, z1)])

    def post(self, key: tuple, u: float, v: float, z0: float, z1: float, s: float, cap: bool = True) -> None:
        """A square post s wide from z0 to z1."""
        h = s / 2
        c = [(u - h, v - h), (u + h, v - h), (u + h, v + h), (u - h, v + h)]
        for (a, d), n in zip(zip(c, c[1:] + c[:1]), ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            self.quad(key, (*a, z0), (*d, z0), (*d, z1), (*a, z1), n)
        if cap:
            self.quad(key, *[(x, y, z1) for x, y in c], (0, 0, 1))

    def bar(self, key: tuple, p0, p1, w: float, h: float) -> None:
        """A straight bar between two points of its top centre line, w wide and h deep: handrails, rails, slats. It may slope."""
        du, dv = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(du, dv)
        if L < 1e-6:
            return
        nu, nv = -dv / L * w / 2, du / L * w / 2
        top = [(p0[0] + nu, p0[1] + nv, p0[2]), (p0[0] - nu, p0[1] - nv, p0[2]), (p1[0] - nu, p1[1] - nv, p1[2]), (p1[0] + nu, p1[1] + nv, p1[2])]
        bot = [(x, y, z - h) for x, y, z in top]
        self.quad(key, *top, (0, 0, 1))
        self.quad(key, *bot, (0, 0, -1))
        self.quad(key, top[0], top[3], bot[3], bot[0], (nu, nv, 0))
        self.quad(key, top[1], top[2], bot[2], bot[1], (-nu, -nv, 0))
        self.quad(key, top[0], top[1], bot[1], bot[0], (-du, -dv, 0))
        self.quad(key, top[3], top[2], bot[2], bot[3], (du, dv, 0))

    def railing(self, key: tuple, pts) -> None:
        """An ordinary open railing along pts = [(u, v, z it stands on, z of the handrail's top)], one point every 0.11 m or so:
        posts, a handrail, a bottom rail and thin balusters. Where it is lower than 0.55 m (on a parapet): posts and a handrail."""
        if len(pts) < 2:
            return
        s = [0.0]
        for a, c in zip(pts, pts[1:]):
            s.append(s[-1] + math.hypot(c[0] - a[0], c[1] - a[1]))
        for i, j in zip(k := _kinks([(p[0], p[1], p[3]) for p in pts]), k[1:]):
            self.bar(key, (pts[i][0], pts[i][1], pts[i][3]), (pts[j][0], pts[j][1], pts[j][3]), 0.06, 0.04)
        corners = set(_kinks([(p[0], p[1], 0.0) for p in pts]))
        posts, last = set(), -9.0
        n_mid = max(1, math.ceil(s[-1] / 1.5))
        want = [s[-1] * q / n_mid for q in range(n_mid + 1)]
        for i, d in enumerate(s):
            if i in corners or (want and d >= want[0] - 1e-6):
                while want and d >= want[0] - 1e-6:
                    want.pop(0)
                if d - last > 0.3 or i in corners:
                    posts.add(i)
                    last = d
        posts.add(len(pts) - 1)
        for i in posts:
            self.post(key, pts[i][0], pts[i][1], pts[i][2], pts[i][3] - 0.02, 0.05)
        if all(p[3] - p[2] < 0.55 for p in pts):
            return
        # a bottom rail and balusters wherever there is room for them under the handrail
        tall = [i for i, p in enumerate(pts) if p[3] - p[2] >= 0.3]
        groups, cur = [], []
        for i in tall:
            if cur and i != cur[-1] + 1:
                groups.append(cur)
                cur = []
            cur.append(i)
        if cur:
            groups.append(cur)
        for grp in groups:
            sub = [pts[i] for i in grp]
            for i, j in zip(k := _kinks([(p[0], p[1], p[2]) for p in sub]), k[1:]):
                a, c = sub[i], sub[j]
                if abs(c[2] - a[2]) <= 1.2 * math.dist(a[:2], c[:2]):  # where the wall under it steps, the bottom rail steps with it
                    self.bar(key, (a[0], a[1], a[2] + 0.11), (c[0], c[1], c[2] + 0.11), 0.035, 0.03)
            for i in grp:
                if i not in posts:
                    self.post(key, pts[i][0], pts[i][1], pts[i][2] + 0.08, pts[i][3] - 0.03, 0.02, cap=False)

    def blob(self, key: tuple, u: float, v: float, z: float, r: float, squash: float = 0.85, rings: int = 5, seg: int = 10) -> None:
        """A ball: tree crowns and heads (the viewer rounds them off)."""
        pts = [[(u + r * math.sin(math.pi * i / rings) * math.cos(2 * math.pi * j / seg),
                 v + r * math.sin(math.pi * i / rings) * math.sin(2 * math.pi * j / seg),
                 z + r * squash * math.cos(math.pi * i / rings)) for j in range(seg)] for i in range(rings + 1)]
        for i in range(rings):
            for j in range(seg):
                a, b, c, d = pts[i][j], pts[i][(j + 1) % seg], pts[i + 1][(j + 1) % seg], pts[i + 1][j]
                m = ((a[0] + c[0]) / 2 - u, (a[1] + c[1]) / 2 - v, (a[2] + c[2]) / 2 - z)
                if i:
                    self.tri(key, a, b, c, m)
                if i < rings - 1:
                    self.tri(key, a, c, d, m)

    # -- draped surfaces
    def drape(self, key, domain, zf, cell: float = CELL) -> None:
        """Triangulated surface over `domain`, on a regular grid, with height zf(u, v).

        `key` is a batch key, or a function of (u, v) giving one.
        """
        fixed = None if callable(key) else key
        for dom in E.polys(domain):
            pd = prep(dom)
            u0, v0, u1, v1 = dom.bounds
            i0, i1 = math.floor(u0 / cell), math.ceil(u1 / cell)
            j0, j1 = math.floor(v0 / cell), math.ceil(v1 / cell)
            for i in range(i0, i1):
                for j in range(j0, j1):
                    sq = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                    k = fixed or key((i + 0.5) * cell, (j + 0.5) * cell)
                    if pd.contains(sq):
                        a, b, c, d = [(x, y, zf(x, y)) for x, y in sq.exterior.coords[:4]]
                        self.tri(k, a, b, c, (0, 0, 1))
                        self.tri(k, a, c, d, (0, 0, 1))
                    elif pd.intersects(sq):
                        self.flat(k, sq.intersection(dom), zf)

    def ribbon(self, key: tuple, pts, width: float, zf, head: float = 0.0) -> None:
        """A flat band along plan points, lying on zf(u, v); with head > 0 it ends in an arrow head that long."""
        s = [0.0]
        for a, c in zip(pts, pts[1:]):
            s.append(s[-1] + math.dist(a, c))
        body = s[-1] - head

        def at(d):
            i = max(k for k in range(len(s) - 1) if s[k] <= d + 1e-9)
            t = (d - s[i]) / ((s[i + 1] - s[i]) or 1.0)
            (a0, b0), (a1, b1) = pts[i], pts[i + 1]
            L = math.dist(pts[i], pts[i + 1]) or 1.0
            return (a0 + (a1 - a0) * t, b0 + (b1 - b0) * t), (-(b1 - b0) / L, (a1 - a0) / L)

        n = max(1, round(body / 0.5))
        for k in range(n):
            (p, np_), (q, nq) = at(body * k / n), at(body * (k + 1) / n)
            c4 = [(p[0] + np_[0] * width / 2, p[1] + np_[1] * width / 2), (p[0] - np_[0] * width / 2, p[1] - np_[1] * width / 2),
                  (q[0] - nq[0] * width / 2, q[1] - nq[1] * width / 2), (q[0] + nq[0] * width / 2, q[1] + nq[1] * width / 2)]
            self.quad(key, *[(x, y, zf(x, y)) for x, y in c4], (0, 0, 1))
        if head:
            (p, np_), (q, _) = at(body), at(s[-1])
            c3 = [(p[0] + np_[0] * width * 1.5, p[1] + np_[1] * width * 1.5), (p[0] - np_[0] * width * 1.5, p[1] - np_[1] * width * 1.5), q]
            self.tri(key, *[(x, y, zf(x, y)) for x, y in c3], (0, 0, 1))


def free_edges(poly, blockers) -> list[LineString]:
    """Edges of a plate that have nothing built against them: where its plinth wall shows."""
    ring = poly.exterior
    if blockers is not None and not blockers.is_empty:
        ring = ring.difference(blockers.buffer(0.08, join_style=2))
    out = []
    for g in getattr(ring, "geoms", [ring]):
        if g.geom_type == "LineString" and g.length > 0.4:
            out.append(g)
    return out


def contour_segments(step: float = 1.0):
    us = [x * 0.5 for x in range(-24, 70)]
    vs = [y * 0.5 for y in range(-2, 40)]
    zs = [[E.zg(u, v) for u in us] for v in vs]
    for k in range(1663, 1680):
        lev = k * step
        for j in range(len(vs) - 1):
            for i in range(len(us) - 1):
                c = [(us[i], vs[j], zs[j][i]), (us[i + 1], vs[j], zs[j][i + 1]),
                     (us[i + 1], vs[j + 1], zs[j + 1][i + 1]), (us[i], vs[j + 1], zs[j + 1][i])]
                if any(p[2] is None for p in c):
                    continue
                pts = []
                for a, b in zip(c, c[1:] + c[:1]):
                    if (a[2] - lev) * (b[2] - lev) < 0:
                        t = (lev - a[2]) / (b[2] - a[2])
                        pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
                if len(pts) == 2 and E.PARCEL.buffer(0.05).contains(LineString(pts)):
                    yield lev, pts


def _ramp(stops, t: float) -> tuple:
    t = min(1.0, max(0.0, t)) * (len(stops) - 1)
    i = min(len(stops) - 2, int(t))
    return tuple(stops[i][k] + (stops[i + 1][k] - stops[i][k]) * (t - i) for k in range(3))


def _hex(c) -> str:
    return "#" + "".join(f"{round(255 * x):02x}" for x in c[:3])


def _step(steps, d: float):
    return next(s for s in steps if d < s[0])


def _plain(text: str) -> str:
    """A plan's capital-letter name as an ordinary name."""
    return text.replace(" + GARDEN", "").replace(" · ", ", ").replace("WC", "wc").title().replace("Wc", "WC")


def build_model(opt: E.Option, gm: E.GroundModel, elements=(), swalls=(), guards=None, support=None):
    """Returns (model, ids of the structure elements and site walls drawn).

    guards: {level key: [LineString]}, the guard lines the plans draw (checks.guards(...)["lines"]); railings stand only on these.
    support: structure.support_report(opt, gm, elements) if the caller has it already; worked out here otherwise.
    """
    b = Builder()
    drawn: set[str] = set()
    zn = b.zn
    levels = opt.levels
    built = gm.built
    import design as D  # the design's own numbers: the stair, the lift car, the people in it, the trees

    def solid(e):
        if e.geom.geom_type == "Point":
            return box(e.geom.x - e.t / 2, e.geom.y - e.t / 2, e.geom.x + e.t / 2, e.geom.y + e.t / 2)
        return e.geom.buffer(e.t / 2, cap_style=2, join_style=2)

    order = sorted(levels.values(), key=lambda x: x.z)
    below_of = {order[i].key: order[i - 1] for i in range(1, len(order))}
    above_of = {order[i].key: order[i + 1] for i in range(len(order) - 1)}
    tops = {lv.key: lv.z + STOREY[lv.key] + 0.3 for lv in order}
    z_low = order[0].z
    house = unary_union([lv.footprint for lv in order])
    soft = (0.2, 0.2, 0.2, 0.35)
    edge = (0.16, 0.22, 0.27, 0.55)
    site_els = [e for e in elements if e.storey == "site" and e.kind in ("wall", "retaining") and e.geom.geom_type == "LineString"
                and not e.id.startswith("PW-")]

    def site_wall_solid(e):
        """A site wall's body; where it meets another site wall at a corner it runs half a thickness on, so the corner is closed."""
        cs = [c[:2] for c in e.geom.coords]
        if len(cs) != 2:
            return solid(e)
        (ax, ay), (bx, by) = cs
        L = math.dist(*cs)
        ux, uy = (bx - ax) / L, (by - ay) / L
        ends = []
        for (px, py), sgn in (((ax, ay), -1), ((bx, by), 1)):
            turn = False
            for o in site_els:
                oc = [c[:2] for c in o.geom.coords]
                if o is e or min(math.dist((px, py), oc[0]), math.dist((px, py), oc[-1])) > 0.06:
                    continue
                ol = math.dist(oc[0], oc[-1]) or 1.0
                turn = turn or abs(ux * (oc[-1][1] - oc[0][1]) - uy * (oc[-1][0] - oc[0][0])) / ol > 0.15
            ends.append((px + sgn * ux * e.t / 2, py + sgn * uy * e.t / 2) if turn else (px, py))
        return LineString(ends).buffer(e.t / 2, cap_style=2)

    site_solid = unary_union([site_wall_solid(e) for e in site_els] or [Polygon()])

    # ------------------------------------------------ the field as surveyed
    # The road and the land above it are not surveyed. They are drawn level across, at the height of
    # the west boundary, and wide enough that the model has no cliff on the uphill side.
    ring = list(E.PARCEL.exterior.coords)
    k = ring[1][0] / ring[1][1]  # west boundary: u = k v

    def strip(a: float, c: float):
        return Polygon([(k * -8 - a, -8), (k * 24 - a, 24), (k * 24 - c, 24), (k * -8 - c, -8)]).difference(E.PARCEL)

    def z_road(u: float, v: float) -> float:
        vc = min(18.2, max(0.2, v))
        return zn(round(k * vc + 0.3, 2), round(vc, 2))

    road = strip(0, 26)
    b.drape(("road", (0.60, 0.60, 0.59), "asphalt"), strip(0, 9), z_road, cell=1.0)
    b.drape(("road", (0.80, 0.79, 0.74), "ground"), strip(9, 26), z_road, cell=2.0)

    def densify(coords, step=0.5):
        out = []
        for (u0, v0), (u1, v1) in zip(coords, coords[1:]):
            n = max(2, int(math.hypot(u1 - u0, v1 - v0) / step))
            out += [(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n) for i in range(n)]
        return out + [out[0]]

    red = (0.72, 0.22, 0.14, 1.0)
    b.line(("parcel", red, 2.2), [(u, v, zn(u, v) + 0.12) for u, v in densify(ring)])
    # skirt around field and road so they read as one solid block of earth
    base = Z0 - 1.5
    block = unary_union([E.PARCEL, road]).buffer(0.01).buffer(-0.01)
    edge_pts = densify(list(block.exterior.coords))
    for (u0, v0), (u1, v1) in zip(edge_pts, edge_pts[1:]):
        a, c = (u0, v0, base), (u1, v1, base)
        on_road = [not E.PARCEL.buffer(0.05).contains(Point(p)) for p in ((u0, v0), (u1, v1))]
        d = (u1, v1, z_road(u1, v1) if on_road[1] else zn(u1, v1))
        e = (u0, v0, z_road(u0, v0) if on_road[0] else zn(u0, v0))
        m = block.centroid
        n = ((u0 + u1) / 2 - m.x, (v0 + v1) / 2 - m.y, 0)
        b.tri(("earth", (0.71, 0.63, 0.52), "earth"), a, c, d, n)
        b.tri(("earth", (0.71, 0.63, 0.52), "earth"), a, d, e, n)
    corners = list(zip(("NW", "SW", "SE", "NE"), ring[:4]))
    for name, (u, v) in corners:
        z = zn(u, v)
        b.line(("parcel", red, 2.2), [(u, v, z), (u, v, z + 1.6)])
        b.label("heights", f"{name} corner", u, v, z + 1.9, f"{z:.1f} m", "h")

    # ------------------------------------------------ the bare field (stmt-066: easier to read)
    b.drape(("nat", "hyps"), E.PARCEL, zn)
    brown = (0.36, 0.25, 0.14)
    for lev, pts in contour_segments():
        strong = int(lev) % 5 == 0
        b.line(("field", (*brown, 0.95 if strong else 0.75), 2.6 if strong else 1.2), [(u, v, lev + 0.06) for u, v in pts])
    for lev in range(1665, 1679):  # the height of every line, written where it crosses a line near each long boundary
        for v in (1.0, 17.4):
            us = [x * 0.1 for x in range(-110, 330)]
            hit = next((u for u, u2 in zip(us, us[1:]) if E.PARCEL.contains(Point(u, v)) and E.PARCEL.contains(Point(u2, v))
                        and (zn(u, v) - lev) * (zn(u2, v) - lev) <= 0), None)
            if hit is not None:
                b.label("field", f"{lev} m", hit, v, lev + 0.35, "", "c")

    mark = (0.07, 0.10, 0.14)

    def arrow(p0, p1, text, sub, at):
        n = 24
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        b.ribbon(("field", mark, "mark"), pts, 0.42, lambda u, v: zn(u, v) + 0.3, head=1.6)
        mid = pts[round(n * at)]
        b.label("field", text, mid[0], mid[1], zn(*mid) + 1.6, sub, "s")

    w_u = k * 9.0 + 0.4
    za, zb = zn(w_u, 9.0), zn(27.2, 9.0)
    arrow((w_u, 9.0), (27.2, 9.0), f"From the road down to the east edge: {za - zb:.1f} m lower",
          f"west → east, the steep slope: {100 * (za - zb) / (27.2 - w_u):.0f} cm down in every metre", 0.62)
    za, zb = zn(12.0, 0.5), zn(12.0, 17.9)
    arrow((12.0, 0.5), (12.0, 17.9), f"From north to south: {za - zb:.1f} m lower",
          f"the gentle slope: {100 * (za - zb) / 17.4:.0f} cm down in every metre", 0.22)
    # highest and lowest point of the surveyed ground
    grid = [(x * 0.25, y * 0.25) for x in range(-44, 132) for y in range(0, 75)]
    inside = [(u, v) for u, v in grid if E.PARCEL.buffer(-0.05).contains(Point(u, v)) and E.zg(u, v) is not None] + densify(ring, 0.25)
    hi, lo = max(inside, key=lambda p: zn(*p)), min(inside, key=lambda p: zn(*p))
    for (u, v), text, sub in ((hi, "Highest point", f"{zn(*hi):.1f} m above sea level"),
                              (lo, "Lowest point", f"{zn(*lo):.1f} m · {zn(*hi) - zn(*lo):.1f} m below the highest")):
        z = zn(u, v)
        b.line(("field", red, 2.6), [(u, v, z), (u, v, z + 2.6)])
        b.label("field", text, u, v, z + 3.0, sub, "hi")
    for name, (u, v) in corners:
        if min(math.dist((u, v), hi), math.dist((u, v), lo)) > 2.5:
            b.label("field", f"{name} corner", u, v, zn(u, v) + 1.9, f"{zn(u, v):.1f} m", "h")
    b.label("field", "The road", k * 5.0 - 4.5, 5.0, z_road(k * 5.0 - 4.5, 5.0) + 0.8, "about 9 m wide", "note")
    sm = ((ring[1][0] + ring[2][0]) / 2, ring[1][1])
    b.label("field", "The red line is your boundary", sm[0], sm[1], zn(sm[0], sm[1] - 0.1) + 0.9, f"about {E.PARCEL.area:.0f} m² inside it", "h")
    nu, nv = math.cos(math.radians(E.U_BEARING)), -math.sin(math.radians(E.U_BEARING))  # grid north in (u, v)
    n0 = (k * 13.0 - 3.2, 13.0)  # on the road
    b.ribbon(("field", (0.70, 0.22, 0.14), "mark"), [n0, (n0[0] + nu * 4, n0[1] + nv * 4)], 0.45, lambda u, v: z_road(u, v) + 0.1, head=1.5)
    b.label("field", "North", n0[0] + nu * 4.8, n0[1] + nv * 4.8, z_road(*n0) + 0.9, "", "hi")
    outline = [g.exterior for g in E.polys(house.intersection(E.PARCEL))]
    for g in outline:
        b.line(("field", (0.10, 0.14, 0.18, 0.9), 1.6), [(u, v, zn(u, v) + 0.22) for u, v in densify(list(g.coords), 0.25)])
    b.label("field", "The house will stand here", 11.0, 8.0, zn(11.0, 8.0) + 1.0, "the thin dark outline", "note")

    # ------------------------------------------------ the ground after the works
    b.drape(("fin", "terrain", "ground"), E.PARCEL.difference(gm.works.buffer(0.001)).difference(site_solid), zn)
    for r in gm.regions:
        key = ("fin", GROUND[r.kind], GROUND_MAT[r.kind])
        src = max((t for lv in levels.values() for t in lv.terraces if t.geom.intersects(r.geom) and t.kind == r.kind),
                  key=lambda t: t.geom.intersection(r.geom).area, default=None)
        if src is not None and getattr(src, "finish", "") in GROUND:  # drawn as its finish (a planting bed filed as lawn)
            key = ("fin", GROUND[src.finish], GROUND_MAT[src.finish])
        if r.kind in ("pit", "void"):  # brown where the floor is dug in, plain ground where it stands above the hill
            b.drape(lambda u, v, r=r: ("fin", GROUND["pit"], "earth") if zn(u, v) > r.z + 0.02 else ("fin", "terrain", "ground"), r.geom, r.level)
        elif r.kind == "stair":
            # real steps: n risers, n - 1 treads along the flight's axis (C14)
            (a0, b0), (a1, b1) = E.stair_axis(r.geom, r.run)
            L = math.hypot(a1 - a0, b1 - b0)
            du, dv = (a1 - a0) / L, (b1 - b0) / L
            n = getattr(src, "risers", None) or max(2, round(abs(r.z - r.z_end) / 0.155))
            rise = (r.z - r.z_end) / n
            zb = min(r.z, r.z_end) - 0.25
            for i in range(1, n):
                s0, s1 = L * (i - 1) / (n - 1), L * i / (n - 1)
                band = Polygon([(a0 + du * s0 - dv * 9, b0 + dv * s0 + du * 9), (a0 + du * s0 + dv * 9, b0 + dv * s0 - du * 9),
                                (a0 + du * s1 + dv * 9, b0 + dv * s1 - du * 9), (a0 + du * s1 - dv * 9, b0 + dv * s1 + du * 9)])
                for g in E.polys(r.geom.intersection(band)):
                    b.prism(("fin", (0.72, 0.70, 0.65), "concrete"), g, zb, r.z - i * rise, edges=("fin", (0.3, 0.3, 0.3, 0.45)), top_key=key)
        else:
            b.flat(key, r.geom, r.z)
        # cut faces where the natural ground stands above the edge of this region (walls are drawn from the wall lists below)
        pr = prep(r.geom)
        for ringc in [r.geom.exterior, *r.geom.interiors]:
            cs = list(ringc.coords)
            for (ua, va), (ub, vb) in zip(cs, cs[1:]):
                d = math.hypot(ub - ua, vb - va)
                if d < 1e-6:
                    continue
                n = ((vb - va) / d, -(ub - ua) / d)
                if pr.contains(Point((ua + ub) / 2 + n[0] * 0.02, (va + vb) / 2 + n[1] * 0.02)):
                    n = (-n[0], -n[1])
                m = max(1, int(d / 0.5))
                for i in range(m):
                    p0 = (ua + (ub - ua) * i / m, va + (vb - va) * i / m)
                    p1 = (ua + (ub - ua) * (i + 1) / m, va + (vb - va) * (i + 1) / m)
                    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    out = (mid[0] + n[0] * 0.03, mid[1] + n[1] * 0.03)
                    if not E.PARCEL.contains(Point(out)) or gm.region_at(*out) is not None or site_solid.contains(Point(out)):
                        continue  # off the field, another platform, or a listed wall stands on this edge
                    zi, zo = r.level(mid[0] - n[0] * 0.03, mid[1] - n[1] * 0.03), zn(*out)
                    if zo - zi < 0.03:
                        continue
                    nn = (-n[0], -n[1], 0)
                    b.quad(("fin", CUT_FACE, "earth"), (*p0, r.level(*p0)), (*p1, r.level(*p1)), (*p1, zn(*p1)), (*p0, zn(*p0)), nn)
    # plinths: floors and terraces that stand above the ground are closed down to it; the lower storey's is stone
    below: list = []
    for lv in order:
        contact = lv.footprint.difference(unary_union(below)) if below else lv.footprint
        # A floor that hangs over an outdoor place of a lower level stands on columns there, not on the ground: no plinth under it.
        # (The owner saw walls in the lounge's porch in the closed view, 2026-12-07: the main floor's plinth was drawn from the ground
        # up to the living room's underside round the part of the porch that lies under it, where the plan has two columns and a beam.)
        under = [t.geom for o in levels.values() if o.z < lv.z - 2.0 for t in o.terraces if t.kind in WALKABLE]
        if under:
            contact = contact.difference(unary_union(under).buffer(0.01))
        below.append(lv.footprint)
        others = unary_union([o.footprint for o in levels.values() if o is not lv])
        for g in E.polys(contact):
            b.wall((f"base-{lv.key}", *((STONE, "stone") if lv is order[0] else (CONCRETE, "concrete"))), free_edges(g, others), g,
                   lambda u, v, z=lv.z: min(zn(u, v), z) - 0.3, lv.z - 0.3)

    # ------------------------------------------------ garden and site walls, foundations, columns
    # Derived site walls: piece by piece up to the higher ground beside them, so a wall beside a flight follows its steps (stmt-059).
    # Where a wall of the structure list stands (W1 to W4, the garden walls), that wall is drawn, with its own top.
    for w in swalls:
        cs = list(w.geom.coords)
        for (ua, va), (ub, vb) in zip(cs, cs[1:]):
            d = math.hypot(ub - ua, vb - va)
            if d < 1e-6:
                continue
            n = ((vb - va) / d, -(ub - ua) / d)
            m = max(1, round(d / 0.32))
            for i in range(m):
                p0 = (ua + (ub - ua) * i / m, va + (vb - va) * i / m)
                p1 = (ua + (ub - ua) * (i + 1) / m, va + (vb - va) * (i + 1) / m)
                mid = Point((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                if any(e.geom.distance(mid) < e.t / 2 + 0.19 for e in site_els):
                    continue  # the listed wall stands here
                zs = [gm.finished(mid.x + n[0] * s, mid.y + n[1] * s) for s in (0.07, -0.07)]
                if max(zs) - min(zs) < 0.1:
                    continue
                b.prism(("sitewall", STONE, "stone"), LineString([p0, p1]).buffer(0.12, cap_style=2), min(zs) - 0.5, max(zs) - 0.02)
        drawn.add(w.id)  # as itself, or as the listed wall that stands on its line
    for e in elements:
        if e.kind == "beam" or e.id.startswith("PW-"):
            continue  # beams and the pile walls in the ground: only in "what stands on what"
        g = solid(e)
        if e.id.startswith("LIFT-OVR"):
            b.prism((f"shell-{order[-1].key}", CONCRETE), g, e.z_bot, e.z_top, edges=(f"shell-{order[-1].key}", soft))
            drawn.add(e.id)
            continue
        if e.storey == "site":  # walls a visitor sees: the road stair, the court, the garden
            b.prism(("sitewall", *((STONE, "stone") if e.kind == "retaining" else (CONCRETE, "concrete"))), site_wall_solid(e) if e in site_els else g,
                    e.z_bot, e.z_top)
            drawn.add(e.id)
            continue
        if e.z_bot < z_low - 0.01:  # foundations and garden walls below the lowest floor: under every view
            b.prism(("found", *((STONE, "stone") if e.kind == "retaining" else (CONCRETE, "concrete"))), g, e.z_bot, min(e.z_top, z_low))
            drawn.add(e.id)
        for lv in order:
            lo_, hi_ = max(e.z_bot, lv.z), min(e.z_top, tops[lv.key])
            if hi_ - lo_ < 0.05:
                continue
            inside_fp = lv.footprint.buffer(0.3).contains(g)
            if inside_fp and e.kind != "column":
                continue  # the plans draw this wall
            col = ((0.52, 0.53, 0.54), "concrete") if e.kind == "column" else (CONCRETE, "concrete")
            if not inside_fp:  # stands beside the storey: seen when the storey is closed
                b.prism((f"cols-{lv.key}", *col), g, lo_, hi_, edges=(f"cols-{lv.key}", soft))
                drawn.add(e.id)
            c = g.centroid
            on_hill = (not inside_fp) and min(gm.finished(c.x + du, c.y + dv) for du in (-0.35, 0, 0.35) for dv in (-0.35, 0, 0.35)) > lv.z + 0.5
            if lo_ < lv.z + WALL_CUT - 0.05 and not on_hill:  # cut with the walls when the storey is opened
                b.prism((f"colcut-{lv.key}", *col), g, lo_, min(hi_, lv.z + WALL_CUT), edges=(f"colcut-{lv.key}", soft),
                        top_key=(f"colcut-{lv.key}", (0.16, 0.22, 0.27)))
                drawn.add(e.id)

    # ------------------------------------------------ railings: only on the plans' guard lines (stmt-059)
    runs = _rail_runs(opt, gm, guards, elements)
    for r in runs:
        b.railing((r["group"], RAIL, "metal"), r["pts"])
    rails = {}
    for r in runs:
        rails.setdefault(r["key"], []).append(LineString([p[:2] for p in r["pts"]]))

    # ------------------------------------------------ digging and filling: only the field (stmt-066)
    def dig_key(u, v, r):
        d = zn(u, v) - r.level(u, v)
        if d > 0.05:
            return ("dig", _step(CUT_STEPS, d)[1], "earth")
        if d < -0.05:
            return ("dig", _step(FILL_STEPS, -d)[1], "ground")
        return ("dig", UNTOUCHED, "ground")

    b.drape(("dig", UNTOUCHED, "ground"), E.PARCEL.difference(gm.works.buffer(0.001)), zn)
    for lev, pts in contour_segments():
        if not gm.works.contains(Point((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)):
            b.line(("dig", (0.45, 0.38, 0.28, 0.45), 1.0), [(u, v, lev + 0.05) for u, v in pts])
    for r in gm.regions:
        b.drape(lambda u, v, r=r: dig_key(u, v, r), r.geom, r.level, cell=0.25)
        pr = prep(r.geom)
        for ringc in [r.geom.exterior, *r.geom.interiors]:
            cs = list(ringc.coords)
            for (ua, va), (ub, vb) in zip(cs, cs[1:]):
                d = math.hypot(ub - ua, vb - va)
                if d < 1e-6:
                    continue
                n = ((vb - va) / d, -(ub - ua) / d)
                if pr.contains(Point((ua + ub) / 2 + n[0] * 0.02, (va + vb) / 2 + n[1] * 0.02)):
                    n = (-n[0], -n[1])
                m = max(1, round(d / 0.25))
                for i in range(m):
                    p0 = (ua + (ub - ua) * i / m, va + (vb - va) * i / m)
                    p1 = (ua + (ub - ua) * (i + 1) / m, va + (vb - va) * (i + 1) / m)
                    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    out = (mid[0] + n[0] * 0.03, mid[1] + n[1] * 0.03)
                    other = gm.region_at(*out)
                    zi = r.level(mid[0] - n[0] * 0.03, mid[1] - n[1] * 0.03)
                    zo = other.level(*out) if other is not None else zn(*out)
                    if abs(zi - zo) < 0.03 or (other is not None and zi > zo):
                        continue  # level, or the lower region draws this face
                    lo_, hi_, z_nat = min(zi, zo), max(zi, zo), zn(*mid)
                    for z0, z1, col in ((lo_, min(hi_, z_nat), None), (max(lo_, z_nat), hi_, "fill")):
                        if z1 - z0 < 0.02:
                            continue
                        c3 = _step(FILL_STEPS, z1 - z_nat)[1] if col else _step(CUT_STEPS, z_nat - z0)[1]
                        b.quad(("dig", tuple(x * 0.84 for x in c3), "earth"), (*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1), (n[0], n[1], 0))
    for g in outline:
        b.line(("dig", (0.08, 0.10, 0.13, 0.95), 2.0), [(u, v, gm.finished(u, v) + 0.07) for u, v in densify(list(g.coords), 0.25)])
    ew = E.earthworks(gm)
    rows = {(r["zone"], r["area_m2"]): r for r in ew["rows"]}
    stair_names = {"rs": "Road stair landing", "cs": "Court stair landing", "gs": "Garden stair landing", "ps": "Porch steps",
                   "walk": "Path at the foot of the court stair", "bed": "Planting bed"}
    for r in gm.regions:
        if r.kind == "stair":
            continue
        zone = (f"{r.name.title()} dig (formation {r.z:.2f})" if r.kind == "pit" else
                f"{r.name.title()} crawl void (dug to {r.z:.2f})" if r.kind == "void" else f"{r.name.title()} (finished {r.z:.2f})")
        row = rows.get((zone, round(r.geom.area, 1)))
        if row is None:
            continue
        if r.kind in ("pit", "void"):
            lv = min(order, key=lambda x: abs(x.z - E.FORMATION - r.z))
            inside_rooms = sorted((x for x in lv.rooms if x.name and x.geom.intersection(r.geom).area > 0.6 * x.geom.area), key=lambda x: -x.geom.area)
            name = _plain(lv.title) + (" (crawl space)" if r.kind == "void" else "")
            if r.geom.area < 0.5 * lv.footprint.area and inside_rooms:
                name += ": " + ", ".join(_plain(x.name).lower() for x in inside_rooms[:2]) + (" and more" if len(inside_rooms) > 2 else "")
        else:
            src = max((t for lv in levels.values() for t in lv.terraces if t.geom.intersects(r.geom) and t.kind == r.kind),
                      key=lambda t: t.geom.intersection(r.geom).area, default=None)
            name = _plain(r.name) if r.name else next((nm for pre, nm in stair_names.items() if src is not None and src.id.startswith(pre)), "Platform")
        u0, v0, u1, v1 = r.geom.bounds
        pts = [(u0 + 0.25 * i + 0.12, v0 + 0.25 * j + 0.12) for i in range(int((u1 - u0) / 0.25) + 1) for j in range(int((v1 - v0) / 0.25) + 1)]
        pts = [p for p in pts if r.geom.contains(Point(p))] or [r.geom.representative_point().coords[0]]
        if row["cut_m3"] >= 1.0:
            p = max(pts, key=lambda q: zn(*q) - r.level(*q))
            b.label("dig", f"{name}: dug out", p[0], p[1], zn(*p) + 0.9, f"{row['cut_m3']:.0f} m³ · up to {row['max_cut_m']:.1f} m deep", "dig", rank=row["cut_m3"])
        if row["fill_m3"] >= 1.0:
            p = min(pts, key=lambda q: zn(*q) - r.level(*q))
            b.label("dig", f"{name}: filled up", p[0], p[1], r.level(*p) + 0.9, f"{row['fill_m3']:.0f} m³ · up to {row['max_fill_m']:.1f} m high", "fill",
                    rank=row["fill_m3"])

    # ------------------------------------------------ people, stair and lift (C14)
    def figure(group, u, v, z, h=1.72, kk=0, face=0.0):
        """A standing person: shoes, legs, hips, body, shoulders, arms, neck, head. face in degrees, 0 = looking south."""
        s = h / 1.72

        def ell(cu, cv, ru, rv):
            g = scale(Point(cu, cv).buffer(1.0, quad_segs=4), ru, rv, origin=(cu, cv))
            return rotate(g, face, origin=(u, v)) if face else g

        shirt, legs, skin = SHIRT[kk % len(SHIRT)], TROUSERS[kk % len(TROUSERS)], SKIN[kk % len(SKIN)]
        for side in (-1, 1):
            b.prism((group, (0.14, 0.13, 0.13), "cloth"), ell(u + side * 0.095 * s, v + 0.03 * s, 0.07 * s, 0.125 * s), z, z + 0.05 * h)
            b.prism((group, legs, "cloth"), ell(u + side * 0.095 * s, v, 0.072 * s, 0.082 * s), z + 0.04 * h, z + 0.47 * h)
            b.prism((group, shirt, "cloth"), ell(u + side * 0.235 * s, v, 0.048 * s, 0.056 * s), z + 0.45 * h, z + 0.80 * h)
            b.prism((group, skin, "skin"), ell(u + side * 0.235 * s, v, 0.040 * s, 0.048 * s), z + 0.41 * h, z + 0.45 * h)
        b.prism((group, legs, "cloth"), ell(u, v, 0.172 * s, 0.102 * s), z + 0.45 * h, z + 0.53 * h)
        b.prism((group, shirt, "cloth"), ell(u, v, 0.176 * s, 0.108 * s), z + 0.52 * h, z + 0.74 * h)
        b.prism((group, shirt, "cloth"), ell(u, v, 0.205 * s, 0.112 * s), z + 0.72 * h, z + 0.815 * h)
        b.prism((group, skin, "skin"), ell(u, v, 0.05 * s, 0.05 * s), z + 0.81 * h, z + 0.87 * h)
        b.blob((group, skin, "skin"), u, v, z + 0.925 * h, 0.066 * h, 1.12, rings=6, seg=12)
        b.blob((group, (0.22, 0.17, 0.13) if kk % 3 else (0.42, 0.30, 0.20), "skin"), u, v, z + 0.948 * h, 0.069 * h, 0.9, rings=6, seg=12)

    st = D.indoor_stair() if hasattr(D, "indoor_stair") else None
    well = None
    if st:
        su0, sv0, su1, sv1 = st["box"]
        s_fn, s_fs = sv0 + st["rest"], sv1 - st["rest"]
        well = box(su0 + 0.125, sv0 + 0.125, su1 - 0.125, s_fs)  # the hole in a floor for the flights going down
        flights = {f["id"]: f for f in st["flights"]}
        landings = {ld["id"]: ld for ld in st["landings"]}
    sedge = (0.22, 0.24, 0.27, 0.6)

    def rail_between(group, a, c, h=0.95):
        """A railing from a to c (u, v, z of the floor or the step line), h high."""
        L = math.dist(a[:2], c[:2])
        n = max(1, math.ceil(L / 0.11))
        b.railing((group, RAIL, "metal"), [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n, a[2] + (c[2] - a[2]) * i / n,
                                            a[2] + (c[2] - a[2]) * i / n + h) for i in range(n + 1)])

    def draw_flight(group, f, z_cut=None):
        """One flight as solid steps with a stepped soffit; an open railing on its open (well) side. Cut at z_cut if given.

        The first steps of the lowest flight are wider than its lane (f["wide"], C15): the railing starts above them."""
        d = 1 if f["v_to"] > f["v_from"] else -1
        lo_, hi_ = f["u"]
        lo_, hi_ = (lo_ + 0.125, hi_) if f["lane"] == "west" else (lo_, hi_ - 0.125)  # the wall takes half its thickness
        ur = hi_ if f["lane"] == "west" else lo_  # the side on the open well
        wide = f.get("wide")
        last = None
        for i in range(1, f["risers"]):
            top = f["z_from"] + i * f["rise"]
            if z_cut is not None and top > z_cut + 1e-6:
                break
            va, vb = f["v_from"] + d * (i - 1) * f["going"], f["v_from"] + d * i * f["going"]
            a_, c_ = (wide[1], wide[2]) if (wide and i <= wide[0]) else (lo_, hi_)
            b.prism((group, STAIR_BODY), box(a_, min(va, vb), c_, max(va, vb)), top - f["rise"] - 0.16, top, edges=(group, sedge),
                    bottom=True, top_key=(group, TREAD, "timber"))
            last = (vb, top)
        if last is None:
            return
        n0 = wide[0] if wide else 0
        v_end, z_end = (f["v_to"], f["z_to"]) if z_cut is None else last
        a = (ur, f["v_from"] + d * n0 * f["going"], f["z_from"] + n0 * f["rise"])
        if abs(v_end - a[1]) > 0.2:
            rail_between(group, a, (ur, v_end, z_end))
        if z_cut is not None:  # the break line of a plan: this flight goes on up
            n = 6
            zig = [(lo_ + (hi_ - lo_) * i / n, v_end + (0.09 if i % 2 else -0.09) * d, z_end + 0.03) for i in range(n + 1)]
            b.line((group, (0.70, 0.22, 0.12, 1.0), 2.0), zig)
            b.line((group, (0.70, 0.22, 0.12, 1.0), 2.0), [(p[0], p[1] + 0.05 * d, p[2]) for p in zig])
            b.sides((group, (0.70, 0.36, 0.26)), box(lo_, min(v_end, v_end + 0.02 * d), hi_, max(v_end, v_end + 0.02 * d)), z_end - f["rise"] - 0.16, z_end)

    def draw_landing(group, ld):
        lo_, hi_ = ld["u"]
        v_a, v_b = ld["v"]
        g = box(lo_ + (0.125 if abs(lo_ - su0) < 0.01 else 0), v_a + (0.125 if abs(v_a - sv0) < 0.01 else 0),
                hi_ - (0.125 if abs(hi_ - su1) < 0.01 else 0), v_b)
        b.prism((group, STAIR_BODY), g, ld["z"] - 0.2, ld["z"], edges=(group, sedge), bottom=True, top_key=(group, TREAD, "timber"))

    def draw_alcove(group, lv, z_cut=None):
        """The alcove under the upper flight of a floor's stair (C15), with what the plan draws in it (fix-round audit F-09: the model
        left out everything inside the stair's outline): its floor, level with the second wide step; the bench along the wall
        (design.ALCOVE_BENCH); the block of low cupboards behind it (design.ALCOVE_CUPBOARDS), on a plinth at the alcove's height."""
        ld = landings.get(f"alcove-{lv.key}")
        if ld is None:
            return
        z = ld["z"]
        b.prism((group, STAIR_BODY), box(ld["u"][0], ld["v"][0], ld["u"][1], ld["v"][1]), lv.z + 0.02, z, edges=(group, sedge),
                top_key=(group, TREAD, "timber"))
        bench = getattr(D, "ALCOVE_BENCH", None)
        if bench:
            b.prism((group, WOOD_DARK), box(*bench), z, z + 0.45, edges=(group, sedge), top_key=(group, WOOD, "timber"))
        cup = getattr(D, "ALCOVE_CUPBOARDS", None)
        if cup:
            top = z + getattr(D, "ALCOVE_CUPBOARD_H", 1.2)
            top = min(top, z_cut) if z_cut is not None else top
            b.prism((group, STAIR_BODY), box(*cup), lv.z + 0.02, z, edges=(group, sedge))
            b.prism((group, FURN["bench"][0]), box(*cup), z, top, edges=(group, sedge), top_key=(group, (0.93, 0.92, 0.89)))
            # the doors face the alcove: a line down the middle of the front
            cu = (cup[0] + cup[2]) / 2
            b.line((group, sedge), [(cu, cup[3] + 0.005, z + 0.05), (cu, cup[3] + 0.005, top - 0.05)])

    def rests(kb):
        """The half-landing above floor kb, with its deeper east lane if the flight below arrives further south (C15)."""
        return [ld for kid, ld in landings.items() if kid == f"rest-{kb}" or kid.startswith(f"rest-{kb}-")]

    def lift_car(group, z, k0=0, walls=0.0, face=0.0):
        """The car floor and the people standing in it; `walls` > 0 draws see-through car walls of that height."""
        if not hasattr(D, "lift_car_rect"):
            return None
        c0, d0, c1, d1 = D.lift_car_rect()
        b.prism((group, STEEL, "metal"), box(c0, d0, c1, d1), z + 0.02, z + 0.07, edges=(group, sedge))
        if walls:
            ringc = box(c0, d0, c1, d1).exterior.buffer(0.02, cap_style=2, join_style=2)
            b.prism((group, (0.70, 0.78, 0.84, 0.16), "glass"), ringc, z + 0.07, z + walls)
            for zz in (z + 0.07, z + walls):
                b.line((group, (*RAIL, 0.95)), [(c0, d0, zz), (c1, d0, zz), (c1, d1, zz), (c0, d1, zz), (c0, d0, zz)])
            for pu, pv in ((c0, d0), (c1, d0), (c1, d1), (c0, d1)):
                b.line((group, (*RAIL, 0.95)), [(pu, pv, z + 0.07), (pu, pv, z + walls)])
        cu, cv = (c0 + c1) / 2, (d0 + d1) / 2
        for i, (du, dv) in enumerate(getattr(D, "LIFT_PEOPLE", [])):
            figure(group, cu + du, cv + dv, z + 0.07, 1.72 if i % 2 == 0 else 1.64, k0 + i, face)
        return c0, d0, c1, d1

    # ------------------------------------------------ the house, floor by floor
    def opening_frame(sk, p0, p1, z0, z1, n, sill):
        """A light frame round a window or a glazed door on the outside face, mullions in wide glass, and a stone sill under a window."""
        L = math.dist(p0, p1)
        t = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
        q0, q1 = (p0[0] + n[0] * 0.03, p0[1] + n[1] * 0.03), (p1[0] + n[0] * 0.03, p1[1] + n[1] * 0.03)

        def piece(s0, s1):
            return LineString([(q0[0] + t[0] * s0, q0[1] + t[1] * s0), (q0[0] + t[0] * s1, q0[1] + t[1] * s1)]).buffer(0.04, cap_style=2)

        key = (sk, FRAME, "metal")
        b.prism(key, piece(0, L), z1 - 0.06, z1, bottom=True)
        b.prism(key, piece(0, L), z0, z0 + 0.06)
        for s0 in [0.0, L - 0.06] + [L * i / m - 0.025 for m in [max(1, round(L / 1.25))] for i in range(1, m)]:
            b.prism(key, piece(s0, s0 + (0.06 if s0 in (0.0, L - 0.06) else 0.05)), z0 + 0.06, z1 - 0.06)
        if sill:
            b.prism((sk, SILL, "stone"), LineString([(q0[0] - t[0] * 0.06 + n[0] * 0.03, q0[1] - t[1] * 0.06 + n[1] * 0.03),
                                                     (q1[0] + t[0] * 0.06 + n[0] * 0.03, q1[1] + t[1] * 0.06 + n[1] * 0.03)]).buffer(0.07, cap_style=2),
                    z0 - 0.05, z0, bottom=True)

    def closed(sk, lv, hole=None, named=True):
        """A storey as a closed volume with its roof slab, glazing and doors. `hole` opens the stair well in its roof."""
        key, h, fp = lv.key, STOREY[lv.key], lv.footprint
        shell = fp.buffer(E.EXT_OUT, join_style=2)  # walls grow outward: the house is seen at its outer face
        roof = fp.buffer(E.EXT_OUT + 0.05, join_style=2)
        if hole is not None:
            shell, roof = shell.difference(hole), roof.difference(hole)
            b.flat((sk, ROOM["stair"], "timber"), hole, lv.z + 0.02)
        b.prism((sk, SHELL[key], "plaster"), shell, lv.z - 0.3, lv.z + h, edges=(sk, edge))
        b.prism((sk, (0.42, 0.45, 0.47), "concrete"), roof, lv.z + h, lv.z + h + 0.3, edges=(sk, edge), bottom=True)
        if named:
            # name each floor on its south-east corner, the one every downhill view shows
            cu, cv = max(fp.exterior.coords, key=lambda c: (round(c[0] + c[1], 2), c[0]))
            b.label(sk, lv.title.replace(" + GARDEN", ""), cu, cv, lv.z + h * 0.55, f"floor at {lv.z:.2f} m", "lvl")
        # glazing and doors on the outside
        pfp = prep(fp)
        opens = ([("win", w.u0, w.v0, w.u1, w.v1, (w.sill, w.head if w.head is not None else max(2.2, w.sill + 0.6))) for w in lv.windows] +
                 [(d.kind, d.u - (d.w / 2 if d.axis == "u" else 0), d.v - (d.w / 2 if d.axis == "v" else 0),
                   d.u + (d.w / 2 if d.axis == "u" else 0), d.v + (d.w / 2 if d.axis == "v" else 0), None)
                  for d in lv.doors if "ext" in (d.a, d.b)])
        gaps = []
        for kind, u0, v0, u1, v1, wz in opens:
            along_u = abs(v1 - v0) < 1e-6
            n = (0, 1) if along_u else (1, 0)
            m = ((u0 + u1) / 2, (v0 + v1) / 2)
            if pfp.contains(Point(m[0] + n[0] * 0.3, m[1] + n[1] * 0.3)):
                n = (-n[0], -n[1])
            zb, zt, col = {"win": (0.9, 2.2, GLASS), "slide": (0.05, 2.3, GLASS), "glass": (0.05, 2.3, GLASS),
                           "door": (0.0, 2.2, (0.45, 0.33, 0.24)), "shutter": (0.0, 2.5, (0.36, 0.38, 0.40))}.get(kind, (0.0, 2.2, (0.45, 0.33, 0.24)))
            if wz is not None:  # C13: each window at its own sill and head
                zb, zt = wz
            zb = max(zb, -0.25)
            if zb < 0.8:
                gaps.append(box(min(u0, u1) - 0.02, min(v0, v1) - 0.02, max(u0, u1) + 0.02, max(v0, v1) + 0.02).buffer(0.5, cap_style=3, join_style=2))
            o = E.EXT_OUT + 0.02
            p0, p1 = (u0 + n[0] * o, v0 + n[1] * o), (u1 + n[0] * o, v1 + n[1] * o)
            a, c = (*p0, lv.z + zb), (*p1, lv.z + zb)
            e, f = (*p1, lv.z + zt), (*p0, lv.z + zt)
            fk = (sk, col, "window" if col == GLASS else ("metal" if kind == "shutter" else "timber"))
            b.quad(fk, a, c, e, f, (n[0], n[1], 0))
            if col == GLASS:
                opening_frame(sk, p0, p1, lv.z + zb, lv.z + zt, n, sill=kind == "win" and zb > 0.3)
            else:
                b.line((sk, edge), [a, c, e, f, a])
                if kind == "shutter":  # the slats of a roller shutter
                    for i in range(1, 10):
                        zz = lv.z + zb + (zt - zb) * i / 10
                        b.line((sk, (0.2, 0.2, 0.2, 0.35)), [(*p0, zz), (*p1, zz)])
        if lv is order[0]:  # a stone base on the lower storey's outer walls, left open at the doors and the low windows
            band = shell.buffer(0.03, join_style=2).difference(shell)
            if gaps:
                band = band.difference(unary_union(gaps))
            b.prism((sk, STONE, "stone"), band, lv.z - 0.3, lv.z + 0.8)

    def furniture_pieces(f, room, kk):
        """A plan shape as boxes with real heights: [(polygon, z0, z1, body colour, top colour or None)]."""
        g = f.geom
        x0, y0, x1, y1 = g.bounds
        w, ln = sorted((x1 - x0, y1 - y0))
        rect = g.area > 0.97 * (x1 - x0) * (y1 - y0)
        circle = not rect and abs(x1 - x0 - (y1 - y0)) < 0.02 and g.area > 0.70 * (x1 - x0) * (y1 - y0)
        rk = room.kind if room is not None else ""
        if f.style == "car":
            return [(g.buffer(-0.02), 0.18, 0.95, (*FURN["car"][0], "metal"), None)]
        if f.style == "mat":
            return [(g, 0.0, 0.03, FURN["mat"][0], None)]
        if f.style == "bench":
            tall = "LARDER" in (f.text or "") or rk == "sleep" or (room is not None and "DRESS" in room.name)
            if tall:  # wardrobes and larder cupboards: full height, cut with the walls
                return [(g, 0.0, WALL_CUT, (0.86, 0.80, 0.70), (0.52, 0.44, 0.34))]
            return [(g, 0.0, 0.9, FURN["bench"][0], (0.93, 0.92, 0.89) if rk in ("kitchen", "day", "service", "garage") else None)]
        if circle:
            r = (x1 - x0) / 2
            if r >= 0.3:  # a round table
                return [(Point(g.centroid).buffer(0.06), 0.0, 0.70, WOOD_DARK, None), (g, 0.70, 0.74, WOOD, None)]
            return [(g, 0.0, 0.62 if rk == "kitchen" else 0.46, WOOD_DARK, FABRIC)]
        if not rect:  # an L-shaped sofa: a seat, and backs along the two outer sides
            out = [(g, 0.0, 0.42, FABRIC, None)]
            for side in (box(x0, y0, x1, y0 + 0.22), box(x0, y1 - 0.22, x1, y1), box(x0, y0, x0 + 0.22, y1), box(x1 - 0.22, y0, x1, y1)):
                if g.contains(side.buffer(-0.01)):
                    out.append((side, 0.42, 0.82, (0.50, 0.58, 0.62), None))
            return out
        if 1.95 <= ln <= 2.1 and 0.85 <= w <= 1.85:  # a bed: base, mattress, blanket
            return [(g, 0.0, 0.28, WOOD_DARK, None), (g.buffer(-0.03), 0.28, 0.50, LINEN, BLANKET[kk % len(BLANKET)])]
        if ln <= 0.52:  # a dining chair: seat and back
            return [(g, 0.0, 0.45, WOOD_DARK, FABRIC)]
        if abs(ln - w) < 0.03 and 0.55 <= ln <= 0.9:  # an armchair
            return [(g, 0.0, 0.42, FABRIC, None), (box(x0, y0, x1, y0 + 0.18), 0.42, 0.80, (0.50, 0.58, 0.62), None)]
        if w >= 0.5:  # a table or a desk: a top on four legs
            out = [(g, 0.70, 0.75, WOOD, None)]
            for lu, lv_ in ((x0 + 0.06, y0 + 0.06), (x1 - 0.12, y0 + 0.06), (x0 + 0.06, y1 - 0.12), (x1 - 0.12, y1 - 0.12)):
                out.append((box(lu, lv_, lu + 0.06, lv_ + 0.06), 0.0, 0.70, WOOD_DARK, None))
            return out
        return [(g, 0.0, 0.45, FURN["furn"][0], None)]

    def free_spot(lv, room, margin=0.5):
        """A place to stand in a room, clear of the furniture and the walls."""
        obst = unary_union([f.geom.buffer(0.3) for f in lv.furniture if f.geom.geom_type == "Polygon" and f.style in FURN] or [Polygon()])
        parts = E.polys(room.geom.buffer(-margin).difference(obst))
        if not parts:
            return None
        g = max(parts, key=lambda x: x.area).buffer(-0.15)
        if g.is_empty:
            return None
        p = g.centroid if g.contains(g.centroid) else g.representative_point()
        return p.x, p.y

    und = getattr(D, "UNDUG", None)
    plaster = (0.95, 0.94, 0.91)
    for lv in order:
        key = lv.key
        fp = lv.footprint
        sk, pk, wk, tk = f"shell-{key}", f"plan-{key}", f"wallcut-{key}", f"terr-{key}"
        hole = well if (well is not None and key in below_of) else None  # this floor's opening for the flights going down
        closed(sk, lv)
        if well is not None and key in above_of:  # the same storey with the stair well open in its roof: under an opened floor
            closed(f"shellw-{key}", lv, hole=well, named=False)
        # open plan: floors, cut walls, furniture, names
        for r in lv.rooms:
            if r.kind == "merge":
                continue
            geom = r.geom.difference(hole) if (hole is not None and r.kind == "stair") else r.geom
            b.flat((pk, FLOOR.get(r.kind, FLOOR["hall"]), FLOOR_MAT.get(r.kind, "timber")), geom, lv.z + 0.02)
            p = r.label_at or (r.geom.representative_point().x, r.geom.representative_point().y)
            if r.kind == "stair":
                if st:
                    bits = ([f"↑ {above_of[key].title.split(' + ')[0].lower()}"] if key in above_of else []) + \
                           ([f"↓ {below_of[key].title.split(' + ')[0].lower()}"] if key in below_of else [])
                    b.label(pk, "Stair", su0 + 0.4, (s_fn + s_fs) / 2, lv.z + WALL_CUT + 0.9, " · ".join(bits), "room")
            elif r.kind == "lift":
                n = len(getattr(D, "LIFT_PEOPLE", []))
                b.label(pk, "Lift", r.geom.bounds[2] - 0.2, r.geom.bounds[1] + 0.3, lv.z + 2.5, f"{n} people drawn" if n else "", "room")
            elif r.name:
                w, d, a = E.room_dims(r)
                b.label(pk, r.name.title(), p[0], p[1], lv.z + WALL_CUT + 0.25, f"{a:.0f} m²" if a > 2.5 and not r.small else "",
                        "room" if not r.small else "room small")
        plate = fp.buffer(0.15, join_style=2)
        b.prism((pk, (0.93, 0.92, 0.89), "concrete"), plate.difference(hole) if hole is not None else plate, lv.z - 0.3, lv.z + 0.01, edges=(pk, edge))
        b.prism((wk, plaster, "plaster"), E.walls(lv), lv.z, lv.z + WALL_CUT, top_key=(wk, (0.16, 0.22, 0.27)))
        # windows: the wall under the sill, and the glass up to the cut; glazed doors as glass
        solid_walls = E.walls(lv, cuts=False)
        for w in lv.windows:
            part = E.win_cut(w).intersection(solid_walls)
            if part.is_empty:
                continue
            sill = min(max(w.sill, 0.0), WALL_CUT)
            if sill > 0.02:
                b.prism((wk, plaster, "plaster"), part, lv.z, lv.z + sill, top_key=(wk, SILL if sill < WALL_CUT else GLASS))
            if sill < WALL_CUT - 0.02:
                thin = (box(w.u0, w.v0 - 0.03, w.u1, w.v0 + 0.03) if abs(w.v1 - w.v0) < 1e-6 else box(w.u0 - 0.03, w.v0, w.u0 + 0.03, w.v1))
                b.prism((wk, GLASS_CLEAR, "glass"), thin, lv.z + sill, lv.z + WALL_CUT)
                cs = list(thin.exterior.coords)
                b.line((wk, (0.2, 0.3, 0.36, 0.9)), [(u, v, lv.z + WALL_CUT) for u, v in cs])
        for d in lv.doors:
            if d.kind not in ("slide", "glass", "screen") or (d.kind == "slide" and "ext" not in (d.a, d.b)):
                continue
            thin = box(d.u - d.w / 2, d.v - 0.025, d.u + d.w / 2, d.v + 0.025) if d.axis == "u" else box(d.u - 0.025, d.v - d.w / 2, d.u + 0.025, d.v + d.w / 2)
            b.prism((wk, GLASS_CLEAR, "glass"), thin, lv.z + 0.02, lv.z + WALL_CUT)
            b.line((wk, (0.2, 0.3, 0.36, 0.9)), [(u, v, lv.z + WALL_CUT) for u, v in thin.exterior.coords])
        if lv is order[0]:
            # the same walls at their full height, for the standing view of the stair's foot: doors 2.1 m high, windows at their sills
            wf, h = f"wallfull-{key}", STOREY[key]
            b.prism((wf, plaster, "plaster"), E.walls(lv), lv.z, lv.z + h, top_key=(wf, (0.16, 0.22, 0.27)))
            for d in lv.doors:
                part = E.door_cut(d).intersection(solid_walls)
                if not part.is_empty:
                    b.prism((wf, plaster, "plaster"), part, lv.z + (2.3 if d.kind in ("slide", "glass") else 2.1), lv.z + h, bottom=True)
                if d.kind in ("slide", "glass", "screen") and not (d.kind == "slide" and "ext" not in (d.a, d.b)):
                    thin = box(d.u - d.w / 2, d.v - 0.02, d.u + d.w / 2, d.v + 0.02) if d.axis == "u" else box(d.u - 0.02, d.v - d.w / 2, d.u + 0.02, d.v + d.w / 2)
                    b.prism((wf, GLASS_CLEAR, "glass"), thin, lv.z + 0.02, lv.z + 2.3)
            for w in lv.windows:
                part = E.win_cut(w).intersection(solid_walls)
                if part.is_empty:
                    continue
                sill, head = max(w.sill, 0.0), (w.head if w.head is not None else max(2.2, w.sill + 0.6))
                if sill > 0.02:
                    b.prism((wf, plaster, "plaster"), part, lv.z, lv.z + sill, top_key=(wf, SILL))
                if head < h - 0.02:
                    b.prism((wf, plaster, "plaster"), part, lv.z + head, lv.z + h, bottom=True)
                thin = (box(w.u0, w.v0 - 0.02, w.u1, w.v0 + 0.02) if abs(w.v1 - w.v0) < 1e-6 else box(w.u0 - 0.02, w.v0, w.u0 + 0.02, w.v1))
                b.prism((wf, GLASS_CLEAR, "glass"), thin, lv.z + sill, lv.z + min(head, h))
        cores = unary_union([r.geom for r in lv.rooms if r.kind in ("stair", "lift")])
        outdoor = unary_union([t.geom for t in lv.terraces] or [Polygon()])

        def room_at(p, lv=lv):
            return next((r for r in lv.rooms if r.geom.contains(p)), None)

        fedge = (0.3, 0.33, 0.36, 0.45)
        shapes = [f for f in lv.furniture if f.style in FURN and f.geom.geom_type == "Polygon" and f.geom.area >= 0.02
                  and not cores.contains(f.geom.centroid)]
        hosts = []  # (shape, top height): what a fixture can stand on
        for kk, f in enumerate(shapes):
            if f.style == "fixture":
                continue
            c = f.geom.centroid
            grp = tk if (outdoor.contains(c) and not fp.contains(c)) else pk
            pieces = furniture_pieces(f, room_at(c), kk)
            for g, z0, z1, col, top in pieces:
                body = (grp, col[:3], col[3]) if (len(col) == 4 and isinstance(col[3], str)) else (grp, col)
                b.prism(body, g, lv.z + 0.02 + z0, lv.z + 0.02 + z1, edges=(grp, fedge), bottom=z0 > 0.05,
                        top_key=(grp, top) if top else None)
            hosts.append((f, max(p[2] for p in pieces)))
        for f in shapes:
            if f.style != "fixture":
                continue
            c = f.geom.centroid
            grp = tk if (outdoor.contains(c) and not fp.contains(c)) else pk
            room = room_at(c)
            rk = room.kind if room is not None else ""
            x0, y0, x1, y1 = f.geom.bounds
            w, ln = sorted((x1 - x0, y1 - y0))
            host = next(((s, t) for s, t in hosts if s.geom.buffer(0.03).contains(c)), None)
            on_fixture = next((s for s in shapes if s is not f and s.style == "fixture" and s.geom.area > f.geom.area * 1.3
                               and s.geom.buffer(0.02).contains(c)), None)
            if f.text == "F":  # the fridge: full height, cut with the walls
                z0, z1, col = 0.0, WALL_CUT, (0.95, 0.96, 0.97)
            elif host and host[0].style == "car":  # the cabin
                z0, z1, col = host[1], host[1] + 0.48, (0.17, 0.21, 0.26, "metal")
            elif host and 1.95 <= max(host[0].geom.bounds[2] - host[0].geom.bounds[0], host[0].geom.bounds[3] - host[0].geom.bounds[1]) <= 2.1 \
                    and host[0].style == "furn":  # a pillow
                z0, z1, col = host[1], host[1] + 0.10, LINEN
            elif host:  # sink, hob rings
                z0, z1, col = host[1], host[1] + 0.02, (0.62, 0.66, 0.70)
            elif on_fixture is not None:  # the bowl of a basin
                continue
            elif "TANK" in (f.text or "") or f.text in ("B", "MVHR", "CYL", "W", "D"):
                z0, z1, col = 0.0, 0.9 if f.text in ("W", "D") else WALL_CUT, (0.86, 0.89, 0.91)
            elif rk == "wet" and f.geom.area > 0.7:  # a shower tray
                z0, z1, col = 0.0, 0.03, (0.84, 0.91, 0.94)
            elif rk == "wet" and f.geom.area < 0.86 * (x1 - x0) * (y1 - y0):  # the bowl of a WC
                z0, z1, col = 0.0, 0.40, (0.97, 0.97, 0.96)
            elif rk == "wet" and 0.38 <= w and ln <= 0.62:  # a basin
                z0, z1, col = 0.0, 0.85, (0.97, 0.97, 0.96)
            elif rk == "wet" and w < 0.3:  # a cistern
                z0, z1, col = 0.0, 0.80, (0.97, 0.97, 0.96)
            else:
                z0, z1, col = 0.0, 0.40, FURN["fixture"][0]
            fkey = (grp, col[:3], col[3]) if (len(col) == 4 and isinstance(col[3], str)) else (grp, col)
            b.prism(fkey, f.geom, lv.z + 0.02 + z0, lv.z + 0.02 + z1, edges=(grp, fedge), bottom=z0 > 0.05)
        # people for scale in the day rooms
        for kk, r in enumerate(r for r in lv.rooms if r.kind in ("kitchen", "day")):
            spot = free_spot(lv, r)
            if spot:
                figure(pk, spot[0], spot[1], lv.z + 0.02, 1.72 if kk % 2 == 0 else 1.62, kk + 1, face=35.0 * kk)
                if r.geom.area > 30:
                    spot2 = free_spot(lv, r, margin=1.1)
                    if spot2 and math.dist(spot, spot2) > 0.8:
                        figure(pk, spot2[0], spot2[1], lv.z + 0.02, 1.18, kk + 3, face=-60.0)
        # the lift car with the people in it
        if any(r.kind == "lift" for r in lv.rooms):
            lift_car(pk, lv.z, k0=order.index(lv))
        # the stair: the flight going up, cut with the walls; the flights going down, whole (stmt-056)
        if st:
            if key in above_of:
                draw_flight(f"st-{key}-up", flights[f"{key}-up-1"], z_cut=lv.z + WALL_CUT)
                draw_alcove(f"st-{key}-up", lv, z_cut=lv.z + WALL_CUT)
                if lv is order[0]:  # both flights whole, for the standing view
                    draw_alcove(f"st-{key}-full", lv)
                    draw_flight(f"st-{key}-full", flights[f"{key}-up-1"])
                    draw_flight(f"st-{key}-full", flights[f"{key}-up-2"])
                    for ld in rests(key):
                        draw_landing(f"st-{key}-full", ld)
            if key in below_of:
                kb = below_of[key].key
                draw_flight(f"st-{key}-dn", flights[f"{kb}-up-1"])
                draw_flight(f"st-{key}-dn", flights[f"{kb}-up-2"])
                for ld in rests(kb):
                    draw_landing(f"st-{key}-dn", ld)
            if key not in above_of:  # top floor: a railing where the east lane is open to the flight below
                east = next(f for f in st["flights"] if f["lane"] == "east")["u"]
                rail_between(f"st-{key}-dn", (east[0], s_fs, lv.z + 0.02), (east[1] - 0.125, s_fs, lv.z + 0.02), 1.05)
        # the hill left as it is under the storey above (C12-C13: nothing is dug there): solid earth, not an empty floor
        if und is not None and key in above_of and not und.intersection(E.PARCEL).is_empty and not fp.intersects(und.buffer(-0.2)):
            up = above_of[key]
            if up.footprint.intersects(und.buffer(-0.2)) and min(zn(*und.centroid.coords[0]), up.z) > lv.z:
                dom = und.intersection(E.PARCEL)

                def crest(u, v, zc=up.z - E.FORMATION):
                    return min(zn(u, v), zc) + 0.04

                b.drape((pk, EARTH, "earth"), dom, crest)
                b.sides((pk, CUT_FACE, "earth"), dom.segmentize(0.5), lv.z - 0.3, lambda u, v, zb=lv.z - 0.3: max(crest(u, v), zb))
                c = dom.representative_point()
                b.label(pk, "Hill, not dug", c.x, c.y, crest(c.x, c.y) + 0.8, f"solid ground under the {up.title.split(' + ')[0].lower()}", "dig")
        # terraces, balconies, roof decks that belong to this floor
        for t in lv.terraces:
            if t.kind == "pergola":  # open slats over the space below: not a floor
                x0, y0, x1, y1 = t.geom.bounds
                n = max(2, round((x1 - x0) / 0.3))
                for i in range(n + 1):
                    u = x0 + 0.04 + (x1 - x0 - 0.08) * i / n
                    b.bar((tk, WOOD, "timber"), (u, y0, t.z + 0.02), (u, y1, t.z + 0.02), 0.06, 0.16)
                b.bar((tk, WOOD_DARK, "timber"), (x0, y1 - 0.05, t.z - 0.14), (x1, y1 - 0.05, t.z - 0.14), 0.10, 0.18)
                if t.name:
                    c = t.label_at or t.geom.representative_point().coords[0]
                    b.label(tk, t.name.title(), c[0], c[1], t.z + 1.2, t.note, "terr")
                continue
            if t.kind not in SLAB:
                continue
            if getattr(t, "finish", "") in GROUND:  # a suspended slab paved like the ground beside it (C15: the forecourt's southern part)
                b.prism(("fin", GROUND[t.finish], GROUND_MAT[t.finish]), t.geom, t.z - 0.22, t.z, bottom=True)
                continue
            thick = 0.22 if t.kind == "terrace" else 0.06
            top = t.z + 0.08  # just proud of the roof slab it lies on
            b.prism((tk, SLAB[t.kind], SLAB_MAT[t.kind]), t.geom, t.z - thick, top, edges=(tk, edge), bottom=True)
            if t.name:
                c = t.label_at if (t.label_at and t.geom.contains(Point(t.label_at))) else \
                    (t.geom.representative_point().x, t.geom.representative_point().y)
                b.label(tk, t.name.title(), c[0], c[1], t.z + 1.5, t.note or f"{t.geom.area:.0f} m²", "terr")

    # ------------------------------------------------ the stair and the lift alone, through all floors (group "core")
    if st:
        for lv in order:
            near = box(su0 - 3.5, sv0 - 0.4, su1 + 5.5, sv1 + 4.0)  # the piece of each floor around the stair and the lift
            plate = lv.footprint.intersection(near)
            plate = plate.difference(well) if lv.key in below_of else plate
            b.flat(("core", (0.30, 0.44, 0.54, 0.30), "plate"), plate, lv.z)
            for g in E.polys(plate):
                b.line(("core", (0.2, 0.28, 0.34, 0.55)), [(u, v, lv.z) for u, v in g.exterior.simplify(0.01).coords])
            b.label("core", lv.title.split(" + ")[0].title(), su1 + 3.6, sv1 + 3.4, lv.z + 0.3, f"floor at {lv.z:.2f} m", "lvl")
            draw_landing("core", landings[f"floor-{lv.key}"])
            draw_alcove("core", lv)
        for f in st["flights"]:
            draw_flight("core", f)
            west = f["lane"] == "west"
            wide = f.get("wide")
            b.label("core", f"{f['risers']} steps of {f['rise'] * 100:.1f} cm", su0 - 1.5 if west else su1 + 1.3,
                    s_fs - 0.4 if west else s_fn + 0.7, (f["z_from"] + f["z_to"]) / 2 + (0.2 if west else 0.75),
                    f"each {f['going'] * 100:.0f} cm deep · {'west' if west else 'east'} side, climbing {'south' if west else 'north'}"
                    + (f" · the first {wide[0]} are {wide[2] - wide[1]:.1f} m wide" if wide else ""), "st")
        for kid, ld in landings.items():
            if kid.startswith("rest-"):
                draw_landing("core", ld)
                if kid.count("-") == 1:
                    b.label("core", "Half-landing", su0 + 0.4, sv0 - 1.5, ld["z"] + 0.9, f"{ld['z']:.2f} m · {st['rest']:.2f} m deep", "st")
        b.label("core", f"Each flight {st['lane_w']:.2f} m wide on the plan", (su0 + su1) / 2, sv1 + 2.0, order[0].z + 0.3,
                f"{st.get('clear_w_min', st['clear_w']):.2f} to {st['clear_w']:.3f} m between the handrails", "terr")
        if hasattr(D, "LIFT"):
            a0, b0, a1, b1 = D.LIFT
            pit = next((e.z_bot for e in elements if e.id == "LIFT-PIT"), order[0].z - 1.2)
            head = next((e.z_top for e in elements if e.id == "LIFT-OVR"), tops[order[-1].key] + 0.8)
            shaft = box(a0 + 0.1, b0 + 0.1, a1 - 0.1, b1 - 0.1)
            b.sides(("core", (0.45, 0.60, 0.70, 0.13), "plate"), shaft, pit, head)
            cs = list(shaft.exterior.coords)
            for zz in (pit, head, *[lv.z for lv in order]):
                b.line(("core", (0.2, 0.28, 0.34, 0.7)), [(u, v, zz) for u, v in cs])
            for u, v in cs[:-1]:
                b.line(("core", (0.2, 0.28, 0.34, 0.7)), [(u, v, pit), (u, v, head)])
            mid = order[len(order) // 2]
            car = lift_car("core", mid.z, k0=1, walls=2.2)
            if car:
                n = len(getattr(D, "LIFT_PEOPLE", []))
                b.label("core", "Lift", (car[0] + car[2]) / 2 + 1.6, (car[1] + car[3]) / 2, mid.z + 2.7,
                        f"car {car[2] - car[0]:.2f} × {car[3] - car[1]:.2f} m · {n} people drawn", "st")

    # ------------------------------------------------ garden things: names, trees, people
    def tree(u, v, z, kk):
        """A small deciduous tree: a trunk in two pieces, three boughs and a crown of several rounded masses."""
        h = 2.3 + 0.35 * (kk % 3)
        bark = (0.40, 0.31, 0.24)
        b.prism(("trees", bark), Point(u, v).buffer(0.15, quad_segs=3), z, z + h * 0.55)
        b.prism(("trees", bark), Point(u, v).buffer(0.11, quad_segs=3), z + h * 0.55, z + h + 0.5)
        greens = ((0.33, 0.52, 0.29), (0.41, 0.60, 0.33), (0.37, 0.56, 0.30), (0.46, 0.64, 0.36))
        r = 1.25 if kk % 2 == 0 else 1.1
        crown = [(0.0, 0.0, 1.05, 1.0), (0.75, -0.35, 0.75, 0.62), (-0.7, 0.45, 0.6, 0.58), (0.2, 0.8, 0.5, 0.52), (-0.35, -0.75, 0.7, 0.55),
                 (0.1, 0.05, 1.75, 0.6), (-0.8, -0.2, 1.25, 0.45), (0.65, 0.5, 1.35, 0.46)]
        for i, (du, dv, dz, rr) in enumerate(crown):
            a = 0.9 * kk
            ru, rv = du * math.cos(a) - dv * math.sin(a), du * math.sin(a) + dv * math.cos(a)
            b.blob(("trees", greens[(i + kk) % 4], "leaf"), u + ru * r, v + rv * r, z + h + dz * r, rr * r, 0.9, rings=6, seg=12)
            if 0 < i < 4:
                b.bar(("trees", bark), (u, v, z + h * 0.8), (u + ru * r * 0.8, v + rv * r * 0.8, z + h + dz * r * 0.6), 0.07, 0.07)

    planted: set = set()
    for lv in levels.values():
        for t in lv.terraces:
            if t.kind in E.GROUND_KINDS and t.name:
                c = t.label_at if (t.label_at and t.geom.contains(Point(t.label_at))) else \
                    (t.geom.representative_point().x, t.geom.representative_point().y)
                b.label("garden", t.name.title(), c[0], c[1], t.z + 1.5,
                        f"{t.grass_m2:.0f} m² of grass · {t.z:.2f} m" if hasattr(t, "grass_m2") else f"{t.geom.area:.0f} m² · {t.z:.2f} m", "terr")
            trees = [p for p in (E.tree_spots(t.geom) if t.kind in ("bank", "lawn") else []) if p not in planted]
            for p in trees:
                tree(p[0], p[1], zn(*p) if t.kind == "bank" else t.z, len(planted))
                planted.add(p)
            if t.kind == "bank":
                c = trees[0] if trees else t.geom.representative_point().coords[0]
                b.label("garden", t.name.title(), c[0], c[1], zn(*c) + 5.2, t.note, "terr")
            # people on the lawns and the courts, clear of the trees
            if t.kind in ("lawn", "court") and t.geom.area >= 15:
                keep = t.geom.buffer(-0.9).difference(unary_union([Point(p).buffer(1.9) for p in getattr(D, "TREES", [])] or [Polygon()]))
                keep = keep.difference(built.buffer(0.3))
                parts = sorted(E.polys(keep), key=lambda g: -g.area)
                if parts:
                    p = parts[0].representative_point()
                    kk = int(t.geom.area) % 5
                    figure("people", p.x, p.y, t.z, 1.72, kk, face=20.0 * kk)
                    if t.kind == "lawn" and t.geom.area >= 40:
                        q = parts[0].buffer(-0.8)
                        q = q.difference(Point(p.x, p.y).buffer(1.6)) if not q.is_empty else q
                        if not q.is_empty:
                            c = q.representative_point()
                            figure("people", c.x, c.y, t.z, 1.18, kk + 2, face=-40.0)
    # people standing on slabs
    for lv in levels.values():
        for t in lv.terraces:
            if t.kind in ("terrace", "deck") and t.geom.area > 30 and not getattr(t, "finish", ""):
                c = t.geom.representative_point()
                figure(f"terr-{lv.key}", c.x + 0.8, c.y, t.z + 0.08, 1.70, int(t.geom.area) % 6, face=15.0)

    # ------------------------------------------------ what stands on what: one floor at a time (stmt-066)
    rep = support if support is not None else S.support_report(opt, gm, elements)
    sup_rgb = {kk: tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) for kk, c in S.COLOURS.items()}
    sup_info, sup_legend = {}, {}
    all_slabs = S.slabs(opt)
    floor_name = {"road": "garage floor", "main": "main floor", "lower": "lower floor"}
    dark = (0.10, 0.12, 0.14, 0.9)
    for lv in order:
        g_ = f"sup-{lv.key}"
        zc = lv.z
        slabs_k = [s for s in all_slabs if s.level == lv.key]
        below_lv = below_of.get(lv.key)
        zb = below_lv.z if below_lv is not None else None
        under = zc - 0.2  # underside of the plate as drawn
        area = dict.fromkeys(sup_rgb, 0.0)
        biggest: dict = {}
        for s in slabs_k:
            for kind in sup_rgb:
                cells = [c for c, kk in rep.cells.get(s.id, []) if kk == kind]
                if not cells:
                    continue
                geom = unary_union(cells).intersection(s.geom).buffer(0)
                for g in E.polys(geom):
                    area[kind] += g.area
                    b.prism((g_, (*sup_rgb[kind], 0.88)), g.simplify(0.01), s.z - 0.2, s.z)
                    if kind == "ground":  # the bed it lies on: slab, gravel and insulation down to the dug ground
                        b.prism((g_, tuple(x * 0.9 for x in sup_rgb[kind]), "earth"), g, s.z - E.FORMATION, s.z - 0.2)
                    if kind not in biggest or g.area > biggest[kind].area:
                        biggest[kind] = g
            for g in E.polys(s.geom):
                b.line((g_, dark, 1.6), [(u, v, s.z + 0.01) for u, v in g.exterior.coords])
        # what carries it: walls of the storey below, walls and beams that reach up to it, columns under it
        carriers, beams, cols, deep = [], [], [], []
        over = unary_union([s.geom for s in slabs_k]).buffer(0.35, join_style=2)  # only what stands under this floor carries it

        def under_it(e, over=over):
            if e.geom.geom_type == "Point":
                return over.contains(e.geom)
            return e.geom.intersection(over).length >= 0.5 * e.geom.length

        if below_lv is not None:
            lines_b = [x for ln in S.storey_walls(below_lv) for x in S._lines(ln.intersection(over)) if x.length > 0.2]
            b.prism((g_, SUP_WALL, "concrete"), unary_union([ln.buffer(0.15, cap_style=2) for ln in lines_b]), zb, under)
            carriers += lines_b
        else:  # the lowest floor: strip footings under its own walls
            foot = unary_union([ln.buffer(0.3, cap_style=2) for ln in S.storey_walls(lv)])
            b.prism((g_, SUP_WALL, "concrete"), foot.intersection(lv.footprint.buffer(0.3)), zc - 0.75, under)
        for e in elements:
            if not under_it(e):
                continue
            if e.geom.geom_type == "Point":
                if e.kind == "column" and e.z_bot < zc - 0.2 and e.z_top >= zc - 0.1:
                    b.prism((g_, SUP_COL, "concrete"), solid(e), max(e.z_bot, zb) if zb is not None else e.z_bot, under)
                    cols.append(e)
                    drawn.add(e.id)
                continue
            reaches = any(abs(e.z_top - s.z) <= 0.35 for s in slabs_k)
            if e.kind == "beam" and reaches:
                b.prism((g_, SUP_BEAM, "concrete"), solid(e), e.z_bot, min(e.z_top, under), bottom=True)
                beams.append(e)
                drawn.add(e.id)
            elif e.kind in ("wall", "retaining") and not e.id.startswith("PW-"):
                if below_lv is not None and e.storey == below_lv.key:
                    z0, z1 = max(e.z_bot, zb), min(e.z_top, under)
                elif reaches and any(e.z_bot < s.z - 0.3 for s in slabs_k):
                    z0, z1 = (max(e.z_bot, zb) if zb is not None else e.z_bot), min(e.z_top, under)
                else:
                    continue
                if z1 - z0 > 0.05:
                    b.prism((g_, SUP_WALL, "concrete"), solid(e), z0, z1)
                    carriers.append(e.geom)
                    deep.append(z0)
                    drawn.add(e.id)
        # the floor those walls stand on, plain; and the ground under every part that has no storey below it
        floor_z = zb if zb is not None else min([*deep, zc - 1.5]) - 0.3
        if below_lv is not None:
            b.prism((g_, SUP_BASE, "concrete"), below_lv.footprint.buffer(0.15, join_style=2), zb - 0.3, zb, edges=(g_, (0.3, 0.3, 0.3, 0.5)))
            for s in all_slabs:
                if s.level == below_lv.key and s.kind != "plate":
                    b.prism((g_, SUP_BASE, "concrete"), s.geom, s.z - 0.22, s.z)
        cover = unary_union(([below_lv.footprint] if below_lv is not None else []) +
                            [s.geom for s in all_slabs if below_lv is not None and s.level == below_lv.key])
        earth_parts = []
        for s in slabs_k:
            part = s.geom.difference(cover).intersection(E.PARCEL)
            part = part.buffer(-0.3).buffer(0.3, join_style=2).intersection(s.geom)
            if part.area < (2.0 if s.kind != "plate" else 0.5) or (s.kind != "plate" and part.area < 0.5 * s.geom.area):
                continue
            earth_parts.append((part, s.z - E.FORMATION))
        hill = Polygon()
        if earth_parts:
            # the ground under those parts and 1.2 m round them, up to the level the floor's bed is laid on: walls founded in the hill
            # are seen standing in it
            cap = zc - E.FORMATION
            hill = unary_union([p for p, _ in earth_parts])
            hill = hill.buffer(1.2, join_style=2).difference(cover.buffer(0.01)).intersection(E.PARCEL).buffer(0)

            def crest(u, v, cap=cap, floor_z=floor_z):
                return max(floor_z - 0.29, min(gm.finished(u, v), cap))

            b.drape((g_, EARTH, "earth"), hill, crest, cell=0.5)
            b.sides((g_, CUT_FACE, "earth"), hill.segmentize(0.5), floor_z - 0.3, crest)
        if lv is order[0]:  # the rows of piles that hold the hill beside the lowest floor: they carry no floor
            for e in elements:
                if e.id.startswith("PW-"):
                    b.prism((g_, (0.55, 0.47, 0.38, 0.42)), solid(e), max(e.z_bot, floor_z - 0.3), e.z_top)
                    drawn.add(e.id)
            pw = [e for e in elements if e.id.startswith("PW-")]
            if pw:
                e = max(pw, key=lambda x: x.geom.length)
                m = e.geom.interpolate(0.5, normalized=True)
                b.label(g_, "Rows of piles hold the hill back", m.x, m.y, e.z_top + 0.5, "see-through: they carry no floor", "note")
        # names
        for kind, g in biggest.items():
            if area[kind] < 2.0:
                continue
            p = g.buffer(-0.3).representative_point() if not g.buffer(-0.3).is_empty else g.representative_point()
            b.label(g_, SUP_WORDS[kind], p.x, p.y, zc + 0.5, f"{area[kind]:.0f} m² of this floor and its terraces", "sup", rank=area[kind])
        if carriers and below_lv is not None:
            segs = sorted(_segs(unary_union(carriers)), key=lambda s_: -((s_[0][0] + s_[1][0]) / 2 + (s_[0][1] + s_[1][1]) / 2) if math.dist(*s_) > 2 else 99)
            (a0, a1), (c0, c1) = segs[0]
            b.label(g_, f"Walls of the {floor_name[below_lv.key]}", (a0 + c0) / 2, (a1 + c1) / 2, (zb + zc) / 2, f"they carry the {floor_name[lv.key]}", "car")
        elif carriers:
            e = max((x for x in elements if x.id in drawn and x.id.startswith("FW-")), key=lambda x: x.geom.centroid.x + x.geom.length, default=None)
            if e is not None:
                m = e.geom.interpolate(0.5, normalized=True)
                b.label(g_, "Foundation walls", m.x, m.y, zc - 1.1, "down to firm ground", "car")
        if cols:
            e = max(cols, key=lambda x: x.geom.x + x.geom.y)
            b.label(g_, "Column", e.geom.x, e.geom.y, (max(e.z_bot, floor_z) + zc) / 2 - 0.4, "", "car")
        if beams:
            e = max(beams, key=lambda x: x.geom.length)
            m = e.geom.interpolate(0.35, normalized=True)
            b.label(g_, "Beam", m.x, m.y, e.z_bot - 0.25, "", "car")
        if not hill.is_empty:
            part = max(E.polys(hill), key=lambda p: p.area)
            p = max(part.exterior.coords, key=lambda c_: c_[1] - 0.3 * c_[0])
            b.label(g_, "The ground", p[0], p[1], (floor_z + crest(p[0], p[1] - 0.3)) / 2 + 0.2,
                    "the hill under the garage, left as it is" if lv.key == "road" else "", "car")
        if below_lv is not None:
            p = max(below_lv.footprint.exterior.coords, key=lambda c_: c_[0] + 0.5 * c_[1])
            b.label(g_, f"The {floor_name[below_lv.key]}, drawn plain", p[0], p[1], zb + 0.25, "", "note")
        kinds = [kk for kk in ("ground", "wall", "span", "cantilever", "unsupported") if area[kk] >= 0.5]
        sup_legend[lv.key] = {
            "title": f"The {floor_name[lv.key]}: what carries each part",
            "rows": [[S.COLOURS[kk], f"{SUP_WORDS[kk]}: {area[kk]:.0f} m²"] for kk in kinds] +
                    [[_hex(SUP_WALL), "Wall or footing that carries it"], [_hex(SUP_BEAM), "Beam"], [_hex(SUP_COL), "Column"]] +
                    ([[_hex(SUP_BASE), f"The {floor_name[below_lv.key]}, which those walls stand on"]] if below_lv is not None else []) +
                    ([[_hex(EARTH), "The ground"]] if earth_parts else []),
            "note": "Nothing else is drawn. Colours and areas are those of the sheet \"What stands on what\" (a concept check, not an engineer's design).",
        }
        bits = [f"{area[kk]:.0f} m² {SUP_WORDS[kk][0].lower() + SUP_WORDS[kk][1:]}" for kk in kinds]
        sup_info[lv.key] = {"text": f"The {floor_name[lv.key]} with its terraces, coloured by what carries each part, and under it only what carries it"
                                    + (f": the walls, columns and beams of the {floor_name[below_lv.key]}" if below_lv is not None else ": its footings and foundation walls")
                                    + (", and the ground." if earth_parts else ".") + " " + "; ".join(bits) + "."}

    # ------------------------------------------------ standing views, eye 1.6 m above the floor (review of C14)
    def P3(u, v, z):
        return [round(u, 2), round(z - Z0, 2), round(v, 2)]

    eyes = {}
    T = {t.id: t for lv in levels.values() for t in lv.terraces}
    if {"rs-head", "rs-f1"} <= T.keys():
        (tu, tv), (bu, bv) = E.stair_axis(T["rs-f1"].geom, T["rs-f1"].run)
        L = math.hypot(bu - tu, bv - tv)
        du, dv = (bu - tu) / L, (bv - tv) / L
        e = (tu - du * 0.9, tv - dv * 0.9)
        eyes["eye-road-stair"] = {"name": "Standing at the head of the road stair", "e": P3(*e, T["rs-head"].z + EYE),
                                  "t": P3(e[0] + du * 5.0 + dv * 1.9, e[1] + dv * 5.0 - du * 1.9, T["rs-head"].z + EYE - 2.2), "fov": 62}
    if {"walk-s", "gs-f1", "gs-f2"} <= T.keys():
        x0, y0, x1, y1 = T["walk-s"].geom.bounds
        eyes["eye-garden-stair"] = {"name": "Standing at the foot of the court stair", "e": P3(x0 + 0.35, (y0 + y1) / 2 + 0.15, T["walk-s"].z + EYE),
                                    "t": P3(T["gs-f2"].geom.bounds[2], (y0 + y1) / 2 + 0.45, T["walk-s"].z + EYE - 2.3), "fov": 58}
    if st:
        fl = landings.get("floor-lower")
        # fix-round audit F-16: from near the lounge's opening (u 12.2) the view showed one corner of the wide steps; this one stands in the
        # hall in front of the stair and looks into it
        eyes["eye-stair-foot"] = {"name": "Standing in the family hall, in front of the stair", "e": P3((fl["u"][0] + fl["u"][1]) / 2 + 0.9, fl["v"][1] + 2.9, order[0].z + EYE),
                                  "t": P3((fl["u"][0] + fl["u"][1]) / 2 - 0.2, fl["v"][1] - 2.3, order[0].z + 0.9), "fov": 62, "shift": 0.0,
                                  "swap": {"wallcut-lower": "wallfull-lower", "st-lower-up": "st-lower-full", "colcut-lower": "cols-lower"}}
    if {"lawn", "ps-f1", "t-low"} <= T.keys():
        px0, py0, px1, py1 = T["ps-f1"].geom.bounds
        gx1, gy0, gy1 = T["gs-f2"].geom.bounds[2], T["gs-f2"].geom.bounds[1], T["gs-f2"].geom.bounds[3]
        eyes["eye-porch"] = {"name": "Standing on the main lawn, near the foot of the garden stair", "e": P3(gx1 + 2.6, (gy0 + gy1) / 2, T["lawn"].z + EYE),
                             "t": P3(px1 + 0.7, py1 - 0.8, T["lawn"].z + EYE), "fov": 64, "shift": -0.15}

    def b64(arr) -> str:
        a = array("h", arr)
        if sys.byteorder == "big":
            a.byteswap()
        return base64.b64encode(a.tobytes()).decode("ascii")

    def pack(d, lines=False):
        out = []
        for key, arr in d.items():
            if not arr:
                continue
            g, col = key[0], key[1]
            item = {"g": g, "c": col if isinstance(col, str) else [round(x, 3) for x in col], "p": b64(arr)}
            if len(key) > 2:
                item["w" if lines else "m"] = key[2]
            out.append(item)
        return out

    u_bearing = E.U_BEARING
    core = [round((su0 + su1) / 2 + 0.6, 2), round((order[0].z + tops[order[-1].key]) / 2 - Z0 - 0.6, 2), round((sv0 + sv1) / 2 + 0.6, 2)] if st else None
    focus = {}
    for lv in order:  # where a floor view looks: the middle of the floor and its terraces
        geoms = [lv.footprint] + [t.geom for t in lv.terraces if t.kind in SLAB or (lv is order[0] and t.kind in ("lawn", "paved"))]
        x0, y0, x1, y1 = unary_union(geoms).intersection(E.PARCEL.buffer(2)).bounds
        focus[lv.key] = {"t": [round((x0 + x1) / 2, 2), round(lv.z - Z0, 2), round((y0 + y1) / 2, 2)],
                         "d": round(max(x1 - x0, (y1 - y0) * 1.5) * 1.55 + 12, 1)}
    zr = (ZRANGE[0] - Z0, ZRANGE[1] - Z0)
    legend = {
        "field": {"title": "Height above sea level",
                  "rows": [[_hex(_ramp(HYPS, (z - ZRANGE[0]) / (ZRANGE[1] - ZRANGE[0]))), f"{z} m" + (" · at the road" if z == 1678 else " · near the lowest corner" if z == 1666 else "")]
                           for z in (1678, 1676, 1674, 1672, 1670, 1668, 1666)] +
                          [[_hex(brown), "A brown line every metre of height; thick at 1665, 1670, 1675", 1], [_hex(red), "Your boundary", 1],
                           [_hex(mark), "The two slopes, pointing downhill", 1]],
                  "note": "Where the lines lie close together the ground is steep."},
        "dig": {"title": "Digging and filling",
                "rows": [[_hex(c3), f"Dug out, {words}"] for _, c3, words in CUT_STEPS] + [[_hex(c3), f"Filled up, {words}"] for _, c3, words in FILL_STEPS] +
                        [[_hex(UNTOUCHED), "Ground left as it is"], ["#14191f", "Outline of the house", 1]],
                "note": f"In all: about {ew['total_cut_m3']:.0f} m³ dug out and {ew['total_fill_m3']:.0f} m³ filled up, measured on the surveyed ground. "
                        "Footings, trenches and the loosening of dug earth are not counted."},
        "structure": sup_legend,
    }
    model = {
        "tris": pack(b.tris), "lines": pack(b.lines, lines=True), "labels": b.labels,
        # grid north in model axes (x = u, z = v)
        "north": [round(math.cos(math.radians(u_bearing)), 4), round(-math.sin(math.radians(u_bearing)), 4)],
        "zrange": list(ZRANGE), "z0": Z0, "code": opt.code, "core": core, "focus": focus, "eyes": eyes, "legend": legend, "support": sup_info,
        "ramps": {"terrain": {"stops": EARTHY, "lo": zr[0], "hi": zr[1]}, "hyps": {"stops": HYPS, "lo": zr[0], "hi": zr[1]}},
        "stats": {"triangles": sum(len(a) for a in b.tris.values()) // 9, "rail_m": round(sum(ln.length for ls in rails.values() for ln in ls), 1)},
        # the joints a rail closes: in this model (must be none), and on the plans' own guard lines
        "joints": {"blocked": blocked_joints(opt, rails), "blocked_on_plans": blocked_joints(opt, guards) if guards else []},
    }
    model["joints"]["standing_on_surfaces"] = standing_on_surfaces(opt, model)
    return model, drawn

