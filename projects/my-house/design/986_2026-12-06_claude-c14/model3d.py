"""3D model of the field and of C14 on it, for the viewer in 3d.html.

C14 (stmt-056): each floor view shows that floor alone, with nothing of the storeys above it; the structure is drawn
only in the structure views; the indoor stair is built step by step from design.indoor_stair(); the lift car and the
people in it come from design.lift_car_rect() and design.LIFT_PEOPLE.

C11: columns, beams, foundation, retaining and site walls are drawn from the same structure lists as the
plans and the sections (structure.py); nothing is invented here.

Batches are keyed (group, colour) or (group, colour, material): the viewer shows groups by mode and gives each material its
own surface (boards, tiles, paving, grass, plaster, concrete, stone, glass). Groups: plan-<floor> (the opened floor),
shell-<floor> and shellw-<floor> (closed, without and with the stair well open in its roof), terr-<floor>, base-<floor>,
cols-<floor> and colcut-<floor> (columns and outside walls, whole and cut), st-<floor>-up and st-<floor>-dn (the stair
flights seen on that floor), core (stair and lift alone), sitewall, found, struct, and the ground groups.

Everything is derived from the same Option and GroundModel that draw the plans and sections:
the survey TIN (natural ground), the finished ground (pits, platforms, walls), the three floors as
closed volumes and as open "dollhouse" plans. Model axes: x = u (field east), y = height above
1664 m, z = v (field south). Lengths are sent as integer centimetres.
"""

from __future__ import annotations

import math

import engine as E
from shapely import constrained_delaunay_triangles
from shapely.affinity import rotate, scale
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

Z0 = 1664.0
CELL = 0.5
WALL_CUT = 1.3  # dollhouse walls are cut at this height above the floor
STOREY = {"road": 3.0, "main": 3.6, "lower": 3.3}  # clear height drawn; the slab above adds 0.3
SHELL = {"road": (0.78, 0.79, 0.78), "main": (0.96, 0.95, 0.92), "lower": (0.85, 0.78, 0.68)}
ROOM = {"day": (0.96, 0.92, 0.85), "kitchen": (0.96, 0.89, 0.77), "sleep": (0.89, 0.92, 0.95), "wet": (0.85, 0.93, 0.92),
        "hall": (0.96, 0.96, 0.94), "core": (0.95, 0.93, 0.91), "service": (0.91, 0.90, 0.87), "garage": (0.89, 0.90, 0.89),
        "lift": (0.83, 0.87, 0.89), "stair": (0.95, 0.93, 0.91), "study": (0.91, 0.89, 0.94)}
GROUND = {"paved": (0.87, 0.81, 0.70), "lawn": (0.55, 0.72, 0.40), "court": (0.80, 0.78, 0.73), "stair": (0.78, 0.75, 0.69),
          "pit": (0.66, 0.55, 0.42), "void": (0.66, 0.55, 0.42), "landing": (0.82, 0.78, 0.70)}
STRUCT = {"column": (0.25, 0.25, 0.27), "beam": (0.35, 0.33, 0.38), "wall": (0.62, 0.62, 0.60), "retaining": (0.52, 0.47, 0.41)}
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
RAIL = (0.18, 0.22, 0.26, 0.95)
GLASS_CLEAR = (0.55, 0.76, 0.86, 0.38)
EARTH = (0.64, 0.53, 0.39)
SKIN = ((0.87, 0.72, 0.60), (0.78, 0.60, 0.46), (0.93, 0.80, 0.69))
SHIRT = ((0.80, 0.36, 0.30), (0.27, 0.45, 0.62), (0.92, 0.75, 0.33), (0.36, 0.56, 0.44), (0.62, 0.45, 0.66), (0.90, 0.90, 0.88))
TROUSERS = ((0.20, 0.24, 0.30), (0.33, 0.31, 0.28), (0.24, 0.30, 0.42))
CONCRETE = (0.74, 0.74, 0.72)
CUT_FACE = (0.72, 0.52, 0.36)
# The third item of a batch key names the surface: the viewer gives each its own pattern and shine (C14, stmt-057)
FLOOR_MAT = {"day": "timber", "sleep": "timber", "hall": "timber", "study": "timber", "stair": "timber", "kitchen": "tile", "wet": "tile",
             "service": "tile", "garage": "concrete", "lift": "concrete", "core": "timber"}
# floor finishes of the opened floors: oak boards in the rooms people live in, tiles where there is water, concrete in the garage
FLOOR = {"day": (0.79, 0.65, 0.47), "sleep": (0.76, 0.66, 0.53), "hall": (0.83, 0.72, 0.57), "study": (0.74, 0.61, 0.46), "stair": (0.83, 0.72, 0.57),
         "core": (0.83, 0.72, 0.57), "kitchen": (0.84, 0.81, 0.75), "wet": (0.76, 0.85, 0.86), "service": (0.80, 0.80, 0.77),
         "garage": (0.70, 0.70, 0.68), "lift": (0.68, 0.70, 0.72)}
GROUND_MAT = {"paved": "paving", "lawn": "grass", "court": "paving", "stair": "paving", "pit": "earth", "void": "earth", "landing": "paving"}
SLAB_MAT = {"terrace": "paving", "deck": "deck", "green": "grass"}
STONE = (0.62, 0.58, 0.52)
GLASS = (0.33, 0.52, 0.64)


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

    def line(self, key: tuple, pts) -> None:
        out = self.lines.setdefault(key, [])
        for a, b in zip(pts, pts[1:]):
            out.extend(self._p(*a) + self._p(*b))

    def label(self, group: str, text: str, u: float, v: float, z: float, sub: str = "", cls: str = "") -> None:
        self.labels.append({"g": group, "t": text, "s": sub, "k": cls, "p": [round(u, 2), round(z - Z0, 2), round(v, 2)]})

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

    def blob(self, key: tuple, u: float, v: float, z: float, r: float, squash: float = 0.85) -> None:
        """Low-poly ball: tree crowns and heads."""
        rings, seg = 5, 10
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
    def drape(self, key, domain, zf) -> None:
        """Triangulated surface over `domain`, on a regular grid, with height zf(u, v).

        `key` is a batch key, or a function of (u, v) giving one.
        """
        fixed = None if callable(key) else key
        for dom in E.polys(domain):
            pd = prep(dom)
            u0, v0, u1, v1 = dom.bounds
            i0, i1 = math.floor(u0 / CELL), math.ceil(u1 / CELL)
            j0, j1 = math.floor(v0 / CELL), math.ceil(v1 / CELL)
            for i in range(i0, i1):
                for j in range(j0, j1):
                    cell = box(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL)
                    k = fixed or key((i + 0.5) * CELL, (j + 0.5) * CELL)
                    if pd.contains(cell):
                        a, b, c, d = [(x, y, zf(x, y)) for x, y in cell.exterior.coords[:4]]
                        self.tri(k, a, b, c, (0, 0, 1))
                        self.tri(k, a, c, d, (0, 0, 1))
                    elif pd.intersects(cell):
                        self.flat(k, cell.intersection(dom), zf)


def free_edges(poly, blockers) -> list[LineString]:
    """Edges of a terrace that have nothing built against them: where a balustrade stands."""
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


def build_model(opt: E.Option, gm: E.GroundModel, elements=(), swalls=()):
    """Returns (model, ids of the structure elements and site walls drawn)."""
    b = Builder()
    drawn: set[str] = set()
    zn = b.zn
    levels = opt.levels
    built = gm.built

    # ------------------------------------------------ the field as surveyed
    b.drape(("nat", "terrain"), E.PARCEL, zn)
    # The road and the land above it are not surveyed. They are drawn level across, at the height of
    # the west boundary, and wide enough that the model has no cliff on the uphill side.
    k = (ring_w := list(E.PARCEL.exterior.coords))[1][0] / ring_w[1][1]  # west boundary: u = k v

    def strip(a: float, c: float):
        return Polygon([(k * -8 - a, -8), (k * 24 - a, 24), (k * 24 - c, 24), (k * -8 - c, -8)]).difference(E.PARCEL)

    def z_road(u: float, v: float) -> float:
        vc = min(18.2, max(0.2, v))
        return zn(round(k * vc + 0.3, 2), round(vc, 2))

    road = strip(0, 26)
    b.drape(("road", (0.60, 0.60, 0.59), "asphalt"), strip(0, 9), z_road)
    b.drape(("road", (0.80, 0.79, 0.74), "ground"), strip(9, 26), z_road)
    ring = list(E.PARCEL.exterior.coords)

    def densify(coords):
        out = []
        for (u0, v0), (u1, v1) in zip(coords, coords[1:]):
            n = max(2, int(math.hypot(u1 - u0, v1 - v0) / 0.5))
            out += [(u0 + (u1 - u0) * k / n, v0 + (v1 - v0) * k / n) for k in range(n)]
        return out + [out[0]]

    b.line(("parcel", (0.72, 0.22, 0.14, 1.0)), [(u, v, zn(u, v) + 0.12) for u, v in densify(ring)])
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
    for name, (u, v) in zip(("NW", "SW", "SE", "NE"), ring[:4]):
        z = zn(u, v)
        b.line(("parcel", (0.72, 0.22, 0.14, 1.0)), [(u, v, z), (u, v, z + 1.6)])
        b.label("heights", f"{name} corner", u, v, z + 1.9, f"{z:.1f} m", "h")
    for lev, pts in contour_segments():
        strong = int(lev) % 5 == 0
        b.line(("contours", (0.25, 0.2, 0.12, 0.9 if strong else 0.6)), [(u, v, lev + 0.05) for u, v in pts])
    for lev in (1666, 1668, 1670, 1672, 1674, 1676):
        # label each even contour where it meets the north boundary
        us = [k * 0.1 for k in range(0, 320)]
        hit = next((u for u in us if zn(u, 0.4) <= lev), None)
        if hit:
            b.label("contours", f"{lev}", hit, 0.2, lev + 0.3, "", "c")
    # the two falls, as arrows lying on the ground
    def arrow(p0, p1, text, sub, at):
        n = 24
        pts = [(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n) for k in range(n + 1)]
        pts3 = [(u, v, zn(u, v) + 0.35) for u, v in pts]
        key = ("slopes", (0.1, 0.1, 0.1, 1.0))
        b.line(key, pts3)
        (ua, va), (ub, vb) = pts[-3], pts[-1]
        d = math.hypot(ub - ua, vb - va)
        du, dv = (ub - ua) / d, (vb - va) / d
        for s in (1, -1):
            b.line(key, [pts3[-1], (ub - du * 1.2 + s * dv * 0.6, vb - dv * 1.2 - s * du * 0.6, pts3[-1][2] + 0.4)])
        mid = pts3[round(n * at)]
        b.label("slopes", text, mid[0], mid[1], mid[2] + 1.2, sub, "s")

    za, zb = zn(-4.4, 9.0), zn(27.2, 9.0)
    arrow((-4.4, 9.0), (27.2, 9.0), f"falls {za - zb:.1f} m from the road to the east boundary",
          f"west → east, {100 * (za - zb) / 31.6:.0f}%: the main slope", 0.72)
    za, zb = zn(12.0, 0.4), zn(12.0, 18.0)
    arrow((12.0, 0.4), (12.0, 18.0), f"falls {za - zb:.1f} m from north to south",
          f"{100 * (za - zb) / 17.6:.0f}%: the cross slope", 0.3)

    # ------------------------------------------------ the ground after the works
    # the natural ground over every piece of reshaped ground, drawn see-through in the dig view
    b.drape(("natlid", (0.98, 0.86, 0.45, 0.42)), gm.works, zn)
    b.drape(("fin", "terrain"), E.PARCEL.difference(gm.works.buffer(0.001)), zn)
    for r in gm.regions:
        key = ("fin", GROUND[r.kind], GROUND_MAT[r.kind])
        if r.kind in ("pit", "void"):  # brown where the floor is dug in, plain ground where it stands above the hill
            b.drape(lambda u, v, r=r: ("fin", GROUND["pit"], "earth") if zn(u, v) > r.z + 0.02 else ("fin", "terrain"), r.geom, r.level)
        elif r.kind == "stair":
            # real steps: n risers, n - 1 treads along the flight's axis (C14)
            (a0, b0), (a1, b1) = E.stair_axis(r.geom, r.run)
            L = math.hypot(a1 - a0, b1 - b0)
            du, dv = (a1 - a0) / L, (b1 - b0) / L
            src = max((t for lv in levels.values() for t in lv.terraces if t.kind == "stair" and t.geom.intersects(r.geom)),
                      key=lambda t: t.geom.intersection(r.geom).area, default=None)
            n = getattr(src, "risers", None) or max(2, round(abs(r.z - r.z_end) / 0.155))
            rise = (r.z - r.z_end) / n
            zb = min(r.z, r.z_end) - 0.25
            for k in range(1, n):
                s0, s1 = L * (k - 1) / (n - 1), L * k / (n - 1)
                band = Polygon([(a0 + du * s0 - dv * 9, b0 + dv * s0 + du * 9), (a0 + du * s0 + dv * 9, b0 + dv * s0 - du * 9),
                                (a0 + du * s1 + dv * 9, b0 + dv * s1 - du * 9), (a0 + du * s1 - dv * 9, b0 + dv * s1 + du * 9)])
                for g in E.polys(r.geom.intersection(band)):
                    b.prism(("fin", (0.72, 0.70, 0.65), "concrete"), g, zb, r.z - k * rise, edges=("fin", (0.3, 0.3, 0.3, 0.55)), top_key=key)
        else:
            b.flat(key, r.geom, r.z)
        # walls and cut faces wherever the ground steps at the edge of this region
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
                for k in range(m):
                    p0 = (ua + (ub - ua) * k / m, va + (vb - va) * k / m)
                    p1 = (ua + (ub - ua) * (k + 1) / m, va + (vb - va) * (k + 1) / m)
                    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    out = (mid[0] + n[0] * 0.03, mid[1] + n[1] * 0.03)
                    if not E.PARCEL.contains(Point(out)):
                        continue
                    other = gm.region_at(*out)

                    def lev_out(p, other=other):
                        return other.level(*p) if other else zn(*p)

                    zi, zo = r.level(mid[0] - n[0] * 0.03, mid[1] - n[1] * 0.03), lev_out(out)
                    if abs(zi - zo) < 0.03:
                        continue
                    retaining = zi > zo  # this side is higher: a wall holds it up
                    natural_cut = (not retaining) and other is None
                    if not natural_cut:
                        continue  # walls are drawn from the site-wall list below
                    key2 = ("fin", CUT_FACE if natural_cut else CONCRETE, "earth" if natural_cut else "concrete")
                    nn = (n[0], n[1], 0) if retaining else (-n[0], -n[1], 0)
                    a = (*p0, r.level(*p0))
                    c = (*p1, r.level(*p1))
                    e = (*p1, lev_out(p1))
                    f = (*p0, lev_out(p0))
                    b.tri(key2, a, c, e, nn)
                    b.tri(key2, a, e, f, nn)
    # plinths: floors and terraces that stand above the ground are closed down to it
    below: list = []
    for lv in sorted(levels.values(), key=lambda x: x.z):
        contact = lv.footprint.difference(unary_union(below)) if below else lv.footprint
        below.append(lv.footprint)
        others = unary_union([o.footprint for o in levels.values() if o is not lv])
        for g in E.polys(contact):
            b.wall((f"base-{lv.key}", CONCRETE, "concrete"), free_edges(g, others), g, lambda u, v, z=lv.z: min(zn(u, v), z) - 0.3, lv.z - 0.3)
    # the structure model: columns, beams, foundation, retaining and site walls with their real levels.
    # Group "struct" is the whole structure, for the structure and digging views only (stmt-056: beams and columns of the
    # storeys above must not hang over an opened floor). What a person really sees of it is sorted into other groups below.
    def solid(e):
        if e.geom.geom_type == "Point":
            return box(e.geom.x - e.t / 2, e.geom.y - e.t / 2, e.geom.x + e.t / 2, e.geom.y + e.t / 2)
        return e.geom.buffer(e.t / 2, cap_style=2, join_style=2)

    dark = (0.15, 0.15, 0.15, 0.5)
    for e in elements:
        if e.kind in ("wall",) and e.storey in ("main", "road") and not e.id.startswith(("MW-0F", "LIFT")):
            continue  # inner bearing walls are already the walls of the floor plans
        b.prism(("struct", STRUCT[e.kind]), solid(e), e.z_bot, e.z_top, edges=("struct", dark))
        drawn.add(e.id)
    for w in swalls:
        b.prism(("struct", STRUCT["retaining"]), w.geom.buffer(0.12, cap_style=2), w.z_bot - 0.5, w.z_top, edges=("struct", dark))
        b.prism(("sitewall", STONE, "stone"), w.geom.buffer(0.12, cap_style=2), w.z_bot - 0.5, w.z_top, edges=("sitewall", (0.2, 0.2, 0.2, 0.35)))
        drawn.add(w.id)

    order = sorted(levels.values(), key=lambda x: x.z)
    below_of = {order[i].key: order[i - 1] for i in range(1, len(order))}
    above_of = {order[i].key: order[i + 1] for i in range(len(order) - 1)}
    tops = {lv.key: lv.z + STOREY[lv.key] + 0.3 for lv in order}
    z_low = order[0].z
    soft = (0.2, 0.2, 0.2, 0.35)
    for e in elements:
        if e.kind == "beam" or e.id.startswith("PW-"):
            continue  # beams: structure views only; the pile walls stand in the ground
        g = solid(e)
        if e.id.startswith("LIFT-OVR"):
            b.prism((f"shell-{order[-1].key}", CONCRETE), g, e.z_bot, e.z_top, edges=(f"shell-{order[-1].key}", soft))
            continue
        if e.storey == "site":  # walls a visitor sees: the road stair, the court, the garden
            b.prism(("sitewall", *((STONE, "stone") if e.kind == "retaining" else (CONCRETE, "concrete"))), g, e.z_bot, e.z_top, edges=("sitewall", soft))
            continue
        if e.z_bot < z_low - 0.01:  # foundations and garden walls below the lowest floor: under every view
            b.prism(("found", *((STONE, "stone") if e.kind == "retaining" else (CONCRETE, "concrete"))), g, e.z_bot, min(e.z_top, z_low), edges=("found", soft))
        for lv in order:
            lo, hi = max(e.z_bot, lv.z), min(e.z_top, tops[lv.key])
            if hi - lo < 0.05:
                continue
            inside = lv.footprint.buffer(0.3).contains(g)
            if inside and e.kind != "column":
                continue  # the plans draw this wall
            col = ((0.52, 0.53, 0.54), "concrete") if e.kind == "column" else (CONCRETE, "concrete")
            if not inside:  # stands beside the storey: seen when the storey is closed
                b.prism((f"cols-{lv.key}", *col), g, lo, hi, edges=(f"cols-{lv.key}", soft))
            c = g.centroid
            on_hill = (not inside) and min(gm.finished(c.x + du, c.y + dv) for du in (-0.35, 0, 0.35) for dv in (-0.35, 0, 0.35)) > lv.z + 0.5
            if lo < lv.z + WALL_CUT - 0.05 and not on_hill:  # cut with the walls when the storey is opened
                b.prism((f"colcut-{lv.key}", *col), g, lo, min(hi, lv.z + WALL_CUT), edges=(f"colcut-{lv.key}", soft),
                        top_key=(f"colcut-{lv.key}", (0.16, 0.22, 0.27)))

    # earthwork labels
    for r in gm.regions:
        if r.kind == "stair":
            continue
        c = r.geom.representative_point()
        res = E.integrate(E.site.terrain.surface, E.to_local_poly(r.geom), r.z)
        cut, fill = res.cut_m3 or 0, 0 if r.kind == "pit" else (res.below_plane_m3 or 0)
        bits = ([f"dig {cut:.0f} m³, up to {res.max_cut_m:.1f} m deep"] if cut >= 1 else []) + \
               ([f"fill {fill:.0f} m³, up to {res.max_below_m:.1f} m"] if fill >= 1 else [])
        if bits:
            nm = (r.name.split(" + ")[0] + " pit") if r.kind == "pit" else r.name
            b.label("earthwork", nm.title(), c.x, c.y, max(r.level(c.x, c.y), zn(c.x, c.y)) + 1.0, " · ".join(bits),
                    "dig" if cut > fill else "fill")

    # ------------------------------------------------ people, stair and lift (C14)
    import design as D  # the design's own numbers: the stair, the lift car, the people in it

    def figure(group, u, v, z, h=1.72, k=0, face=0.0):
        """A standing person: legs, hips, body, shoulders, arms, neck, head. face in degrees, 0 = looking south."""
        s = h / 1.72

        def ell(cu, cv, ru, rv):
            g = scale(Point(cu, cv).buffer(1.0, quad_segs=3), ru, rv, origin=(cu, cv))
            return rotate(g, face, origin=(u, v)) if face else g

        shirt, legs, skin = SHIRT[k % len(SHIRT)], TROUSERS[k % len(TROUSERS)], SKIN[k % len(SKIN)]
        for side in (-1, 1):
            b.prism((group, legs), ell(u + side * 0.095 * s, v, 0.075 * s, 0.085 * s), z, z + 0.47 * h)
            b.prism((group, shirt), ell(u + side * 0.24 * s, v, 0.05 * s, 0.058 * s), z + 0.45 * h, z + 0.80 * h)
            b.prism((group, skin), ell(u + side * 0.24 * s, v, 0.042 * s, 0.05 * s), z + 0.41 * h, z + 0.45 * h)
        b.prism((group, legs), ell(u, v, 0.175 * s, 0.105 * s), z + 0.45 * h, z + 0.53 * h)
        b.prism((group, shirt), ell(u, v, 0.18 * s, 0.11 * s), z + 0.52 * h, z + 0.74 * h)
        b.prism((group, shirt), ell(u, v, 0.21 * s, 0.115 * s), z + 0.72 * h, z + 0.82 * h)
        b.prism((group, skin), ell(u, v, 0.05 * s, 0.05 * s), z + 0.82 * h, z + 0.87 * h)
        b.blob((group, skin), u, v, z + 0.925 * h, 0.066 * h, 1.12)
        b.blob((group, (0.22, 0.17, 0.13) if k % 3 else (0.42, 0.30, 0.20)), u, v, z + 0.945 * h, 0.069 * h, 0.9)

    st = D.indoor_stair() if hasattr(D, "indoor_stair") else None
    well = None
    if st:
        su0, sv0, su1, sv1 = st["box"]
        s_fn, s_fs = sv0 + st["rest"], sv1 - st["rest"]
        well = box(su0 + 0.125, sv0 + 0.125, su1 - 0.125, s_fs)  # the hole in a floor for the flights going down
        flights = {f["id"]: f for f in st["flights"]}
        landings = {ld["id"]: ld for ld in st["landings"]}
    sedge = (0.22, 0.24, 0.27, 0.6)

    def draw_flight(group, f, z_cut=None, note=None):
        """One flight as solid steps with a stepped soffit; a handrail on its open (well) side. Cut at z_cut if given."""
        d = 1 if f["v_to"] > f["v_from"] else -1
        lo, hi = f["u"]
        lo, hi = (lo + 0.125, hi) if f["lane"] == "west" else (lo, hi - 0.125)  # the wall takes half its thickness
        ur = hi if f["lane"] == "west" else lo  # the side on the open well
        last = None
        for i in range(1, f["risers"]):
            top = f["z_from"] + i * f["rise"]
            if z_cut is not None and top > z_cut + 1e-6:
                break
            va, vb = f["v_from"] + d * (i - 1) * f["going"], f["v_from"] + d * i * f["going"]
            b.prism((group, STAIR_BODY), box(lo, min(va, vb), hi, max(va, vb)), top - f["rise"] - 0.16, top, edges=(group, sedge),
                    bottom=True, top_key=(group, TREAD, "timber"))
            last = (vb, top)
        if last is None:
            return
        v_end, z_end = (f["v_to"], f["z_to"]) if z_cut is None else last
        a, c = (ur, f["v_from"], f["z_from"]), (ur, v_end, z_end if z_cut is not None else f["z_to"])
        ra, rc = (a[0], a[1], a[2] + 0.95), (c[0], c[1], c[2] + 0.95)
        b.line((group, RAIL), [ra, rc])
        b.line((group, RAIL), [(ra[0], ra[1], ra[2] - 0.04), (rc[0], rc[1], rc[2] - 0.04)])
        for t in (0.0, 0.5, 1.0):
            pu, pv, pz = a[0], a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t
            b.line((group, RAIL), [(pu, pv, pz), (pu, pv, pz + 0.95)])
        b.tri((group, GLASS_CLEAR, "glass"), (a[0], a[1], a[2] + 0.08), (c[0], c[1], c[2] + 0.08), rc, (1, 0, 0))
        b.tri((group, GLASS_CLEAR, "glass"), (a[0], a[1], a[2] + 0.08), rc, ra, (1, 0, 0))
        if z_cut is not None:  # the break line of a plan: this flight goes on up
            n = 6
            zig = [(lo + (hi - lo) * k / n, v_end + (0.09 if k % 2 else -0.09) * d, z_end + 0.03) for k in range(n + 1)]
            b.line((group, (0.70, 0.22, 0.12, 1.0)), zig)
            b.line((group, (0.70, 0.22, 0.12, 1.0)), [(p[0], p[1] + 0.05 * d, p[2]) for p in zig])
            b.sides((group, (0.70, 0.36, 0.26)), box(lo, min(v_end, v_end + 0.02 * d), hi, max(v_end, v_end + 0.02 * d)), z_end - f["rise"] - 0.16, z_end)

    def draw_landing(group, ld, rail_south=False):
        lo, hi = ld["u"]
        v_a, v_b = ld["v"]
        g = box(lo + (0.125 if abs(lo - su0) < 0.01 else 0), v_a + (0.125 if abs(v_a - sv0) < 0.01 else 0),
                hi - (0.125 if abs(hi - su1) < 0.01 else 0), v_b)
        b.prism((group, STAIR_BODY), g, ld["z"] - 0.2, ld["z"], edges=(group, sedge), bottom=True, top_key=(group, TREAD, "timber"))

    def lift_car(group, z, k0=0, walls=0.0, face=0.0):
        """The car floor and the people standing in it; `walls` > 0 draws see-through car walls of that height."""
        if not hasattr(D, "lift_car_rect"):
            return None
        c0, d0, c1, d1 = D.lift_car_rect()
        b.prism((group, STEEL, "metal"), box(c0, d0, c1, d1), z + 0.02, z + 0.07, edges=(group, sedge))
        if walls:
            ring = box(c0, d0, c1, d1).exterior.buffer(0.02, cap_style=2, join_style=2)
            b.prism((group, (0.70, 0.78, 0.84, 0.16), "glass"), ring, z + 0.07, z + walls)
            for zz in (z + 0.07, z + walls):
                b.line((group, RAIL), [(c0, d0, zz), (c1, d0, zz), (c1, d1, zz), (c0, d1, zz), (c0, d0, zz)])
            for pu, pv in ((c0, d0), (c1, d0), (c1, d1), (c0, d1)):
                b.line((group, RAIL), [(pu, pv, z + 0.07), (pu, pv, z + walls)])
        cu, cv = (c0 + c1) / 2, (d0 + d1) / 2
        for i, (du, dv) in enumerate(getattr(D, "LIFT_PEOPLE", [])):
            figure(group, cu + du, cv + dv, z + 0.07, 1.72 if i % 2 == 0 else 1.64, k0 + i, face)
        return c0, d0, c1, d1

    # ------------------------------------------------ the house, floor by floor
    ghost = ("ghost", (0.13, 0.2, 0.25, 0.75))
    edge = (0.16, 0.22, 0.27, 0.55)
    frame_c = (0.97, 0.97, 0.95, 1.0)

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
            for g in E.polys(fp):
                cs = list(g.exterior.simplify(0.01).coords)
                for zz in (lv.z, lv.z + h + 0.3):
                    b.line(ghost, [(u, v, zz) for u, v in cs])
                for u, v in cs[:-1]:
                    b.line(ghost, [(u, v, lv.z), (u, v, lv.z + h + 0.3)])
            # name each floor on its south-east corner, the one every downhill view shows
            cu, cv = max(fp.exterior.coords, key=lambda c: (round(c[0] + c[1], 2), c[0]))
            b.label(sk, lv.title.replace(" + GARDEN", ""), cu, cv, lv.z + h * 0.55, f"floor at {lv.z:.2f} m", "lvl")
        # glazing and doors on the outside
        pfp = prep(fp)
        for kind, u0, v0, u1, v1, wz in ([("win", w.u0, w.v0, w.u1, w.v1, (w.sill, w.head if w.head is not None else max(2.2, w.sill + 0.6)))
                                          for w in lv.windows] +
                                         [(d.kind, d.u - (d.w / 2 if d.axis == "u" else 0), d.v - (d.w / 2 if d.axis == "v" else 0),
                                           d.u + (d.w / 2 if d.axis == "u" else 0), d.v + (d.w / 2 if d.axis == "v" else 0), None)
                                          for d in lv.doors if "ext" in (d.a, d.b)]):
            along_u = abs(v1 - v0) < 1e-6
            n = (0, 1) if along_u else (1, 0)
            m = ((u0 + u1) / 2, (v0 + v1) / 2)
            if pfp.contains(Point(m[0] + n[0] * 0.3, m[1] + n[1] * 0.3)):
                n = (-n[0], -n[1])
            zb, zt, col = {"win": (0.9, 2.2, GLASS), "slide": (0.05, 2.3, GLASS), "glass": (0.05, 2.3, GLASS),
                           "door": (0.0, 2.2, (0.45, 0.33, 0.24)), "shutter": (0.0, 2.5, (0.36, 0.38, 0.40))}[kind]
            if wz is not None:  # C13: each window at its own sill and head
                zb, zt = wz
            o = E.EXT_OUT + 0.02
            p0, p1 = (u0 + n[0] * o, v0 + n[1] * o), (u1 + n[0] * o, v1 + n[1] * o)
            a, c = (*p0, lv.z + zb), (*p1, lv.z + zb)
            e, f = (*p1, lv.z + zt), (*p0, lv.z + zt)
            fk = (sk, col, "window" if col == GLASS else ("metal" if kind == "shutter" else "timber"))
            b.tri(fk, a, c, e, (n[0], n[1], 0))
            b.tri(fk, a, e, f, (n[0], n[1], 0))
            if col == GLASS:  # a light frame, a lighter band of sky in the glass, and a mullion in wide glass
                b.line((sk, frame_c), [a, c, e, f, a])
                if math.hypot(u1 - u0, v1 - v0) > 1.5:
                    mm = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    b.line((sk, frame_c), [(*mm, lv.z + zb), (*mm, lv.z + zt)])
            else:
                b.line((sk, edge), [a, c, e, f, a])

    def furniture_pieces(f, room, k):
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
            return [(g, 0.0, 0.28, WOOD_DARK, None), (g.buffer(-0.03), 0.28, 0.50, LINEN, BLANKET[k % len(BLANKET)])]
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
    for lv in order:
        key = lv.key
        fp = lv.footprint
        sk, pk, tk = f"shell-{key}", f"plan-{key}", f"terr-{key}"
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
        b.prism((pk, (0.95, 0.94, 0.91), "plaster"), E.walls(lv), lv.z, lv.z + WALL_CUT, top_key=(pk, (0.16, 0.22, 0.27)))
        # windows: the wall under the sill, and the glass up to the cut; glazed doors as glass
        solid_walls = E.walls(lv, cuts=False)
        for w in lv.windows:
            part = E.win_cut(w).intersection(solid_walls)
            if part.is_empty:
                continue
            sill = min(max(w.sill, 0.0), WALL_CUT)
            if sill > 0.02:
                b.prism((pk, (0.95, 0.94, 0.91), "plaster"), part, lv.z, lv.z + sill, top_key=(pk, (0.80, 0.82, 0.82) if sill < WALL_CUT else GLASS))
            if sill < WALL_CUT - 0.02:
                thin = (box(w.u0, w.v0 - 0.03, w.u1, w.v0 + 0.03) if abs(w.v1 - w.v0) < 1e-6 else box(w.u0 - 0.03, w.v0, w.u0 + 0.03, w.v1))
                b.prism((pk, GLASS_CLEAR, "glass"), thin, lv.z + sill, lv.z + WALL_CUT)
                cs = list(thin.exterior.coords)
                b.line((pk, (0.2, 0.3, 0.36, 0.9)), [(u, v, lv.z + WALL_CUT) for u, v in cs])
        for d in lv.doors:
            if d.kind not in ("slide", "glass", "screen") or (d.kind == "slide" and "ext" not in (d.a, d.b)):
                continue
            thin = box(d.u - d.w / 2, d.v - 0.025, d.u + d.w / 2, d.v + 0.025) if d.axis == "u" else box(d.u - 0.025, d.v - d.w / 2, d.u + 0.025, d.v + d.w / 2)
            b.prism((pk, GLASS_CLEAR, "glass"), thin, lv.z + 0.02, lv.z + WALL_CUT)
            b.line((pk, (0.2, 0.3, 0.36, 0.9)), [(u, v, lv.z + WALL_CUT) for u, v in thin.exterior.coords])
        cores = unary_union([r.geom for r in lv.rooms if r.kind in ("stair", "lift")])
        outdoor = unary_union([t.geom for t in lv.terraces] or [Polygon()])

        def room_at(p, lv=lv):
            return next((r for r in lv.rooms if r.geom.contains(p)), None)

        fedge = (0.3, 0.33, 0.36, 0.45)
        shapes = [f for f in lv.furniture if f.style in FURN and f.geom.geom_type == "Polygon" and f.geom.area >= 0.02
                  and not cores.contains(f.geom.centroid)]
        hosts = []  # (shape, top height): what a fixture can stand on
        for k, f in enumerate(shapes):
            if f.style == "fixture":
                continue
            c = f.geom.centroid
            grp = tk if (outdoor.contains(c) and not fp.contains(c)) else pk
            pieces = furniture_pieces(f, room_at(c), k)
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
        for k, r in enumerate(r for r in lv.rooms if r.kind in ("kitchen", "day")):
            spot = free_spot(lv, r)
            if spot:
                figure(pk, spot[0], spot[1], lv.z + 0.02, 1.72 if k % 2 == 0 else 1.62, k + 1, face=35.0 * k)
                if r.geom.area > 30:
                    spot2 = free_spot(lv, r, margin=1.1)
                    if spot2 and math.dist(spot, spot2) > 0.8:
                        figure(pk, spot2[0], spot2[1], lv.z + 0.02, 1.18, k + 3, face=-60.0)
        # the lift car with the people in it
        if any(r.kind == "lift" for r in lv.rooms):
            lift_car(pk, lv.z, k0=order.index(lv))
        # the stair: the flight going up, cut with the walls; the flights going down, whole (stmt-056)
        if st:
            if key in above_of:
                draw_flight(f"st-{key}-up", flights[f"{key}-up-1"], z_cut=lv.z + WALL_CUT)
            if key in below_of:
                kb = below_of[key].key
                draw_flight(f"st-{key}-dn", flights[f"{kb}-up-1"])
                draw_flight(f"st-{key}-dn", flights[f"{kb}-up-2"])
                draw_landing(f"st-{key}-dn", landings[f"rest-{kb}"])
            if key not in above_of:  # top floor: a guard where the east lane is open to the flight below
                east = next(f for f in st["flights"] if f["lane"] == "east")["u"]
                ga, gb = (east[0], s_fs, lv.z + 0.02), (east[1] - 0.125, s_fs, lv.z + 0.02)
                b.line((f"st-{key}-dn", RAIL), [(ga[0], ga[1], ga[2] + 1.05), (gb[0], gb[1], gb[2] + 1.05)])
                b.tri((f"st-{key}-dn", GLASS_CLEAR, "glass"), ga, gb, (gb[0], gb[1], gb[2] + 1.05), (0, 1, 0))
                b.tri((f"st-{key}-dn", GLASS_CLEAR, "glass"), ga, (gb[0], gb[1], gb[2] + 1.05), (ga[0], ga[1], ga[2] + 1.05), (0, 1, 0))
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
            if t.kind not in SLAB:
                continue
            thick = 0.22 if t.kind == "terrace" else 0.06
            top = t.z + 0.08  # just proud of the roof slab it lies on
            b.prism((tk, SLAB[t.kind], SLAB_MAT[t.kind]), t.geom, t.z - thick, top, edges=(tk, edge), bottom=True)
            if t.name:
                c = t.label_at if (t.label_at and t.geom.contains(Point(t.label_at))) else \
                    (t.geom.representative_point().x, t.geom.representative_point().y)
                b.label(tk, t.name.title(), c[0], c[1], t.z + 1.5, t.note or f"{t.geom.area:.0f} m²", "terr")
            if t.kind == "green":
                continue
            others = unary_union([fp] + [o.geom for o in lv.terraces if o is not t and (o.kind in SLAB or abs(o.z - t.z) < 0.3)])
            for seg in free_edges(t.geom, others):
                cs = list(seg.coords)
                for (ua, va), (ub, vb) in zip(cs, cs[1:]):
                    a, c2 = (ua, va, top), (ub, vb, top)
                    e, f2 = (ub, vb, top + 1.05), (ua, va, top + 1.05)
                    b.tri((tk, (0.62, 0.80, 0.86, 0.32), "glass"), a, c2, e, (0, 0, 1))
                    b.tri((tk, (0.62, 0.80, 0.86, 0.32), "glass"), a, e, f2, (0, 0, 1))
                    b.line((tk, (0.2, 0.3, 0.36, 0.9)), [f2, e])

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
        for f in st["flights"]:
            draw_flight("core", f)
            west = f["lane"] == "west"
            b.label("core", f"{f['risers']} steps of {f['rise'] * 100:.1f} cm", su0 - 1.5 if west else su1 + 1.3,
                    s_fs - 0.4 if west else s_fn + 0.7, (f["z_from"] + f["z_to"]) / 2 + (0.2 if west else 0.75),
                    f"each {f['going'] * 100:.0f} cm deep · {'west' if west else 'east'} side, climbing {'south' if west else 'north'}", "st")
        for kid, ld in landings.items():
            if kid.startswith("rest-"):
                draw_landing("core", ld)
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

    # garden things: names, rails at drops, trees, people
    for lv in levels.values():
        for t in lv.terraces:
            if t.kind in E.GROUND_KINDS and t.name:
                c = t.label_at if (t.label_at and t.geom.contains(Point(t.label_at))) else \
                    (t.geom.representative_point().x, t.geom.representative_point().y)
                b.label("garden", t.name.title(), c[0], c[1], t.z + 1.5, f"{t.geom.area:.0f} m² · {t.z:.2f} m", "terr")
            if t.kind == "paved":
                for seg in free_edges(t.geom, built):
                    cs = list(seg.coords)
                    for (ua, va), (ub, vb) in zip(cs, cs[1:]):
                        mid = ((ua + ub) / 2, (va + vb) / 2)
                        d = math.hypot(ub - ua, vb - va)
                        n = ((vb - va) / d, -(ub - ua) / d)
                        out = (mid[0] + n[0] * 0.2, mid[1] + n[1] * 0.2)
                        if t.geom.contains(Point(out)):
                            out = (mid[0] - n[0] * 0.2, mid[1] - n[1] * 0.2)
                        if gm.finished(*out) > t.z - 0.6:
                            continue
                        a, c2, e, f2 = (ua, va, t.z), (ub, vb, t.z), (ub, vb, t.z + 1.05), (ua, va, t.z + 1.05)
                        b.tri(("garden", (0.62, 0.80, 0.86, 0.32), "glass"), a, c2, e, (0, 0, 1))
                        b.tri(("garden", (0.62, 0.80, 0.86, 0.32), "glass"), a, e, f2, (0, 0, 1))
                        b.line(("garden", (0.2, 0.3, 0.36, 0.9)), [f2, e])
            trees = E.tree_spots(t.geom) if (t.kind == "bank" or t.kind == "lawn") else []
            for k, (u, v) in enumerate(trees):
                z = zn(u, v) if t.kind == "bank" else t.z
                b.prism(("trees", (0.42, 0.32, 0.24)), Point(u, v).buffer(0.13, quad_segs=2), z, z + 2.2)
                r = 1.3 if k % 2 == 0 else 1.1
                c1, c2 = ((0.36, 0.54, 0.30), (0.44, 0.62, 0.34)) if k % 2 == 0 else ((0.32, 0.50, 0.29), (0.40, 0.58, 0.33))
                b.blob(("trees", c1, "leaf"), u, v, z + 3.0, r)
                b.blob(("trees", c2, "leaf"), u + 0.35, v - 0.25, z + 3.7, r * 0.72)
                b.blob(("trees", c1, "leaf"), u - 0.45, v + 0.3, z + 3.4, r * 0.62)
            if t.kind == "bank":
                c = trees[0] if trees else t.geom.representative_point().coords[0]
                b.label("garden", t.name.title(), c[0], c[1], zn(*c) + 5.2, t.note, "terr")
            # people on the lawns and the courts, clear of the trees
            if t.kind in ("lawn", "court") and t.geom.area >= 15:
                keep = t.geom.buffer(-0.9).difference(unary_union([Point(p).buffer(1.7) for p in trees] or [Polygon()]))
                keep = keep.difference(built.buffer(0.3))
                parts = sorted(E.polys(keep), key=lambda g: -g.area)
                if parts:
                    p = parts[0].representative_point()
                    k = int(t.geom.area) % 5
                    figure("people", p.x, p.y, t.z, 1.72, k, face=20.0 * k)
                    if t.kind == "lawn" and t.geom.area >= 40:
                        q = parts[0].buffer(-0.8)
                        q = q.difference(Point(p.x, p.y).buffer(1.6)) if not q.is_empty else q
                        if not q.is_empty:
                            c = q.representative_point()
                            figure("people", c.x, c.y, t.z, 1.18, k + 2, face=-40.0)
    # people standing on slabs
    for lv in levels.values():
        for t in lv.terraces:
            if t.kind in ("terrace", "deck") and t.geom.area > 30:
                c = t.geom.representative_point()
                figure(f"terr-{lv.key}", c.x + 0.8, c.y, t.z + 0.08, 1.70, int(t.geom.area) % 6, face=15.0)

    def pack(d):
        out = []
        for key, arr in d.items():
            if not arr:
                continue
            g, col = key[0], key[1]
            item = {"g": g, "c": col if isinstance(col, str) else [round(x, 3) for x in col], "p": arr}
            if len(key) > 2:
                item["m"] = key[2]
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
    return {
        "tris": pack(b.tris), "lines": pack(b.lines), "labels": b.labels,
        # grid north in model axes (x = u, z = v)
        "north": [round(math.cos(math.radians(u_bearing)), 4), round(-math.sin(math.radians(u_bearing)), 4)],
        "zrange": [1664.5, 1678.2], "z0": Z0, "code": opt.code, "core": core, "focus": focus,
        "stats": {"triangles": sum(len(a) for a in b.tris.values()) // 9},
    }, drawn
