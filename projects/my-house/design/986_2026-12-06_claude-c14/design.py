"""C14: C13 with a bigger lawn, an open lower stair and a way round the south-east corner (stmt-056).

What C14 changes in C13, and why (every other line of C13 stands; C13's own notes follow below):
- Garden: the 4.2 m² paved path across the upper lawn and the planting bed beside it are grass. Nothing else in the garden moves:
  a bigger lawn needs one of the owner's rules to give way (the page asks which). Tried and dropped: the lawn stair beside the
  garden terrace (2 m² more lawn, 13 m more counted wall, 1 m³ more digging). The east garden wall stays 1.4 m inside the east
  boundary: the 1 m strip of rule 4.7 is the owner's to give up ("why didn't you push it all the way down to the eastern edge?").
- Main floor: the east balcony runs 1.2 m round the south-east corner, and a 1.2 m walkway along the living room's south wall
  crosses the pergola bay to the south terrace ("I don't know why the South Terrace and East Balcony are not connected").
  The first draw of C14 stopped at the pergola's open slats, which are not a floor; the owner's question about the pergola
  (stmt-058) showed it.
- Lower floor: the stair's landing is the full width of the stair box and opens 2.15 m onto the hall, which reaches west to
  meet it ("the stairs are just somewhere very hard to find ... very dark ... in the back"). The laundry moves into the old
  store's place; the store behind the laundry is gone (rule 6.13).
- Road level: the first 2 m of the entrance hall are a covered entrance porch (4.2 m² less floor), so the house's halls, stairs
  and lift take no more floor than in C13.
- Lift: the real car (1.10 x 1.40 m) and four people are drawn in it ("how many people can be inside the lift?").
- Stair: one calculation, indoor_stair(), feeds the plans, the checks and the 3D model.

C13: C12 with every toilet at a window to the outside (stmt-032).

Frame as in C08-C12: u = metres east along the north boundary (downhill), v = metres south.
Owner levels kept: road 1677.50, main 1673.60, lower 1670.00, lawn 1667.60.

Three toilets of C12 had no window: the main floor's WC (under the garage), the lower family WC (against the
earth on the west) and the grandparents' ensuite (against the earth on the north). What C13 changes, and why
(every other line of C12 stands):
- Main floor: the guest WC moves to the south end of the entry, on the south façade beside the porch (stmt-032).
  The floor has no second shower (stmt-040) and no wudu room, lobby or pantry (stmt-042, stmt-043): nothing is dug
  under the garage north of the hall. Tall larder cupboards stand in the kitchen and the hall; the wudu is a low
  tap at the shower bench of the family bathroom and of the master ensuite.
- Road level: the WC + shower is gone (stmt-043); its place is a small flat roof over the main floor's guest WC.
- Stair (stmt-040): windows in the north wall at both half-landings and one to the east over the green roof;
  no wall between the flights on the main floor; a chandelier in the void over the upper half-landing.
- Lower floor: one family bathroom (WC, shower, two basins) in the south-west corner with two high windows
  above the court stair (stmt-040: every place with running water has a window). The laundry stands where
  the bathroom was. The place for a water tank, if one is needed, is in the garage (rule 6.10).
- Lower floor, grandparents: the ensuite moves to the east wall, between their bedroom and the lounge; the old
  ensuite becomes their dressing room. The beds stand 1.5 m apart on the north wall.

Real walls as in C11: exterior 0.40 m (0.45 m against earth), partitions 0.12 m, dense acoustic walls 0.20 m,
stair core 0.25 m RC, lift shaft 0.20 m RC. Room sizes are clear sizes.
"""

from __future__ import annotations

import math

from engine import (
    ENVELOPE,
    PARCEL,
    Door,
    Level,
    Option,
    R,
    Room,
    Shape,
    Terrace,
    Win,
    armchair,
    basin,
    bed,
    car,
    coffee,
    counter,
    desk,
    flat,
    lockers,
    rect,
    shower,
    sofa,
    sofa_l,
    table_chairs,
    wardrobe,
    wc,
)
from shapely.affinity import rotate, scale
from shapely.geometry import LineString, Point, Polygon
from structure import Element, Flight, OutdoorStair

Z_ROAD, Z_MAIN, Z_LOWER = 1677.50, 1673.60, 1670.00
Z_LAWN = 1667.60  # owner question Q4: default lawn level (CONSOLIDATED §4c)
Z_FORE = 1677.47  # forecourt at the shutters and the road door (C11-WAT-01: threshold <= 20 mm)
Z_COURT = Z_MAIN
Z_TLOW = 1669.98
STAIR = (6.8, 1.1, 9.4, 7.3)  # owner's dog-leg with REST 1.40 at north, flights 1.2 m, same box on every floor
LIFT_N = 5.25  # north wall of the lift shaft (C13, stmt-054: a standard lift; C11-C12 had 4.5 for a stretcher car)
LIFT = (9.4, LIFT_N, 11.4, 7.3)  # clear about 1.80 x 1.89 m inside 0.20 m RC walls: a standard 630 kg car of about 1.1 x 1.4 m for a wheelchair and one helper
EAST = 18.0  # living and lounge east wall, main and lower on one line (C11-STR-05)
EAST_N = 16.6  # master and grandparents: the north-east corner of both floors steps back 1.4 m (C12)
BALC = 20.40  # east balcony edge: 2.15 m from the wall face, edge beam and columns on u 20.25 (C12: a table fits)
BALC_M = 18.95  # master balcony edge in the north-east recess: 2.1 m from the wall face, columns on u 18.8
BALC_S = 14.2  # C14 (stmt-056): the east balcony runs 1.2 m round the south-east corner; a walkway of the same depth crosses the pergola bay to the south terrace
TERR = 20.25  # garden terrace edge, under the balcony columns: RC wall founded at ~1666.5 (C11-GEO-03)
TERR_N = 8.3  # the terrace starts here; north of it the upper lawn lies level with the lounge
UP_E = 22.0  # east edge of the upper lawn (garden wall GW-22)
LAWN_N = 0.5  # north edge of both lawns: garden wall and channel drain 0.5 m inside the north boundary
STAIR_E = UP_E + 1.45  # lawn stair: it runs north along the east face of the garden wall GW-22 (1.30 m clear, as in C11)
PLAT_S = TERR_N + 1.5  # stair head: a 1.5 m deep platform between the garden terrace and the stair
STAIR_N = TERR_N - 5.68  # foot of the lawn stair, in the wide part of the main lawn (C12 review)
LAWN_S = 17.27  # south edge of the main lawn, in line with the court stair band
SOUTH_LOW = 15.75  # lower south wall: outer face 16.00, leaving 1.42 m for the court-to-garden stair
SOUTH_MAIN = 13.0
_ENV_E = sorted(ENVELOPE.exterior.coords[:-1], key=lambda c: -c[0])[:2]  # the two east corners of the envelope
QIBLA = 204.64  # degrees true, computed from the owner-supplied point (inferred; CRS unconfirmed)
RISER_W = (4.75, 8.84, 5.5, 9.44)  # SH-W: wet stacks, rising main, extracts, radon pipe (moved, see CORRECTIONS)
RISER_K = (4.85, 12.25, 5.45, 12.85)  # SH-K: hood duct, kitchen waste, heating, mains (C11-MEP-02)
RISER_E = (11.0, 2.4, 11.4, 3.0)  # SH-E: in the master ensuite's wall; on the lower floor it passes through the dressing room (C13)
ENS_W = 13.15  # west wall of the grandparents' ensuite on the east wall (C13)
LAU_E = 7.25  # C14: east wall of the laundry; the hall reaches west to here and meets the stair's full-width landing
COLS_S = (4.6, 6.8, 11.1, 15.4, 18.0)  # continuous 0.35 m columns on the south façade line v 13.0 (C11-STR-03)
Z_WALK = 1669.98  # garden walk level with the loggia and garden terrace; slot channel and tanking at the bedroom wall (fix round)
GRID_U = (0.0, 2.0, 4.6, 6.8, 9.4, 11.4, 12.6, 15.4, 18.0)
GRID_V = (1.1, 4.5, 6.2, 7.3, 9.5, 10.95, 13.0, 15.75)


def env_east(v: float) -> float:
    """u of the east edge of the buildable envelope at height v."""
    (ua, va), (ub, vb) = sorted(_ENV_E, key=lambda c: c[1])
    return ua + (ub - ua) * (v - va) / (vb - va)


def lawn_edge(v: float) -> float:
    """East edge of the main lawn: the inner face of the east garden wall GW-E, 0.40 m inside the envelope.

    C14 keeps it there. The owner asked why the lawn does not reach the east boundary (stmt-056): the site record keeps a 1 m strip
    free along it and rule 4.7 puts nothing in that strip, so moving the wall is the owner's decision (see the page), not drawn.
    """
    return env_east(v) - 0.40


def qibla_dir() -> tuple[float, float]:
    """Unit vector of the qibla in the design frame (u, v)."""
    import engine as E

    rel = math.radians(QIBLA - (E.U_BEARING + E.TRUE_NORTH))  # angle from +u, clockwise on the compass = towards +v
    return math.cos(rel), math.sin(rel)


def prayer_mats(cu: float, cv: float, n: int = 2) -> list[Shape]:
    """Mats 0.8 x 1.25 m with their long axis on the qibla, side by side, centred on (cu, cv)."""
    qu, qv = qibla_dir()
    ang = math.degrees(math.atan2(qv, qu))
    out = []
    for i in range(n):
        off = (i - (n - 1) / 2) * 0.95
        c = (cu - qv * off, cv + qu * off)
        m = R(c[0] - 0.625, c[1] - 0.4, c[0] + 0.625, c[1] + 0.4)
        out.append(Shape(rotate(m, ang, origin=c), "mat"))
    return out


def minus(poly, *holes):
    for h in holes:
        poly = poly.difference(h)
    return poly


def LS(*pts):
    return LineString(pts)


def stair_plan(key: str) -> list[Shape]:
    """The indoor stair on the plan of one floor, drawn from indoor_stair(): every tread, the well, and an arrow that points UP
    each flight with the number of steps. On the lower floor only the east lane exists; the west lane there is the store under
    the flight above."""
    st = indoor_stair()
    u0, v0, u1, v1 = STAIR
    fn, fs = v0 + st["rest"], v1 - st["rest"]
    west, east = (u0, u0 + st["lane_w"]), (u1 - st["lane_w"], u1)
    lanes = [east] if key == "lower" else [west, east]
    out = []
    for a, b in lanes:
        for k in range(STAIR_RISERS):
            y = fn + (fs - fn) * k / (STAIR_RISERS - 1)
            out.append(Shape(LS((a, y), (b, y)), "stair"))
    out.append(Shape(R(west[1], fn, east[0], fs), "bench"))  # the well between the lanes: balustrades on both sides
    up = {"lower": Z_MAIN - Z_LOWER, "main": Z_ROAD - Z_MAIN}.get(key)
    dn = {"main": Z_MAIN - Z_LOWER, "road": Z_ROAD - Z_MAIN}.get(key)
    if up:  # east lane: up to the north
        c = (east[0] + east[1]) / 2
        out.append(Shape(LS((c, fs - 0.15), (c, fn + 0.35)), "arrow"))
        out.append(Shape(Point(c, fs + 0.4), "text", "UP"))
        out.append(Shape(Point(c, fs + 0.75), "text", f"24 × {up / 24 * 100:.1f} cm".replace(".0 cm", " cm")))
    if dn:  # west lane: down to the north
        c = (west[0] + west[1]) / 2
        out.append(Shape(LS((c, fn + 0.35), (c, fs - 0.15)), "arrow"))  # the arrow points up the flight, towards this floor
        out.append(Shape(Point(c + 0.1, fs + 0.4), "text", "DOWN"))
        out.append(Shape(Point(c + 0.1, fs + 0.75), "text", f"24 × {dn / 24 * 100:.1f} cm".replace(".0 cm", " cm")))
    if key == "lower":
        out.append(Shape(Point((east[0] + east[1]) / 2, v0 + st["rest"] / 2), "text", "REST 1.40"))
    else:
        out.append(Shape(Point((u0 + u1) / 2, v0 + st["rest"] / 2), "text", "REST 1.40"))
    return out


def lift_plan() -> list[Shape]:
    """The lift on a plan: the real car inside the shaft and the people of LIFT_PEOPLE standing in it (stmt-056)."""
    a0, b0, a1, b1 = lift_car_rect()
    cu, cv = (a0 + a1) / 2, (b0 + b1) / 2
    out = [Shape(R(a0, b0, a1, b1), "lift"), Shape(LS((a0 + 0.1, b1 + 0.08), (a1 - 0.1, b1 + 0.08)), "baffle")]
    for du, dv in LIFT_PEOPLE:
        body = scale(Point(cu + du, cv + dv).buffer(0.5), 0.52, 0.32)  # shoulders 0.52 m wide, 0.32 m deep
        out += [Shape(body, "furn"), Shape(Point(cu + du, cv + dv).buffer(0.10), "fixture")]
    return out


# ---------------------------------------------------------------- road level
def road_level() -> Level:
    rw = R(*RISER_W)
    rooms = [
        Room("garage", "GARAGE · 2 CARS + WORKBENCH", "garage", minus(R(0.0, 1.1, 6.8, 9.5), rw), label_at=(2.9, 4.95)),
        Room("riser-w", "", "riser", rw, show_dims=False, small=True),
        Room("stair-r", "STAIR", "stair", R(*STAIR), show_dims=False),
        Room("lift-r", "LIFT", "lift", R(*LIFT), show_dims=False, small=True, label_at=(10.4, 7.66)),
        Room("lobby-r", "CORE LOBBY", "hall", R(6.8, 7.3, 12.6, 9.5), label_at=(11.75, 8.95), show_dims=False, small=True),
        # C14: the hall starts on the line of the main floor's west wall (u 2.0); the 2 m west of it is a covered entrance porch
        Room("hall-r", "ENTRANCE HALL", "hall", minus(R(2.0, 9.5, 9.4, 11.6), R(4.4, 11.3, 9.4, 11.6)), label_at=(5.2, 10.7)),
        Room("plant", "PLANT ROOM", "service", minus(R(4.4, 11.3, 9.4, 13.0), R(*RISER_K)), small=True, label_at=(7.0, 11.75)),
        Room("riser-k", "", "riser", R(*RISER_K), show_dims=False, small=True),
        Room("office", "QUIET OFFICE", "study", R(9.4, 9.5, 12.6, 13.0), label_at=(11.0, 11.6)),
    ]
    doors = [
        Door("garage", "ext", 0.0, 3.075, 3.35, "v", "shutter"),  # aligned with the car lanes (fix round, VEH-N02)
        Door("garage", "ext", 0.0, 7.025, 3.35, "v", "shutter"),
        Door("hall-r", "ext", 2.0, 10.6, 1.0, "v", "door", swing=1, hinge=-1),
        # C11-VEH-01: fire door moved to v 8.35-9.35, swinging into the garage, hinged at v 9.35
        Door("garage", "lobby-r", 6.8, 8.85, 1.0, "v", "fire", swing=-1, hinge=1),
        # C11-VEH-04 (rule 2.4): full-height glazed screen with a 1.0 m self-closing glass door across the stair mouth
        Door("lobby-r", "stair-r", 8.1, 7.3, 2.6, "u", "screen"),
        Door("lobby-r", "lift-r", 10.4, 7.3, 0.9, "u", "glass"),
        Door("hall-r", "lobby-r", 8.1, 9.5, 2.4, "u", "open"),
        Door("lobby-r", "ext", 12.6, 8.4, 1.0, "v", "glass"),
        Door("lobby-r", "office", 10.45, 9.5, 0.9, "u", "door", swing=1, hinge=-1),
        Door("hall-r", "plant", 6.4, 11.3, 1.2, "u", "door", swing=-1, hinge=1),
        Door("office", "ext", 12.6, 11.9, 1.8, "v", "slide"),
    ]
    windows = [
        Win(9.7, 13.0, 10.8, 13.0),  # office
        Win(2.6, 11.6, 3.8, 11.6),  # entrance hall: a south window over the small roof, where the WC's door was (C13, stmt-043)
        # stmt-040: the stair's windows. North wall, over the upper half-landing (1675.55): 1.4 m wide, from 0.95 m above
        # the landing to 2.6 m above the road floor; obscured and fixed, because the boundary is 0.85 m away
        Win(7.4, 1.1, 8.8, 1.1, sill=-1.0, head=2.6),
        Win(9.4, 1.7, 9.4, 4.1, sill=0.9, head=2.5),  # east wall, over the green roof: morning sun into the stair's void
    ]
    furniture = flat(
        # C11-VEH-01/02: cars between u 0.55 and 5.54; aisle u 5.54-6.74 clear; LC300 in bay 2
        car(0.55, 2.15, 4.75, 1.98, "CAR 1"), car(0.56, 5.90, 4.98, 1.98, "LC300"),
        rect(5.54, 1.25, 6.74, 8.84, "aisle"), Shape(Point(6.14, 4.0), "text", "AISLE 1.2"),
        rect(0.6, 8.84, 3.05, 9.44, "bench"), Shape(Point(1.85, 8.6), "text", "WORKBENCH 2.4 m · BIKES ABOVE"),
        # rule 6.10 (stmt-034, stmt-035): if the house needs a water tank, it stands here, at garage level, beside the rising main in
        # riser SH-W: one slim 1.5 m3 tank (0.7 x 1.15 x 1.9 m) and its pump, in a tray with a gully; it leaves through the shutter
        rect(3.55, 8.74, 4.7, 9.44, "fixture", "TANK"), rect(3.1, 9.04, 3.5, 9.44, "fixture", "P"),
        Shape(Point(3.6, 8.5), "text", "WATER TANK, IF NEEDED"),
        rect(1.0, 1.25, 3.4, 1.55, "dash"), Shape(Point(2.2, 1.75), "text", "TYRES (HIGH)"),
        Shape(Point(6.72, 5.0).buffer(0.08), "dash"), Shape(Point(6.3, 5.3), "text", "EV"),
        lockers(2.9, 9.55, 6.5, 10.0, 6), Shape(Point(4.7, 10.25), "text", "6 LOCKERS · SHOES"),
        stair_plan("road"), lift_plan(),
        desk(9.55, 11.95, 11.45, 12.8, (10.5, 11.6)), rect(11.6, 9.6, 12.45, 11.4, "dash"),
        Shape(Point(12.0, 10.5), "text", "FOLD BED"),
        rect(5.6, 12.2, 6.3, 12.85, "fixture", "B"), Shape(Point(6.9, 12.5).buffer(0.32), "fixture", "CYL"),
        rect(7.4, 12.25, 8.6, 12.85, "fixture", "MVHR"), rect(8.7, 12.4, 9.3, 12.85, "fixture"),
        Shape(Point(7.3, 11.6), "text", "0.9 m CLEAR · BUNDED FLOOR · OWN FLUE"),
        rect(14.2, 6.6, 17.6, 7.2, "dash"), Shape(Point(15.9, 7.5), "text", "PLANTERS"),
        Shape(LS((12.6, 7.3), (12.6, 6.2), (EAST, 6.2)), "guard"), Shape(Point(14.0, 5.9), "text", "1.1 m GUARD · LOCKED GATE"),
        Shape(Point(8.1, 2.9), "text", "VOID OVER THE HALF-LANDING · 1.1 m GUARDS"),
        Shape(Point(8.1, 1.8).buffer(0.32), "dash"), Shape(Point(8.1, 2.3), "text", "CHANDELIER"),
        rect(0.0, 0.05, 2.4, 1.05, "dash"), Shape(Point(1.2, 0.55), "text", "BINS"),
        rect(2.6, 0.1, 3.4, 0.7, "dash"), Shape(Point(3.0, 0.4), "text", "LPG"),
        Shape(LS((bline(11.6, 0.15), 11.6), (bline(17.27, 0.15), 17.27)), "guard"),
        Shape(Point(-8.4, 13.4), "text", "RC PARAPET +0.7 m + RAIL"),
        rect(bline(11.6, 0.3) + 0.05, 9.95, bline(11.6, 0.3) + 1.65, 11.55, "dash"), Shape(Point(-5.0, 10.3), "text", "REFUGE · 2 BOLLARDS · SLIDING GATE"),
        rect(7.6, 9.6, 9.0, 11.5, "dash"), Shape(Point(8.3, 11.0), "text", "ROOFLIGHT"),
        Shape(Point(-1.6, 11.0), "text", "ADDRESS · INTERCOM"), rect(0.0, 9.5, 2.0, 11.6, "dash"), Shape(Point(1.0, 11.25), "text", "ROOF OVER"),
    )
    deck = R(12.6, 6.2, EAST, 13.0)
    green = Polygon([(9.4, 1.1), (EAST_N, 1.1), (EAST_N, 6.2), (12.6, 6.2), (12.6, 7.3), (11.4, 7.3), (11.4, LIFT_N), (9.4, LIFT_N)])
    fore = Polygon([(0.0, 1.1), (0.0, 11.6), (-6.35, 11.6), (-0.6, 1.1)]).intersection(PARCEL)
    # suspended deck where fill would exceed 1 m, and over the whole strip v 8.6-11.6 behind W1 (fix round, GEO-05)
    split = Polygon([(-0.2, 5.6), (0.0, 5.6), (0.0, 11.6), (-6.35, 11.6), (bline(8.6, 0.0), 8.6), (-1.65, 8.6)])
    terraces = [
        Terrace("deck-r", "ROOF TERRACE", deck, Z_ROAD - 0.02, "deck", label_at=(15.3, 10.6)),
        Terrace("green-r", "GREEN ROOF", green, Z_ROAD - 0.02, "green", label_at=(14.6, 3.6),
                note="extensive, maintenance only, guarded"),
        # stmt-043: the road-level WC + shower is gone; a small flat roof over the main floor's guest WC, not walked on
        Terrace("roof-wc", "", R(2.0, 11.6, 4.4, 13.0), Z_ROAD - 0.02, "green", note="flat roof over the guest WC"),
        # C14: covered entrance porch on the slab over the main floor's porch; the front door stands 2 m back from the forecourt
        Terrace("porch-r", "ENTRANCE PORCH", R(0.0, 9.5, 2.0, 11.6), Z_FORE, "terrace", label_at=(1.0, 10.2), note="covered"),
        Terrace("fore", "FORECOURT", fore.difference(split), Z_FORE, "court", label_at=(-2.6, 5.0)),
        Terrace("fore-deck", "", fore.intersection(split), Z_FORE, "deck", note="suspended deck"),
    ]
    notes = [
        "Front door on the west side, 2 m back from the forecourt in a covered entrance porch: dry while you find the key, and the door is out of the wind. It opens straight into the entrance hall; the hall ends on the lit core lobby, the stair behind a glazed safety screen, and the roof terrace beyond. The porch was the first 2 m of C13's hall, which held only the door's swing.",
        "The stair's void is lit from two sides: a tall north window over the half-landing (obscured glass, 1.4 m wide, about 3.5 m high) and an east window over the green roof for the morning sun. A chandelier hangs in the void over the half-landing, seen from this lobby and from the main floor's hall (5.3).",
        "Groceries: garage → fire door → core lobby → lift is a 4.4 m walk, all indoors (rule 5.1). The 1.2 m unloading aisle along the east side stays clear.",
        "Two 3.35 m shutters lined up with the two car lanes; reverse in, drive out. LC300 in bay 2. A 2.4 m workbench along the back wall, bikes hung above it; beside it the place for one water tank and its pump, if the house needs one (6.10). The east half of the garage stands on the main-floor walls; the west half spans between foundation walls over the hill, which is left undug.",
        "No WC at this level (stmt-043): the nearest is the guest WC one floor down, by the stair or the lift. The entrance hall has a south window over the small roof where the WC stood. Plant room 5.0 × 1.7 m (boiler with its own flue, cylinder, MVHR) with a 1.2 m door; a water tank, if the main proves unreliable, stands in the garage beside the rising main and leaves through the shutter.",
        "Office 3.2 × 3.5 m on the roof terrace, walls on the grid lines u 9.4 / 12.6 and v 13.0.",
    ]
    lv = Level("road", "ROAD LEVEL", Z_ROAD, rooms, doors, windows, furniture, terraces, notes)
    lv.wall_lines = core_walls()
    # road hall over the main-floor porch; garage slab over the undug hill west and north of the main floor (C12)
    lv.suspended = [UNDUG]  # C14: the slab over the main floor's porch is the entrance porch, a terrace, not part of the plate
    return lv


# Under the garage, outside the main floor: the hill stays as it is and the garage slab spans over it (C12)
# C13: the main floor has no room north of its hall any more (stmt-043), so the whole hill under the garage stays as it is
UNDUG = Polygon([(0.0, 1.1), (6.8, 1.1), (6.8, 7.3), (2.0, 7.3), (2.0, 9.5), (0.0, 9.5)])


def core_walls():
    """Stair core 0.25 m RC (with the solid spine between the flights), lift shaft 0.20 m RC."""
    u0, v0, u1, v1 = STAIR
    a0, b0, a1, b1 = LIFT
    return [(LS((u0, v0), (u1, v0)), 0.25), (LS((u0, v0), (u0, v1)), 0.25), (LS((u1, v0), (u1, b0)), 0.25),
            (LS((a0, b0), (a1, b0)), 0.20), (LS((a1, b0), (a1, b1)), 0.20), (LS((a0, b0), (a0, b1)), 0.20)]


# ---------------------------------------------------------------- main floor
def main_level() -> Level:
    rw = R(*RISER_W)
    # the bedroom doors moved back to v 6.2, off the lift wall (fix round, ACS-N03 / PRV-N06)
    hall = minus(Polygon([(2.0, 7.3), (11.4, 7.3), (11.4, 6.2), (12.6, 6.2), (12.6, 8.75), (9.4, 8.75), (9.4, 9.5), (2.0, 9.5)]), rw)
    master = Polygon([(11.4, 6.2), (11.4, 3.4), (13.2, 3.4), (13.2, 1.1), (EAST_N, 1.1), (EAST_N, 6.2)])
    rooms = [
        # C13 (rule 6.9): the WC stands on the south façade, at the south end of the entry, under the road-level WC
        Room("wc-m", "GUEST WC", "wet", R(2.0, 11.2, 4.4, 13.0), small=True, label_at=(3.45, 11.55)),
        Room("stair-m", "STAIR", "stair", R(*STAIR), show_dims=False),
        Room("lift-m", "LIFT", "lift", R(*LIFT), show_dims=False, small=True, label_at=(10.4, 7.66)),
        Room("ens", "ENSUITE", "wet", minus(R(9.4, 1.1, 11.4, LIFT_N), R(*RISER_E)), small=True, label_at=(10.3, 2.4)),  # 0.75 m longer: the smaller lift (stmt-054)
        Room("riser-e", "", "riser", R(*RISER_E), show_dims=False, small=True),
        Room("dress", "DRESSING", "service", R(11.4, 1.1, 13.2, 3.4), small=True, label_at=(12.5, 2.55)),
        Room("master", "MASTER BEDROOM", "sleep", master, label_at=(14.9, 4.6), main=True),
        Room("hall", "FAMILY HALL", "hall", hall, label_at=(7.6, 8.55)),
        Room("riser-w", "", "riser", rw, show_dims=False, small=True),
        Room("entry", "ENTRY", "hall", R(2.0, 9.5, 4.4, 11.2), small=True, label_at=(3.1, 10.75)),
        Room("kitchen", "KITCHEN", "kitchen", minus(R(4.4, 9.5, 9.4, 13.0), R(*RISER_K)), main=True, label_at=(7.9, 11.85)),
        Room("riser-k", "", "riser", R(*RISER_K), show_dims=False, small=True),
        Room("dining", "DINING · 8", "day", R(9.4, 8.75, 12.6, 13.0), main=True, label_at=(11.75, 12.45)),
        Room("living", "LIVING", "day", R(12.6, 6.2, EAST, 13.0), label_at=(15.0, 10.75), main=True),
    ]
    doors = [
        Door("entry", "ext", 2.0, 10.45, 1.0, "v", "door", swing=1, hinge=-1),  # C11-ARR-06: door under the porch
        Door("entry", "wc-m", 3.75, 11.2, 0.9, "u", "slide"),  # east end: the pan (SW) is out of sight of the hall
        Door("hall", "entry", 3.2, 9.5, 2.2, "u", "open"),
        Door("hall", "stair-m", 8.1, 7.3, 2.6, "u", "open"),
        Door("hall", "lift-m", 10.4, 7.3, 0.9, "u", "glass"),
        Door("hall", "kitchen", 6.15, 9.5, 1.1, "u", "open"),
        Door("hall", "dining", 10.4, 8.75, 1.6, "u", "open"),
        Door("kitchen", "dining", 9.4, 12.1, 1.1, "v", "open"),  # stmt-040: close to the south wall, in line with the two terrace doors
        Door("dining", "living", 12.6, 11.3, 2.6, "v", "open"),
        Door("hall", "living", 12.6, 8.05, 1.2, "v", "open"),
        Door("hall", "master", 12.0, 6.2, 0.9, "u", "door", swing=-1, hinge=-1),
        Door("master", "dress", 12.55, 3.4, 0.8, "u", "door", swing=1, hinge=1),
        Door("master", "ens", 11.4, 3.95, 0.9, "v", "slide"),
        Door("kitchen", "ext", 8.1, 13.0, 2.0, "u", "slide"),
        Door("dining", "ext", 10.175, 13.0, 1.35, "u", "slide"),
        Door("living", "ext", 13.9, 13.0, 2.4, "u", "slide"),
        Door("master", "ext", EAST_N, 3.85, 1.8, "v", "slide"),
        Door("living", "ext", EAST, 10.0, 1.8, "v", "slide"),
    ]
    windows = [
        Win(5.35, 13.0, 6.55, 13.0),  # sink window, clear of the column at u 6.8
        Win(2.6, 13.0, 3.4, 13.0, sill=1.6),  # guest WC, onto the court: obscured, tilt-only (C13, rule 6.9)
        # stmt-040: the stair's lower north window (1674.1 to 1675.2), above the ground outside and under the upper half-landing:
        # it lights the flight down to the lower floor. Obscured and fixed; the taller window above it is drawn at road level
        Win(7.4, 1.1, 8.8, 1.1, sill=0.5, head=1.6),
        Win(11.5, 13.0, 12.4, 13.0),  # dining, east of the column at u 11.1
        Win(15.7, 13.0, 16.3, 13.0),  # living 0.6 m, between the column at 15.4 and the solid SE corner
        Win(14.5, 1.1, 15.7, 1.1),  # master north: obscured to 1.7 m, tilt-and-turn (C11-ROOM-08)
        Win(10.0, 1.1, 10.6, 1.1, sill=1.6),  # ensuite: obscured, tilt-only, sill 1.6 m
        Win(EAST, 6.7, EAST, 8.5),  # living: high clerestory 0.6 m over the sofa (C11-SUN-02)
        Win(EAST_N, 1.45, EAST_N, 2.5),  # master: corner window at the north end of the east wall, for the winter morning sun (C12 review)
    ]
    qmats = prayer_mats(16.55, 11.7)
    furn = flat(
        Shape(Point(3.4, 5.2), "text", "THE HILL · NOT DUG"), Shape(Point(3.4, 5.6), "text", "solid ground under the garage"), Shape(Point(3.4, 6.0), "text", "no room, no floor"),
        # stmt-043: no pantry; tall larder cupboards on the hall's north wall and on the kitchen's east wall
        rect(3.0, 7.42, 4.7, 7.92, "bench", "LARDER"), rect(8.8, 9.6, 9.34, 11.45, "bench", "LARDER"),
        rect(2.2, 7.45, 2.8, 9.0, "bench"), Shape(Point(3.75, 8.55), "text", "COATS · CLEANING"),
        # guest WC on the south façade (C13): pan in the south-west, 1.5 m turning circle, basin on the south wall
        wc(2.6, 12.3, "e"), basin(3.85, 12.6, 0.5, 0.42),
        Shape(Point(3.5, 12.05).buffer(0.75), "dash"), Shape(Point(3.5, 12.05), "text", "Ø1.5"),
        stair_plan("main"), lift_plan(),
        # master suite (C11-ROOM-07): ensuite and dressing each open from inside the bedroom
        # (stmt-040) shower with a half wall against splashing, a bench built of the wall, and the valve at the entry
        shower(10.0, 1.25, 10.95, 2.35), rect(9.55, 1.25, 9.95, 2.35, "bench"), Shape(Point(9.75, 1.42).buffer(0.06), "fixture"),  # low tap at the bench: wudu (stmt-043)
        Shape(LS((9.53, 2.47), (10.35, 2.47)), "baffle"), Shape(Point(10.35, 2.47).buffer(0.07), "fixture"),
        wc(9.75, 3.7, "e"), basin(10.7, 4.2, 0.5, 0.42), rect(9.55, 4.7, 11.25, 5.1, "bench"),  # towel and linen cupboard in the lift's old strip (stmt-054)
        wardrobe(11.5, 1.25, 12.1, 3.3), wardrobe(12.1, 1.25, 13.1, 1.85),
        bed(13.35, 2.05, 1.8, 2.05, "w"), rect(13.35, 1.6, 13.8, 2.0), rect(13.35, 3.9, 13.8, 4.3),
        rect(12.9, 5.65, 16.2, 6.05, "bench"), Shape(Point(14.55, 5.45), "text", "BOOKSHELF WALL"),
        armchair(15.65, 1.35, 0.7),
        # kitchen (C11-KB-01/02, ROOM-05): west run fridge, drawers, hob under the plant room; sink under the south window
        counter(4.46, 9.56, 5.06, 12.2, hob=(4.76, 11.4), fridge=(4.46, 9.56, 5.06, 10.46)),
        counter(5.45, 12.2, 7.05, 12.8, sink=(5.95, 12.5)),
        rect(6.35, 10.45, 7.75, 11.15, "bench"), Shape(Point(7.05, 10.8), "text", "ISLAND"),
        *[Shape(Point(u, 10.2).buffer(0.19)) for u in (6.58, 7.05, 7.52)],
        # dining for 8 (C11-ROOM-04): 2.2 x 1.0 table along v, 0.9 clear all round
        table_chairs(11.0, 10.85, 1.0, 2.2, 3, ends=True), rect(11.25, 8.85, 12.45, 9.3, "bench"),
        # living (C11-ROOM-06): L-sofa in the sheltered NE corner, TV on the west wall, prayer place SE
        sofa_l(17.75, 6.35, 2.6, 2.6, "ne"), coffee(15.4, 7.4, 16.4, 8.2), armchair(13.9, 10.2, 0.75),
        rect(13.4, 7.0, 13.75, 9.1, "bench"), Shape(Point(13.57, 6.85), "text", "BOOKCASE SCREEN 2.1 m"),
        rect(13.75, 7.5, 13.9, 8.7, "fixture"), Shape(Point(14.15, 8.1), "text", "TV"),
        qmats, Shape(Point(16.55, 12.65), "text", "PRAYER ↙ QIBLA"),
        rect(3.9, 9.9, 4.3, 10.6, "bench"), Shape(Point(3.45, 10.1), "text", "SHOES"),
        # terraces: table at the west end over the laundry/store strip (C11-PRV-01); awning, not a pergola
        armchair(18.35, 11.0, 0.6), Shape(Point(19.4, 11.75).buffer(0.4)), armchair(18.35, 11.8, 0.6),  # east balcony: table for two
        rect(4.6, 13.0, EAST, 14.0, "dash"), Shape(Point(8.6, 13.75), "text", "1.0 m CANOPY OVER THE SOUTH GLASS"),
        Shape(Point(-4.9, 11.15), "text", "GATE 1.2 · INTERCOM · PARCELS"), Shape(Point(-1.5, 11.2), "text", "0.6 m UPSTAND + 1.1 m GUARD"),
        Shape(Point(1.0, 13.3), "text", "OUTDOOR COOKING (no gas stored here) · TAP"), rect(-0.2, 12.3, 0.4, 12.9, "dash"),
        table_chairs(6.3, 14.2, 1.8, 0.9, 3, ends=False), rect(12.5, 13.9, 14.3, 14.6), rect(10.6, 13.9, 12.4, 14.6),
    )
    # C11 (SUN-N01) opened the whole strip over the loggia as a pergola of open slats: it is not a floor. C14: a 1.2 m walkway along the
    # living room's south wall crosses it, so the south terrace really meets the east balcony; the slats start south of the walkway
    pergola = R(15.4, BALC_S, EAST, 16.4)
    t_south = minus(R(4.6, SOUTH_MAIN, EAST, 16.4), R(4.6, 16.0, 7.8, 16.4), pergola)
    terraces = [
        Terrace("t-south", "SOUTH TERRACE", t_south, Z_MAIN - 0.02, label_at=(9.6, 15.55)),
        Terrace("pergola", "PERGOLA", pergola, Z_MAIN - 0.02, "pergola", label_at=(16.6, 14.0), note="open slats over the loggia, not a floor"),
        Terrace("balc-e", "EAST BALCONY", R(EAST, TERR_N, BALC, BALC_S), Z_MAIN - 0.02, label_at=(19.3, 8.85)),
        Terrace("balc-m", "MASTER BALCONY", R(EAST_N, 2.6, BALC_M, 6.2), Z_MAIN - 0.02, label_at=(17.75, 3.4)),
        Terrace("porch", "PORCH", R(0.0, 9.5, 2.0, 11.6), Z_COURT, "court", label_at=(1.0, 10.2), note="covered"),
        Terrace("court-w", "ARRIVAL COURT", Polygon([
            (bline(11.6, 2.05), 11.6), (0.0, 11.6), (2.0, 11.6), (2.0, 13.0), (4.6, 13.0), (4.6, 16.0), (-0.4, 16.0), (-0.4, 17.12),
            (F2_U1, 17.12), (F2_U1, 15.72), (-3.48, 15.72), (-3.48, 15.37), (bline(15.37, 2.05), 15.37)]), Z_COURT, "court",
            label_at=(-1.6, 14.0)),
    ]
    notes = [
        "Kitchen on the south: 2.0 m slider onto the south terrace and the sink under a south window (1.1, 1.2). Island with 3 stools for snacks; hob on the west run with a ducted hood up the fire-rated riser SH-K (1.3).",
        "Dining for 8 with chairs pulled out, open to the living room as one L (1.4, 1.5). Every main room opens off the family hall (2.1).",
        "Living 5.2 × 6.5 m clear: L-sofa in the sheltered NE corner behind a 200 mm wall; a 2.1 m bookcase screen with the TV stands opposite the hall opening, so the sofa does not look down the hall; prayer place in the SE with mats on the qibla (3.1, 3.3).",
        "Master suite, 22 m² on the grid lines (20 m² clear): one door from the hall's recess into the bedroom; ensuite and dressing room each open from inside it (2.5). Its own balcony sits in the north-east recess, 1.5 m south of the north edge (Q5), behind the living room's side wall.",
        "Guest WC at the front door, on the south façade: a window to the court (frosted, sill 1.6 m), a 1.5 m turning circle, and the pan out of sight of the hall (6.9).",
        "No wudu room, lobby or pantry (stmt-043): nothing is dug under the garage north of this hall. Dry food goes into tall larder cupboards on the kitchen's east wall (1.85 m) and on the hall's north wall (1.7 m). For wudu there is a low tap at the shower bench of the master ensuite and of the family bathroom. This floor has no second shower (stmt-040).",
        "Stair: no wall between the two flights, open balustrades, and windows in the north wall at both half-landings; the upper one is about 3.5 m high with a chandelier in front of it, seen from this hall (5.3). Kitchen to dining: the opening is at the south wall, in line with the two terrace doors.",
        "Front door under the covered porch, facing the arrival court (2.6). East balcony 2.15 m deep in front of the living room's door: a table and two chairs fit. It runs 1.2 m round the south-east corner, and a walkway 1.2 m deep along the living room's south wall joins it to the south terrace, so you walk from the kitchen's terrace round to the living room's balcony without going indoors. South of the walkway the pergola stays open slats: it is the roof of the loggia one floor down, not a floor, and nothing leads down from it.",
    ]
    lv = Level("main", "MAIN FLOOR", Z_MAIN, rooms, doors, windows, furn, terraces, notes)
    lv.suspended = [R(15.4, 10.95, EAST, 13.0)]  # living SE corner over the open loggia
    lv.wall_lines = core_walls() + [
        (LS((11.4, 6.2), (EAST_N, 6.2)), 0.20),  # masonry between master and living/hall (C11-ROOM-06, PRV-02)
        (LS((12.6, 6.2), (12.6, 7.3)), 0.20),
    ]  # stmt-040: no wall between the flights; they span from landing to landing with open balustrades (an engineer sizes them)
    return lv


# ---------------------------------------------------------------- lower floor + garden
def lower_level() -> Level:
    rw = R(*RISER_W)
    rk = R(*RISER_K)
    # C13 (rule 6.9): the grandparents' ensuite stands on the east wall, between their bedroom and the lounge; the
    # bedroom is the north band with a short entrance neck beside the lift; the old ensuite is their dressing room
    guest = Polygon([(11.4, 1.1), (EAST_N, 1.1), (EAST_N, 4.3), (ENS_W, 4.3), (ENS_W, 6.2), (11.4, 6.2)])
    # C13 (rule 6.9, stmt-040): one family bathroom. The WC, the shower and the basins stand in one room that runs from its
    # neck at the hall to the south-west corner, where two high windows look over the court stair. The separate WC (0.88 m
    # wide) and shower (0.92 m wide) of the first draft were too tight, and the wash room between them had no window
    wash = minus(R(6.8, 9.8, 8.2, 10.95).union(R(4.6, 9.8, 6.8, SOUTH_LOW)), rk)
    rooms = [
        # C14 (stmt-056): the landing at the foot of the stair is the full width of the stair box, as on the other floors, and opens
        # 2.4 m onto the hall; the store keeps the part under the flight above
        Room("stair-l", "STAIR", "stair", R(8.0, 1.1, 9.4, 7.3).union(R(6.8, 5.9, 8.0, 7.3)), show_dims=False, label_at=(8.8, 4.4)),
        Room("store-u", "STORE UNDER THE STAIR", "service", R(6.8, 1.1, 8.0, 5.9), small=True, label_at=(7.4, 3.6)),
        Room("lift-l", "LIFT", "lift", R(*LIFT), show_dims=False, small=True, label_at=(10.4, 7.66)),
        Room("gens", "SEATED ENSUITE", "wet", R(ENS_W, 4.3, EAST_N, 6.2), small=True, label_at=(15.75, 4.75)),
        Room("riser-e", "", "riser", R(*RISER_E), show_dims=False, small=True),
        Room("gwalk", "DRESSING · STORE", "service", minus(R(9.4, 1.1, 11.4, LIFT_N), R(*RISER_E)), small=True, label_at=(10.55, 3.7)),  # 0.75 m longer: the smaller lift (stmt-054)
        Room("guest", "GUEST ROOM", "sleep", guest, label_at=(13.7, 3.75), main=True),  # stmt-049, stmt-050: guests, grandparents, a library or a playroom
        Room("riser-w", "", "riser", rw, show_dims=False, small=True),
        Room("lav", "BATHROOM · WC + SHOWER", "wet", wash, small=True, label_at=(5.75, 11.0)),
        # C14: the laundry stands where the store and the west part of the old laundry were; the hall takes the rest
        Room("laundry", "LAUNDRY", "service", minus(R(4.6, 7.3, LAU_E, 9.8), rw), small=True, label_at=(6.0, 9.25)),
        Room("riser-k", "", "riser", rk, show_dims=False, small=True),
        Room("hall-l", "FAMILY HALL", "hall", Polygon([(LAU_E, 7.3), (11.4, 7.3), (11.4, 6.2), (12.6, 6.2), (12.6, 10.95), (8.2, 10.95), (8.2, 9.8), (LAU_E, 9.8)]), label_at=(10.4, 9.9)),
        Room("boys", "BOYS", "sleep", R(6.8, 10.95, 11.1, SOUTH_LOW), main=True, label_at=(8.85, 13.95)),
        Room("girls", "GIRLS", "sleep", R(11.1, 10.95, 15.4, SOUTH_LOW), main=True, label_at=(13.4, 13.95)),
        Room("lounge", "GARDEN LOUNGE + TEA BAR", "day", R(12.6, 6.2, EAST, 10.95), label_at=(14.6, 10.35), main=True),
    ]
    doors = [
        Door("hall-l", "stair-l", (LAU_E + 9.4) / 2, 7.3, 9.4 - LAU_E, "u", "open"),  # C14: 2.15 m on the grid lines, from the laundry wall to the lift (C13: 1.2 m)
        Door("stair-l", "store-u", 7.45, 5.9, 0.8, "u", "door", swing=1, hinge=-1),  # hinged, opening out onto the landing's west bay (audit F-01: a slider had no wall to run on)
        Door("hall-l", "lift-l", 10.4, 7.3, 0.9, "u", "glass"),
        Door("hall-l", "lav", 8.2, 10.4, 0.8, "v", "door", swing=-1, hinge=1),  # C11-ROOM-12: lockable
        Door("hall-l", "laundry", LAU_E, 8.55, 0.9, "v", "door", swing=-1, hinge=1),  # review D-08: hinged, opening into the laundry
        Door("hall-l", "boys", 10.4, 10.95, 0.9, "u", "door", swing=1, hinge=-1),
        Door("hall-l", "girls", 11.85, 10.95, 0.9, "u", "door", swing=1, hinge=1),
        Door("hall-l", "guest", 12.0, 6.2, 0.9, "u", "door", swing=-1, hinge=-1),
        Door("guest", "gens", 13.85, 4.3, 1.0, "u", "slide"),
        Door("guest", "gwalk", 11.4, 3.7, 0.9, "v", "slide"),
        Door("hall-l", "lounge", 12.6, 9.35, 2.7, "v", "open"),
        Door("lounge", "ext", EAST, 9.9, 1.8, "v", "slide"),
        Door("lounge", "ext", 16.7, 10.95, 1.8, "u", "slide"),
        Door("guest", "ext", EAST_N, 3.25, 1.8, "v", "slide"),
    ]
    windows = [
        Win(8.9, SOUTH_LOW, 10.7, SOUTH_LOW),  # boys: no further west than u 8.9 (rule 4.8), clear of the column at 11.1
        Win(11.45, SOUTH_LOW, 14.75, SOUTH_LOW),  # girls ~3.3 m
        Win(EAST, 6.6, EAST, 8.4),  # lounge view window
        Win(EAST_N, 1.4, EAST_N, 2.05),  # grandparents' east window beside the bed, north of the slider (HLT-N01)
        # C13, rule 6.9: every toilet has a window to the outside
        Win(EAST_N, 4.85, EAST_N, 5.5, sill=1.6),  # grandparents' ensuite, onto their own terrace: obscured, tilt-only
        Win(6.0, SOUTH_LOW, 6.6, SOUTH_LOW, sill=1.9),  # family bathroom: high window over the landing of the court stair (1671.19)
        Win(4.95, SOUTH_LOW, 5.55, SOUTH_LOW, sill=2.2),  # family bathroom: high window over the second flight of the court stair
    ]
    furn = flat(
        stair_plan("lower"), lift_plan(),
        rect(6.95, 1.3, 7.25, 5.2, "bench"), Shape(Point(7.55, 2.2), "text", "SHELVES"),  # 0.3 m deep, 0.58 m aisle; nothing stands before the door (D-05)
        # family bathroom (C11-ROOM-12; C13: WC and shower at the windows): wash room with two basins and household cupboards
        # (stmt-040) one room: linen cupboards by the door, two basins on the east wall, the WC on the west wall, and the shower
        # across the south end under the windows: a half wall against splashing, a bench built of the wall, the valve at the entry
        rect(4.85, 9.9, 5.35, 11.9, "bench"), Shape(Point(5.95, 10.1), "text", "CUPBOARDS"),
        basin(6.47, 11.55, 0.42, 0.5), basin(6.47, 12.3, 0.42, 0.5),
        wc(5.27, 13.55, "e"),
        shower(4.88, 14.45, 6.1, 15.5), rect(6.17, 14.45, 6.67, 15.5, "bench"), Shape(Point(6.42, 14.6).buffer(0.06), "fixture"),  # low tap at the bench: wudu (stmt-043)
        Shape(LS((4.83, 14.33), (5.75, 14.33)), "baffle"), Shape(Point(5.75, 14.33).buffer(0.07), "fixture"),
        # laundry (C11-ROOM-13): washer, heat-pump dryer, sink; counter over; ceiling airer. The pier of wall LW-6.8 stands at its south wall
        rect(4.9, 7.55, 5.5, 8.15, "fixture", "W"), rect(5.5, 7.55, 6.1, 8.15, "fixture", "D"),
        counter(6.1, 7.55, 6.6, 8.15, sink=(6.35, 7.85)), rect(5.65, 9.05, 6.55, 9.7, "dash"), Shape(Point(6.1, 8.85), "text", "AIRER"),
        # the hall's new west bay: a tall cupboard at its south end
        rect(7.33, 9.2, 8.12, 9.72, "bench"), Shape(Point(7.72, 9.0), "text", "CUPBOARD"),
        # boys and girls: owner's 4.3 x 4.8 m rooms; beds off the window wall, desks by the glass facing west
        bed(7.05, 11.05, 1.0, 2.05, "n", 1), bed(8.75, 11.05, 1.0, 2.05, "n", 1),
        wardrobe(10.25, 11.95, 10.85, 13.95),
        desk(6.95, 13.6, 7.55, 14.6, (7.85, 14.1)), desk(6.95, 14.65, 7.55, 15.55, (7.85, 15.1)),
        # girls: wardrobes on the lounge wall as the acoustic buffer (PRV-N03), beds heads east
        wardrobe(12.4, 11.05, 15.15, 11.65),
        bed(13.15, 12.3, 1.0, 2.05, "e", 1), bed(13.15, 13.9, 1.0, 2.05, "e", 1),
        desk(11.3, 13.6, 11.9, 14.6, (12.2, 14.1)), desk(11.3, 14.65, 11.9, 15.55, (12.2, 15.1)),
        # grandparents (C13): twin beds heads north, 1.5 m between them; the ensuite and the entrance neck buffer the lounge
        bed(12.0, 1.25, 0.9, 2.0, "n", 1), bed(14.4, 1.25, 0.9, 2.0, "n", 1), armchair(15.65, 1.3, 0.7),
        # seated ensuite on the east wall: level-access shower at the window end, WC on the lounge wall, 1.5 m turning circle
        shower(15.3, 4.75, 16.4, 6.05), wc(13.9, 5.75, "n"), basin(14.75, 5.83, 0.5, 0.42), Shape(Point(14.75, 5.15).buffer(0.75), "dash"),
        # dressing room in the old ensuite: wardrobes on two walls
        wardrobe(9.55, 1.3, 10.15, 5.1), wardrobe(10.15, 1.3, 11.25, 1.9),
        # lounge (C11-ROOM-10)
        counter(15.5, 6.3, 17.75, 6.9, sink=(16.0, 6.6), fridge=(17.15, 6.3, 17.75, 6.9)), Shape(Point(16.6, 7.15), "text", "TEA BAR"),
        rect(13.0, 6.3, 14.5, 6.75, "bench"), Shape(Point(13.75, 7.0), "text", "TV"),
        sofa_l(15.6, 9.5, 2.3, 2.1, "se"), coffee(13.4, 7.6, 14.5, 8.4), armchair(16.7, 7.6, 0.75),
        Shape(Point(15.0, 10.4), "text", "→ GARDEN"),
        # upper lawn: the drying place, one level door from the laundry floor (C12: was on the road-level roof)
        rect(19.3, 1.3, 20.7, 2.7, "dash"), Shape(Point(20.0, 3.0), "text", "DRYING LINE"), Shape(LS((19.1, 3.3), (20.9, 3.3)), "baffle"),
        Shape(Point(19.15, 13.6), "text", "GARDEN STORE UNDER"), Shape(Point(19.15, 13.95), "text", "door from the lawn"),
        # grandparents' terrace: two chairs
        armchair(17.95, 2.95, 0.6), armchair(17.95, 3.75, 0.6),
        # loggia: boot bench, shoe cabinet, tap
        rect(15.65, 13.3, 16.05, 14.9, "bench"), table_chairs(17.0, 14.3, 0.9, 1.4, 2, ends=False),
    )
    # C12 garden, designed first: three levels that follow the hill.
    # 1669.98: the terrace at the lounge door, the grandparents' own terrace and the UPPER LAWN, all level with the floor.
    # 1667.60: the MAIN LAWN, from the upper lawn's wall to the east garden wall GW-E (0.40 m inside the envelope).
    pad = R(EAST_N, 2.6, BALC_M, 6.2)
    # C14: no paved path across the upper lawn (C13 had 4.2 m² of it for a wheelchair between the two terraces; that way is indoors,
    # through the hall and the lounge, and level), and the planting bed under the lounge window is grass too
    strip = R(EAST, 6.2, BALC_M, TERR_N)  # the strip between the lounge wall and the old path, under the lounge window: C13's planting bed
    upper = minus(Polygon([(EAST_N + 0.25, LAWN_N), (UP_E, LAWN_N), (UP_E, TERR_N), (EAST + 0.25, TERR_N), (EAST + 0.25, 5.95),
                           (EAST_N + 0.25, 5.95)]), pad, strip)
    lawn = minus(Polygon([(UP_E, LAWN_N), (lawn_edge(LAWN_N), LAWN_N), (lawn_edge(LAWN_S), LAWN_S), (EAST + 0.25, LAWN_S),
                          (EAST + 0.25, 12.8), (TERR + 0.2, 12.8), (TERR + 0.2, TERR_N), (UP_E, TERR_N)]).intersection(ENVELOPE),
                 R(UP_E, STAIR_N, STAIR_E + 0.125, TERR_N),  # the stair and its east wall; the foot opens north onto the lawn
                 R(TERR, TERR_N, STAIR_E + 0.125, PLAT_S + 0.125))  # the platform at the stair head and its south wall
    terraces = [
        Terrace("loggia", "LOGGIA", R(15.4, 10.95, EAST, 16.0), Z_LOWER - 0.02, label_at=(16.95, 11.6), note="covered, suspended slab"),
        Terrace("t-low", "GARDEN TERRACE", Polygon([(EAST, TERR_N), (TERR, TERR_N), (TERR, 12.8), (EAST, 12.8)]), Z_TLOW, label_at=(19.15, 10.2),
                note="covered by the balcony · cistern under"),
        Terrace("pad-g", "GUEST TERRACE", pad, Z_TLOW, "paved", label_at=(17.75, 4.9), note="under the master balcony"),
        Terrace("lawn-up", "UPPER LAWN", upper, Z_TLOW, "lawn", label_at=(20.9, 5.6)),
        Terrace("bed-l", "", strip, Z_TLOW, "lawn", note="grass under the lounge window"),  # C13: a planting bed, counted as lawn there too
        # lawn stair (C12 review): from a platform beside the garden terrace it runs north along the garden wall GW-22 and lands in the
        # wide part of the main lawn. Platform and landing are RC slabs between GW-22 and FW-23.45, not fill (C11 fix round, GEO-N03)
        Terrace("ls-top", "", R(TERR, TERR_N, STAIR_E, PLAT_S), Z_TLOW, "terrace"),
        Terrace("ls-f1", "", R(UP_E, TERR_N - 2.24, STAIR_E, TERR_N), Z_TLOW, "stair", z_end=Z_TLOW - 8 * 0.14875, run="v-"),
        Terrace("ls-l1", "", R(UP_E, TERR_N - 3.44, STAIR_E, TERR_N - 2.24), Z_TLOW - 8 * 0.14875, "terrace"),
        Terrace("ls-f2", "16 STEPS", R(UP_E, STAIR_N, STAIR_E, TERR_N - 3.44), Z_TLOW - 8 * 0.14875, "stair", z_end=Z_LAWN, run="v-",
                label_at=(24.9, 6.9)),
        Terrace("walk-s", "GARDEN WALK", R(9.74, 16.0, 11.8, 17.12), Z_WALK, "paved", label_at=(13.0, 16.8)),
        Terrace("walk-m", "", R(11.8, 16.0, 15.4, 17.12), Z_WALK, "terrace", note="walk on a slab where the ground falls"),
        # the walk continues on a suspended slab along the loggia's open front (fix round, ACC-N01 / OWN-N01)
        Terrace("walk-e", "", R(15.4, 16.0, EAST, 17.12), Z_WALK, "terrace", note="walk on a slab, open to the loggia"),
        Terrace("lawn", "MAIN LAWN", lawn, Z_LAWN, "lawn", label_at=(26.6, 4.9)),
    ]
    terraces += court_stair_terraces()
    notes = [
        "Children's rooms keep your 4.3 × 4.8 m (two beds, two desks and a wardrobe wall each). Beds off the window wall; the south windows look over the garden walk, 2.4 m and more of open ground below the sill (4.8).",
        "Guest room in the NE (for guests or grandparents; later a library or a playroom with furniture only), 20 m² on the grid lines, its door beside the lift: twin beds 1.5 m apart on the north wall, a clear way from the door to the garden door, and its own 1.8 m slider onto its own terrace and the upper lawn, with no step. Its seated ensuite stands on the east wall with a window to the terrace (frosted, sill 1.6 m) and a 1.5 m turning circle; it is also the lower floor's second bathroom. The ensuite and the entrance neck lie between the beds and the lounge. The old ensuite is its dressing room, or shelves for books.",
        "Family bathroom: one room with a WC, a shower and two basins, 1.9 m wide, with a lockable door from the hall. From the door: linen cupboards, two basins, the WC, and across the south end a 1.9 × 1.1 m shower with a half wall against splashing, a bench built of the wall with a low tap for wudu, and its valve at the entry, under two high frosted windows over the court stair (6.9). Compact laundry (about 5 m²) beside the hall; the store under the stair stays (4 m², a narrow room of shelves); a tall cupboard in the hall's west bay. No water tank stands on this floor (6.10). The drying line stands on the upper lawn.",
        "Stair: the landing at its foot is the full width of the stair box and opens 2.15 m onto the hall (1.95 m between the wall faces), so the first steps are seen from about half of the hall; they are not seen from the lounge. The flight is 1.2 m wide on the grid lines, about 1.1 m between the wall and the balustrade. It lies inside the hill, so it has no window of its own: daylight comes down the open well from the two north windows above, and from the lounge's east glass across the hall.",
        "Garden lounge with tea bar: its door opens onto the covered garden terrace, and from there straight onto the upper lawn, level with the floor. The hall keeps a clear landing in front of the lift. Lift: the car is 1.10 × 1.40 m inside; four people are drawn in it, standing close without touching (comfortable for three), or a wheelchair and a helper. Its plate says 8 people (630 kg), standing shoulder to shoulder.",
        "Your own way out: the stair from the arrival court runs down the south band (24 easy steps of 15.1 cm) to the garden walk, which runs on along the loggia's open front; through the loggia to the garden terrace; from the platform beside it, 16 easy steps run down along the garden wall and land in the wide part of the main lawn.",
    ]
    lv = Level("lower", "LOWER FLOOR + GARDEN", Z_LOWER, rooms, doors, windows, furn, terraces, notes)
    lv.wall_lines = [(LS((8.0, 1.1), (8.0, 5.9)), 0.25), (LS((6.8, 1.1), (6.8, 7.3)), 0.40), (LS((6.8, 1.1), (9.4, 1.1)), 0.25),
                     (LS((4.6, 7.3), (LAU_E, 7.3)), 0.40),  # lined wall behind the pile run PW-L7 (C13, stmt-055; was retaining 3.6 m, STR-N05)
                     (LS((9.4, LIFT_N), (9.4, 7.3)), 0.20), (LS((11.4, LIFT_N), (11.4, 7.3)), 0.20), (LS((9.4, LIFT_N), (11.4, LIFT_N)), 0.20),
                     (LS((11.4, 6.2), (EAST_N, 6.2)), 0.20), (LS((11.1, 10.95), (11.1, SOUTH_LOW)), 0.20),  # dense walls (PRV-02)
                     (LS((12.6, 10.95), (15.4, 10.95)), 0.20), (LS((4.6, 7.3), (4.6, SOUTH_LOW)), 0.45),
                     (LS((9.4, 1.1), (EAST_N, 1.1)), 0.45)]
    lv.suspended = [R(15.4, 6.2, EAST, 10.95)]  # lounge east: fill would exceed 1.0 m (C11-STR-07)
    return lv


CS_DROP = (Z_COURT - Z_WALK) / 3  # 1.25 m per flight of 8 risers of 156 mm


def court_stair_terraces() -> list[Terrace]:
    """C11-ARR-02: court -> lower floor, 24 risers of 150 mm in three flights of 8 with 1.5 m landings."""
    z = Z_COURT
    out = []
    for i, (u0, u1) in enumerate(((-0.40, 1.98), (3.48, 5.86), (7.36, 9.74))):
        out.append(Terrace(f"cs-f{i + 1}", "8 STEPS" if i == 1 else "", R(u0, 16.0, u1, 17.27), z, "stair",
                           z_end=round(z - CS_DROP, 3), run="u+", label_at=((u0 + u1) / 2, 18.0)))
        z = round(z - CS_DROP, 3)
        if i < 2:
            out.append(Terrace(f"cs-l{i + 1}", "", R(u1, 16.0, u1 + 1.5, 17.27), z, "landing"))
    return out


BN = (0.878, 0.480)  # unit normal from the west (road) boundary into the parcel
BD = (-0.480, 0.878)  # unit direction along the west boundary, going south
F2_U0, F2_U1 = -6.50, -2.98  # second flight of the road stair, v 15.72-17.12, 11 goings of 0.32


def bline(v: float, off: float) -> float:
    """u of the line `off` metres inside the west boundary, at height v."""
    return -0.5474 * v + off / BN[0]


def boff(p, off):
    return (p[0] + BN[0] * off, p[1] + BN[1] * off)


def road_stair_terraces() -> list[Terrace]:
    """C11-ARR-01: reviewer 05's L-stair against the road, 12 + 12 risers, corner landing at 1675.50.

    Moved 0.30 m off the boundary so the road-edge wall W2 (0.30 m) stands inside the parcel, and the second
    flight moved 0.30 m north so the south wall W4 stands inside the 1 m setback (C11 §7 check 13).
    """
    b0 = (bline(11.6, 0.0), 11.6)  # stair head on the boundary, v 11.6
    b1 = (b0[0] + BD[0] * 3.52, b0[1] + BD[1] * 3.52)  # 11 goings of 0.32 m down the boundary
    f1 = Polygon([boff(b0, 0.30), boff(b0, 1.70), boff(b1, 1.70), boff(b1, 0.30)])
    head = Polygon([(bline(11.6, 0.30), 11.6), (bline(11.6, 1.70), 11.6), boff(b0, 1.70), boff(b0, 0.30)])
    l1 = Polygon([boff(b1, 0.30), boff(b1, 1.70), (F2_U0, 15.72), (F2_U0, 17.12), (bline(17.12, 0.30), 17.12)])
    f2 = R(F2_U0, 15.72, F2_U1, 17.12)
    top = ((boff(b0, 0.30)[0] + boff(b0, 1.70)[0]) / 2, (boff(b0, 0.30)[1] + boff(b0, 1.70)[1]) / 2)
    bot = ((boff(b1, 0.30)[0] + boff(b1, 1.70)[0]) / 2, (boff(b1, 0.30)[1] + boff(b1, 1.70)[1]) / 2)
    return [
        Terrace("rs-head", "", head, Z_FORE, "landing"),
        Terrace("rs-f1", "ROAD STAIR 12 + 12", f1, Z_FORE, "stair", z_end=1675.50, run=(top, bot), label_at=(-9.0, 12.6)),
        Terrace("rs-l1", "", l1, 1675.50, "landing"),
        Terrace("rs-f2", "", f2, 1675.50, "stair", z_end=Z_COURT, run="u+"),
    ]


# ---------------------------------------------------------------- structure (rule 4.9, C11-STR-*, DRW-01)
def structure() -> list[Element]:
    """Everything that carries a slab and is not a storey's own outer or core wall.

    Storey walls (the outer wall of each plate and the stair and lift walls) are taken from the plans.
    Lines listed here are bearing walls, beams, columns, retaining and foundation walls, with real levels.
    """
    E = Element
    out = [
        # --- lower storey (1670.00 -> carries the main-floor slab 1673.60)
        E("LW-6.2", "wall", LS((11.4, 6.2), (EAST_N, 6.2)), Z_LOWER, Z_MAIN, 0.20, "lower", "under the master/living wall"),
        E("LB-18E", "beam", LS((EAST, 6.2), (EAST, 10.95)), Z_MAIN - 0.5, Z_MAIN, 0.30, "lower", "lintel beam over the lounge's east openings"),
        E("LB-16.6E", "beam", LS((EAST_N, 1.1), (EAST_N, 6.2)), Z_MAIN - 0.5, Z_MAIN, 0.30, "lower", "lintel beam over the grandparents' east openings"),
        E("FW-18L", "wall", LS((EAST, 6.2), (EAST, 10.95)), 1667.5, Z_LOWER, 0.40, "lower", "foundation wall under the lounge's east wall, stepped to sound ground (STR-N02)"),
        E("FW-6.2N", "wall", LS((EAST_N, 6.2), (EAST, 6.2)), 1668.2, Z_LOWER, 0.40, "lower", "foundation wall under the lounge's north return (C12)"),
        E("FW-16.6", "wall", LS((EAST_N, 1.1), (EAST_N, 6.2)), 1668.6, Z_LOWER, 0.40, "lower", "foundation wall under the grandparents' east wall (C12)"),
        E("FW-15.75", "wall", LS((11.1, SOUTH_LOW), (15.4, SOUTH_LOW)), 1667.8, Z_LOWER, 0.40, "lower", "foundation wall under the girls' south wall (STR-N02)"),
        E("FW-10.95", "wall", LS((15.4, 10.95), (EAST, 10.95)), 1667.5, Z_LOWER, 0.40, "lower", "foundation wall under the lounge's south wall over the falling ground"),
        E("LB-15.75", "beam", LS((4.6, SOUTH_LOW), (15.4, SOUTH_LOW)), Z_MAIN - 0.5, Z_MAIN, 0.30, "lower", "lintel beam over the children's windows, carries the terrace lip"),
        E("LW-12.6", "wall", LS((12.6, 6.2), (12.6, 10.95)), Z_LOWER, Z_MAIN, 0.20, "lower", "hall/lounge, under main u 12.6"),
        E("LW-11.4", "wall", LS((11.4, 1.1), (11.4, 7.3)), Z_LOWER, Z_MAIN, 0.20, "lower", "dressing/bedroom, lift side"),
        E("LW-10.95", "wall", LS((6.8, 10.95), (EAST, 10.95)), Z_LOWER, Z_MAIN, 0.20, "lower", "bedrooms' north wall, lounge south wall"),
        E("LW-11.1", "wall", LS((11.1, 10.95), (11.1, SOUTH_LOW)), Z_LOWER, Z_MAIN, 0.20, "lower", "boys/girls"),
        E("LW-15.4", "wall", LS((15.4, 10.95), (15.4, SOUTH_LOW)), 1668.0, Z_MAIN, 0.25, "lower", "girls/loggia, founded below the falling ground"),
        # C13: the laundry and the family bathroom's neck cross this line; a pier stays under column C-6.8/9.5 and a beam spans the openings
        E("LW-6.8P", "wall", LS((6.8, 9.2), (6.8, 9.8)), Z_LOWER, Z_MAIN, 0.20, "lower", "pier at the laundry's south wall, under column C-6.8/9.5"),
        E("LW-6.8", "wall", LS((6.8, 10.95), (6.8, SOUTH_LOW)), Z_LOWER, Z_MAIN, 0.20, "lower", "family bathroom/boys, under the kitchen"),
        E("LB-6.8", "beam", LS((6.8, 7.3), (6.8, 10.95)), Z_MAIN - 0.45, Z_MAIN, 0.30, "lower", "over the laundry and the family bathroom's neck, on the pier LW-6.8P (C13)"),
        E("LW-7.3", "wall", LS((4.6, 7.3), (LAU_E, 7.3)), Z_LOWER, Z_MAIN, 0.20, "lower", "under the main hall's north wall; C14: ends at the laundry's east wall"),
        E("LB-7.3", "beam", LS((LAU_E, 7.3), (9.4, 7.3)), Z_MAIN - 0.45, Z_MAIN, 0.30, "lower", "over the stair's 2.15 m opening to the hall, from the laundry wall to the lift shaft (C14)"),
        E("LW-7.0", "wall", LS((LAU_E, 7.3), (LAU_E, 9.8)), Z_LOWER, Z_MAIN, 0.20, "lower", "laundry/hall (C14)"),
        E("LW-8.2", "wall", LS((8.2, 9.8), (8.2, 10.95)), Z_LOWER, Z_MAIN, 0.20, "lower", "family bathroom/hall; C14: only south of the hall's west bay"),
        E("LB-13.0", "beam", LS((4.6, 13.0), (EAST, 13.0)), Z_MAIN - 0.55, Z_MAIN, 0.40, "lower", "300 x 550 beam under the south façade"),
        E("LB-18", "beam", LS((EAST, 10.95), (EAST, 12.8)), Z_MAIN - 0.55, Z_MAIN, 0.40, "lower", "over the loggia opening"),
        E("LB-16.0", "beam", LS((15.4, 16.0), (EAST, 16.0)), Z_MAIN - 0.55, Z_MAIN, 0.30, "lower", "loggia front, carries the terrace"),
        E("LB-9.5", "beam", LS((4.6, 9.5), (8.2, 9.5)), Z_MAIN - 0.45, Z_MAIN, 0.30, "lower", "under the main hall/kitchen wall"),
        E("RC-18L", "wall", LS((EAST, 12.8), (EAST, 16.4)), 1666.6, Z_MAIN, 0.30, "lower", "loggia east RC wall (C11-STR-04)"),
        # --- main storey (1673.60 -> carries the road slab 1677.50 and the roof terraces)
        E("MW-2.0", "wall", LS((2.0, 7.3), (2.0, 13.0)), Z_MAIN, Z_ROAD, 0.30, "main", "hall/entry west wall against the hill under the garage, carries the garage"),
        E("GF-N", "wall", LS((0.0, 1.1), (6.8, 1.1)), 1673.0, Z_ROAD, 0.40, "main", "garage north foundation wall on the undug hill, footing stepped 1676.2 to 1673.0 (C12)"),
        E("MW-7.3", "wall", LS((2.0, 7.3), (6.8, 7.3)), Z_MAIN, Z_ROAD, 0.20, "main", "hall north wall, against the hill under the garage; carries the garage"),
        E("GB-4.3", "beam", LS((0.0, 4.3), (6.8, 4.3)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "beam under the garage slab, from the road-side foundation wall to the stair's wall (C12 review; longer in C13)"),
        E("GP-4.3", "column", Point(3.4, 4.3), 1673.4, Z_ROAD - 0.6, 0.35, "main", "pier on the hill under the middle of beam GB-4.3 (C13)"),
        E("GB-7.3", "beam", LS((0.0, 7.3), (2.0, 7.3)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "tie beam under the garage slab, in line with the hall's north wall (C12 review)"),
        E("MW-9.5", "wall", LS((0.0, 9.5), (2.0, 9.5)), Z_MAIN - 0.6, Z_ROAD, 0.30, "main", "porch north wall: holds the undug hill under the garage"),
        E("MB-9.5", "beam", LS((2.0, 9.5), (9.4, 9.5)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "carries the garage/hall wall"),
        E("MB-6.8", "beam", LS((6.8, 7.3), (6.8, 9.5)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "carries the garage/lobby wall (C11-STR-05)"),
        E("MB-11.6", "beam", LS((0.0, 11.6), (2.0, 11.6)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "porch front, carries the entrance porch's slab and the roof's edge over it"),
        E("MB-12.6", "beam", LS((12.6, 6.2), (12.6, 13.0)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "over the living openings, carries the office and the deck"),
        E("MB-9.4", "beam", LS((9.4, 7.3), (9.4, 13.0)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "kitchen/dining, carries the office west wall"),
        E("MB-7.3E", "beam", LS((11.4, 7.3), (12.6, 7.3)), Z_ROAD - 0.5, Z_ROAD, 0.25, "main", "carries the lobby's south wall over the hall recess"),
        E("MB-18", "beam", LS((EAST, 6.2), (EAST, 13.0)), Z_ROAD - 0.5, Z_ROAD, 0.30, "main", "lintel beam over the living room's east openings, carries the roof terrace edge"),
        E("MB-16.6", "beam", LS((EAST_N, 1.1), (EAST_N, 6.2)), Z_ROAD - 0.5, Z_ROAD, 0.30, "main", "lintel beam over the master's east openings, carries the green roof edge"),
        E("MB-1.1N", "beam", LS((13.2, 1.1), (EAST_N, 1.1)), Z_ROAD - 0.5, Z_ROAD, 0.30, "main", "lintel beam over the master's north window"),
        E("MB-13.0", "beam", LS((2.0, 13.0), (EAST, 13.0)), Z_ROAD - 0.65, Z_ROAD, 0.40, "main", "400 x 650 beam over the south glazing at road-slab level (fix round, STR-N01)"),
        E("MW-4.4", "wall", LS((4.4, 9.5), (4.4, 13.0)), Z_MAIN, Z_ROAD, 0.20, "main", "entry and guest WC/kitchen wall, carries the plant room's west wall (C13)"),
        E("MB-11.6S", "beam", LS((2.0, 11.6), (4.4, 11.6)), Z_ROAD - 0.6, Z_ROAD, 0.30, "main", "over the guest WC, carries the road hall's south wall (C13, stmt-043)"),
        E("MB-1.1S", "beam", LS((6.8, 1.1), (9.4, 1.1)), 1675.2, 1676.5, 0.25, "main", "the stair's north wall between its two windows: a 1.3 m deep RC band at the upper half-landing, tying the two piers (C13, stmt-040)"),
        E("MW-6.2", "wall", LS((11.4, 6.2), (EAST, 6.2)), Z_MAIN, Z_ROAD, 0.20, "main", "master/living masonry"),
        E("MW-11.4", "wall", LS((11.4, 1.1), (11.4, LIFT_N)), Z_MAIN, Z_ROAD, 0.20, "main", "ensuite/dressing"),
        E("MW-SE", "wall", LS((EAST, 11.6), (EAST, 13.0), (16.4, 13.0)), Z_MAIN, Z_ROAD, 0.30, "main", "solid SE L-wall (C11-STR-06)"),
        E("RC-0", "retaining", LS((0.0, 9.5), (0.0, 11.6)), Z_MAIN - 0.9, Z_ROAD, 0.35, "main", "porch west wall, holds 0.8-1.0 m of ground"),
        # --- road storey (1677.50 -> carries the roof)
        E("RW-9.5", "wall", LS((0.0, 9.5), (6.8, 9.5)), Z_ROAD, Z_ROAD + 3.3, 0.20, "road", "garage/hall fire wall"),
        E("RW-6.8", "wall", LS((6.8, 7.3), (6.8, 9.5)), Z_ROAD, Z_ROAD + 3.3, 0.20, "road", "garage/lobby fire wall, on beam MB-6.8"),
        E("RB-5.05", "beam", LS((0.0, 5.05), (6.8, 5.05)), Z_ROAD + 2.7, Z_ROAD + 3.3, 0.30, "road", "garage roof beam on the shutter pier (C11-STR-10)"),
        E("RB-11.6", "beam", LS((2.0, 11.6), (4.4, 11.6)), Z_ROAD + 2.7, Z_ROAD + 3.3, 0.25, "road", "lintel over the entrance hall's south window, carries the roof (C13, stmt-043)"),
        E("RB-1.1S", "beam", LS((6.8, 1.1), (9.4, 1.1)), Z_ROAD + 2.6, Z_ROAD + 3.3, 0.25, "road", "lintel over the stair's tall north window, carries the roof (C13, stmt-040)"),
        E("RB-9.4S", "beam", LS((9.4, 1.1), (9.4, LIFT_N)), Z_ROAD + 2.5, Z_ROAD + 3.3, 0.25, "road", "lintel over the stair's east window, carries the roof (C13, stmt-040)"),
        E("RW-12.6", "wall", LS((12.6, 7.3), (12.6, 13.0)), Z_ROAD, Z_ROAD + 3.3, 0.40, "road", "office/lobby east wall"),
        E("RW-9.4", "wall", LS((9.4, 9.5), (9.4, 13.0)), Z_ROAD, Z_ROAD + 3.3, 0.20, "road", "office west wall"),
            ]
    # continuous columns on v 13.0, footing to the slab they carry (C11-STR-03)
    for u in COLS_S:
        top = Z_ROAD + 3.3 if u <= 12.6 else Z_ROAD
        out.append(E(f"C-{u:g}/13", "column", Point(u, 13.0), 1666.6 if u >= 15 else 1668.6, top, 0.35, "all",
                     "continuous RC column, footing to " + ("road roof" if u <= 12.6 else "roof terrace")))
    out.append(E("C-6.8/9.5", "column", Point(6.8, 9.5), Z_MAIN, Z_ROAD, 0.30, "main", "main storey only, standing on the lower pier LW-6.8P"))
    out.append(E("C-18/10.95", "column", Point(EAST, 10.95), 1667.5, Z_ROAD, 0.35, "all", "SE corner over the loggia opening (STR-N03)"))
    # balcony columns and edge beam (C11-THM-03, self-supporting balconies)
    # east balcony: two columns standing on the garden terrace's east wall (u 20.25), edge beam over them
    for v in (TERR_N + 0.15, 12.65):
        out.append(E(f"C-B/{v:g}", "column", Point(TERR, v), Z_TLOW, Z_MAIN, 0.30, "all", "balcony column, stands on the terrace wall FW-20.25"))
    # C14: the balcony's corner piece (v 13.0-14.2) spans from the loggia's east RC wall to a third column at the edge beam's south end
    out.append(E(f"C-B/{BALC_S - 0.15:g}", "column", Point(TERR, BALC_S - 0.15), 1666.0, Z_MAIN, 0.30, "all",
                 "balcony corner column, in the lawn south of the garden terrace, footing below the natural ground (C14)"))
    out.append(E("BB-14.2", "beam", LS((EAST, BALC_S), (TERR, BALC_S)), Z_MAIN - 0.45, Z_MAIN, 0.30, "lower",
                 "south edge of the balcony's corner piece, from the loggia's east wall RC-18L to the corner column (C14)"))
    out.append(E("LB-14.2", "beam", LS((15.4, BALC_S), (EAST, BALC_S)), Z_MAIN - 0.45, Z_MAIN, 0.30, "lower",
                 "south edge of the walkway across the pergola bay, from the girls' wall LW-15.4 to the loggia's east wall RC-18L (C14)"))
    # master balcony in the north-east recess: two columns at the east edge of the grandparents' terrace
    for v in (2.75, 6.05):
        out.append(E(f"C-M/{v:g}", "column", Point(BALC_M - 0.15, v), 1668.0, Z_MAIN, 0.30, "all", "master balcony column, footing below the natural ground"))
    out.append(E("BB-M", "beam", LS((BALC_M - 0.15, 2.6), (BALC_M - 0.15, 6.2)), Z_MAIN - 0.45, Z_MAIN, 0.30, "lower", "master balcony edge beam"))
    # foundations and retaining walls carrying the lower-floor slabs and the garden terrace
    out += [
        E("FW-20.25", "retaining", LS((TERR, TERR_N), (TERR, 12.8)), 1666.5, Z_TLOW, 0.30, "lower", "garden terrace east wall, carries two balcony columns (C11-GEO-03)"),
        E("FW-8.3T", "retaining", LS((EAST, TERR_N), (TERR, TERR_N)), 1667.2, Z_TLOW, 0.30, "lower", "garden terrace north wall: the upper lawn's fill on one side, the cistern on the other"),
        E("FW-12.8T", "wall", LS((EAST, 12.8), (TERR, 12.8)), 1666.6, Z_TLOW, 0.30, "lower", "garden terrace south wall with the garden store's door from the lawn; store 3 m² at the south end, cistern beyond (floor 1667.7, about 9 m³, 0.6 m hatch)"),
        E("FW-17.1", "wall", LS((11.8, 17.12), (EAST, 17.12)), 1666.8, Z_WALK, 0.25, "lower", "carries the walk slab along the children's rooms and the loggia front"),
        E("FW-11.8", "wall", LS((11.8, 16.0), (11.8, 17.12)), 1668.6, Z_WALK, 0.25, "lower", "end of the walk slab"),
        E("FW-23.45U", "wall", LS((STAIR_E, TERR_N - 2.24), (STAIR_E, PLAT_S)), 1666.4, Z_TLOW, 0.25, "lower", "east wall of the stair head and the upper flight; landings are RC slabs between it and GW-22"),
        E("FW-23.45L", "wall", LS((STAIR_E, STAIR_N), (STAIR_E, TERR_N - 2.24)), 1666.4, Z_TLOW - 8 * 0.14875, 0.25, "lower", "east wall of the lower flight, top at the landing level"),
        E("FW-9.8P", "wall", LS((TERR, PLAT_S), (STAIR_E, PLAT_S)), 1666.4, Z_TLOW, 0.25, "lower", "south wall of the platform at the stair head"),
        E("FW-8.3L", "retaining", LS((TERR, TERR_N), (UP_E, TERR_N)), 1666.6, Z_TLOW, 0.25, "lower", "south wall of the upper lawn, under the platform's north edge"),
        E("GW-22", "retaining", LS((UP_E, LAWN_N), (UP_E, TERR_N)), 1666.6, Z_TLOW, 0.30, "lower", "garden wall between the upper lawn and the main lawn, 2.4 m seen from below, drained; the lawn stair runs along its east face (C12)"),
        E("GW-E", "retaining", LS((lawn_edge(LAWN_N) + 0.17, LAWN_N), (lawn_edge(LAWN_S) + 0.17, LAWN_S)), 1664.9, Z_LAWN, 0.30, "site",
          "east garden wall holding the main lawn, 1.6-2.1 m seen from below, founded below the natural ground, drained (C12)"),
        E("FW-16.0", "wall", LS((15.4, 16.0), (EAST, 16.0)), 1667.4, Z_LOWER, 0.30, "lower", "loggia front foundation wall"),
        E("FW-13.4", "wall", LS((15.4, 13.4), (EAST, 13.4)), 1667.6, Z_LOWER, 0.20, "lower", "loggia slab mid support"),
        E("FW-15.4", "wall", LS((15.4, 6.2), (15.4, 10.95)), 1668.6, Z_LOWER, 0.20, "lower", "ground beam under the lounge slab"),
        E("RW-W1", "retaining", LS((bline(11.6, 2.05), 11.6), (0.0, 11.6)), Z_COURT - 0.6, Z_FORE, 0.40, "site", "W1: forecourt edge over the court, carries the forecourt deck"),
        E("RW-W2", "retaining", LS((bline(11.6, 0.18), 11.6), (bline(17.12, 0.18), 17.12)), 1673.0, 1678.30, 0.35, "site", "W2: road-edge wall with a 0.7 m RC vehicle parapet + rail; one drained RC U-trough with W3 and the flights on a common base at 1673.0 (fix round, GEO-03)"),
        E("RW-W3", "retaining", LS((bline(11.6, 1.875), 11.6), (bline(15.545, 1.875), 15.545), (F2_U1 - 0.5, 15.545)), Z_COURT - 0.6, 1677.45, 0.35, "site", "W3: inner edge of the road stair, holds the stair over the court"),
        E("RW-W4a", "retaining", LS((bline(17.27, 0.30), 17.27), (-6.5, 17.27)), 1674.9, 1677.6, 0.30, "site", "W4: south wall of the corner landing, top follows the bank, guard on top"),
        E("RW-W4b", "retaining", LS((-6.5, 17.27), (-3.0, 17.27)), Z_COURT - 0.6, 1676.0, 0.30, "site", "W4: south wall of the second flight, guard on top"),
        E("RW-W4c", "retaining", LS((-3.0, 17.27), (-0.4, 17.27)), Z_COURT - 0.6, 1674.7, 0.30, "site", "W4: south edge of the court"),
        E("LIFT-PIT", "retaining", LS((9.4, LIFT_N), (11.4, LIFT_N), (11.4, 7.3), (9.4, 7.3), (9.4, LIFT_N)), 1668.8, Z_LOWER, 0.25, "lower", "tanked lift pit 1.2 m, gravity drain east (C11-WAT-05)"),
        E("LIFT-OVR", "wall", LS((9.4, LIFT_N), (11.4, LIFT_N), (11.4, 7.3), (9.4, 7.3), (9.4, LIFT_N)), Z_ROAD + 3.3, Z_ROAD + 4.1, 0.20, "road", "lift overrun upstand 0.8 m behind the roof louvre (C11-CIR-02)"),
        E("PB-F", "beam", LS((-0.2, 5.6), (-1.65, 8.6)), 1676.6, Z_FORE, 0.30, "road", "forecourt deck pier line (C11-GEO-02)"),
        E("PB-8.6", "beam", LS((bline(8.6, 0.5), 8.6), (0.0, 8.6)), 1676.6, Z_FORE, 0.30, "road", "forecourt deck beam on v 8.6"),
        E("PB-W", "beam", LS((bline(8.6, 0.5), 8.6), (bline(11.6, 0.5), 11.6)), 1676.6, Z_FORE, 0.30, "road", "forecourt deck beam 0.5 m inside the road boundary"),
        E("MW-0F", "wall", LS((0.0, 1.1), (0.0, 9.5)), 1674.0, Z_FORE, 0.45, "main", "garage west foundation wall below the shutters, on the undug hill, footing stepped (C12)"),
        # north pile wall: detached from the house by a 0.2 m drained cavity, toes deep, cap stepping with the ground (GEO-N01)
        # C12: nothing is dug along the north boundary west of the stair any more, so the pile runs N1-N3 (6.8 m) are gone;
        # a short return holds the hill on the west side of the stair pit
        # C13: with no room north of the main hall, the pile run is C12's again
        E("PW-W", "retaining", LS((6.2, 0.40), (6.2, 6.65)), 1666.0, 1673.6, 0.45, "site",
          "secant Ø450 piles on the west side of the stair pit, 0.2 m drained cavity to the house wall u 6.8; C12's return, run on to v 6.65 (C13, stmt-055)"),
        # C13, stmt-055 (owner's choice B of C11F-STR-02): the walls that hold the hill stand apart from the house on its two buried sides.
        # The north pile wall was already detached (C11F-GEO-02); these runs continue it round the west side of the lower floor, each with
        # a 0.2 m drained cavity between the piles and the house wall. The house walls behind them are lined, not earth-retaining.
        E("PW-L7", "retaining", LS((6.2, 6.65), (3.95, 6.65)), 1666.0, 1673.8, 0.45, "site",
          "secant Ø450 piles north of the lower service wing, 0.2 m drained cavity to the house wall v 7.3 (C13, stmt-055)"),
        E("PW-L4", "retaining", LS((3.95, 6.65), (3.95, 16.0)), 1666.0, 1673.0, 0.45, "site",
          "secant Ø450 piles west of the lower service wing, 0.2 m drained cavity to the house wall u 4.6; cap under the main floor's slab and the court (C13, stmt-055)"),
        E("PW-N4", "retaining", LS((6.2, 0.40), (11.4, 0.40)), 1664.5, 1671.8, 0.45, "site", "secant Ø450 piles, toe 1664.5"),
        E("PW-N5", "retaining", LS((11.4, 0.40), (16.0, 0.40)), 1667.0, 1670.2, 0.45, "site", "secant Ø450 piles, toe 1667.0"),
    ]
    for i, (u, v) in enumerate(((-0.2, 5.6), (-1.65, 8.6), (bline(8.6, 0.5), 8.6), (bline(11.6, 0.5), 11.6))):
        out.append(E(f"P-F{i + 1}", "column", Point(u, v), 1674.0, Z_FORE, 0.40, "site", "forecourt deck pier"))
    return out


STAIR_REST = 1.40  # the owner's REST 1.40: the half-landing at the north end, and the same depth for the floor landing at the south end
STAIR_GAP = 0.20  # the open well between the two lanes
STAIR_RISERS = 12  # risers in each flight; 11 goings, the twelfth riser steps onto the landing


def indoor_stair() -> dict:
    """The one indoor stair, as numbers (rule 5.2, stmt-056: "all the calculations should make sense there").

    A dog-leg in the box STAIR on every floor. From each floor the EAST lane climbs north to a half-landing against the north wall;
    from there the WEST lane climbs south and arrives on the next floor's landing at the south end of the box. Four flights of twelve
    risers. The plans, the checks and the 3D model all read this function.
    """
    u0, v0, u1, v1 = STAIR
    w = (u1 - u0 - STAIR_GAP) / 2  # lane width on the grid lines
    fn, fs = v0 + STAIR_REST, v1 - STAIR_REST  # the flights run between these two lines
    going = (fs - fn) / (STAIR_RISERS - 1)
    west, east = (u0, u0 + w), (u1 - w, u1)
    flights, landings = [], []
    levels = [("lower", Z_LOWER), ("main", Z_MAIN), ("road", Z_ROAD)]
    for (ka, za), (kb, zb) in zip(levels, levels[1:]):
        zr = round((za + zb) / 2, 3)
        rise = (zb - za) / (2 * STAIR_RISERS)
        flights.append({"id": f"{ka}-up-1", "lane": "east", "u": east, "v_from": fs, "v_to": fn, "z_from": za, "z_to": zr,
                        "risers": STAIR_RISERS, "rise": rise, "going": going})
        landings.append({"id": f"rest-{ka}", "u": (u0, u1), "v": (v0, fn), "z": zr, "what": f"half-landing between {ka} and {kb}"})
        flights.append({"id": f"{ka}-up-2", "lane": "west", "u": west, "v_from": fn, "v_to": fs, "z_from": zr, "z_to": zb,
                        "risers": STAIR_RISERS, "rise": rise, "going": going})
    for k, z in levels:
        landings.append({"id": f"floor-{k}", "u": (u0, u1) if k != "lower" else east, "v": (fs, v1), "z": z, "what": f"{k} floor landing"})
    # clear width: lane on the grid lines minus the wall face on one side (0.125 m of a 0.25 m RC wall) and a 0.05 m handrail on each side.
    # One flight in four, the west flight from the lower half-landing to the main floor, runs beside the lower storey's 0.40 m wall
    # (face 0.20 m inside the grid line): it is 0.075 m narrower (review D-11)
    wall_bal, wall_bal_min = round(w - 0.125, 3), round(w - 0.20, 3)
    return {"box": STAIR, "lane_w": w, "wall_bal": wall_bal, "wall_bal_min": wall_bal_min, "clear_w": round(wall_bal - 0.10, 3),
            "clear_w_min": round(wall_bal_min - 0.10, 3), "going": going, "rest": STAIR_REST, "rest_clear": round(STAIR_REST - 0.125, 3),
            "gap": STAIR_GAP, "flights": flights, "landings": landings,
            # headroom under the flight above, measured vertically: one storey less the flight's waist, 0.28 m measured vertically (D-11)
            "headroom": {"lower→main": round(Z_MAIN - Z_LOWER - 0.28, 2), "main→road": round(Z_ROAD - Z_MAIN - 0.28, 2)}}


# People standing in the lift car, drawn on every plan and in the 3D model (stmt-056: "how many people can be inside the lift? Can you
# draw them actually there?"). Offsets (du, dv) from the car's centre in metres; each person is a 0.52 x 0.32 m shoulder ellipse.
# Four stand close without touching (comfortable for three); the rating plate of a 630 kg car says 8, shoulder to shoulder.
LIFT_PEOPLE = [(-0.28, -0.38), (0.28, -0.38), (-0.28, 0.14), (0.28, 0.14)]


def lift_car_rect() -> tuple[float, float, float, float]:
    """The lift car inside the shaft: 1.10 m wide (u) x 1.40 m deep (v), door on the south (hall) side."""
    a0, b0, a1, b1 = LIFT
    cu = (a0 + a1) / 2
    return (cu - 0.55, b1 - 0.30 - 1.40, cu + 0.55, b1 - 0.30)


def outdoor_stairs() -> list[OutdoorStair]:
    """Rule 4.11 / C11-ARR-01..03: every outdoor stair with its flights and landings."""
    rs = OutdoorStair("road stair", "road → arrival court", [
        Flight("rs-f1", 12, round((Z_FORE - 1675.50) / 12, 4), 0.32, 1.40, Z_FORE, 1675.50),
        Flight("rs-f2", 12, round((1675.50 - Z_COURT) / 12, 4), 0.32, 1.40, 1675.50, Z_COURT),
    ], ["rs-head", "rs-l1"], landing_min=1.40, handrails="both sides; canopy over L1 and F2", width_clear=1.40)
    cs = OutdoorStair("court stair", "arrival court → garden walk (lower floor)", [
        Flight(f"cs-f{i + 1}", 8, round(CS_DROP / 8, 5), 0.34, 1.27, round(Z_COURT - CS_DROP * i, 3), round(Z_COURT - CS_DROP * (i + 1), 3)) for i in range(3)
    ], ["court", "cs-l1", "cs-l2", "walk-s"], landing_min=1.20, handrails="both sides", width_clear=1.27)  # 1.27 m kerb to wall
    ls = OutdoorStair("lawn stair", "garden terrace and upper lawn → main lawn", [
        Flight("ls-f1", 8, 0.14875, 0.32, 1.30, Z_TLOW, round(Z_TLOW - 8 * 0.14875, 3)),
        Flight("ls-f2", 8, 0.14875, 0.32, 1.30, round(Z_TLOW - 8 * 0.14875, 3), Z_LAWN),
    ], ["ls-top", "ls-l1", "lawn"], landing_min=1.20, handrails="both sides", width_clear=1.30)
    return [rs, cs, ls]


def option() -> Option:
    road, main, lower = road_level(), main_level(), lower_level()
    main.terraces += road_stair_terraces()
    return Option(
        "C14", "C13 with a bigger lawn and an open lower stair", "C13 + the owner's review of 6 Dec 2026 (stmt-056)",
        "The same house and garden as C12, with fewer small rooms. Every room with a toilet, a shower or a basin reaches an outside wall: the main floor's WC at the front "
        "beside the door, one family bathroom in the south-west corner, and the grandparents' ensuite on their east wall.",
        {"road": road, "main": main, "lower": lower},
        Z_LAWN, TERR, [],
        {"ew": [(10.4, "through the kitchen, living room and lounge"),
                (4.2, "through the garage, the undug hill, the stair, the grandparents' room and both lawns"),
                (16.6, "along the court stair, the garden walk and the lawn"),
                (14.0, "through the court, the children's rooms and the loggia")],
         "ns": [(-1.8, "through the forecourt, its deck, W1 and the court"),
                (5.6, "through the garage, the hill under it, kitchen, family bathroom and the court stair"),
                (10.4, "through the lift and its pit, the halls, dining and the boys' room"),
                (22.7, "through the lawn stair, its platform and the main lawn")]},
    )


RISERS = {"rs-f1": 12, "rs-f2": 12, "cs-f1": 8, "cs-f2": 8, "cs-f3": 8, "ls-f1": 8, "ls-f2": 8}
# C11-WAT-03: structural slab set down under terraces over heated rooms; lower slabs over the store, cistern and crawl void too
SETDOWN = {"t-south": 0.25, "deck-r": 0.25, "green-r": 0.25, "roof-wc": 0.25, "t-low": 0.20, "loggia": 0.20, "walk-e": 0.20, "walk-m": 0.20,
           "ls-top": 0.20, "ls-l1": 0.20}


def build() -> Option:
    """The option with drawing attributes: riser counts, terrace set-downs, the qibla."""
    opt = option()
    for lv in opt.levels.values():
        for t in lv.terraces:
            if t.id in RISERS:
                t.risers = RISERS[t.id]
            t.setdown = SETDOWN.get(t.id, 0.0)
    opt.qibla_bearing = QIBLA
    import engine

    engine.TREE_OVERRIDE = TREES
    return opt


# WC pans for the sightline test (C11-KB-03, §7 check 17): (level, room, centre)
WC_PANS = [("main", "wc-m", (2.6, 12.3)), ("main", "ens", (9.75, 3.7)),
           ("lower", "lav", (5.27, 13.55)), ("lower", "gens", (13.9, 5.75))]

# Rooms that are not bathrooms but have a tap (stmt-040: "every place with water running, it needs to have a window outside")
TAP_ROOMS = [("main", "kitchen", "sink"), ("lower", "lounge", "tea bar sink"), ("lower", "laundry", "washing machine and sink")]

# three medium deciduous trees on the middle of the bank (LND-04): Zagros maple, Cercis, Pistacia atlantica
TREES = [(25.8, 3.6), (22.0, 11.6), (19.6, 15.6)]  # on the main lawn, where little or no soil is added and 2 m or more from the east wall (C12 review)

# Water on every outdoor surface (C11-WAT-01..08, §7 check 9): fall direction (unit u, v), outlets, overflow
WATER = {
    "t-south": ((0, 1), [(8.5, 15.9), (14.8, 15.9)], (11.25, 16.3), "inverted roof 1:60 to the south edge; outlets inside the terrace; slot channels at the 3 sliders"),
    "roof": ((0, 1), [(3.0, 12.6), (8.0, 12.6)], (5.5, 12.95), "road-level roof: 1:60 to two outlets on the south parapet, overflow scupper; ladder and anchor line from the roof terrace"),
    "walk-e": ((0, 1), [(16.3, 17.0), (17.6, 17.0)], (17.0, 17.1), "walk slab 1:60 to a channel on its south edge"),
    "walk-m": ((0, 1), [(12.6, 17.0), (14.6, 17.0)], (13.6, 17.1), "walk slab 1:40 to a channel on its south edge"),
    "balc-e": ((1, 0), [(20.3, TERR_N + 0.6), (20.3, 12.6)], (20.35, 10.8), "uninsulated, 1:60 to the edge gutter, drips"),
    "balc-m": ((1, 0), [(18.85, 3.0), (18.85, 5.8)], (18.9, 4.5), "uninsulated, 1:60 to the edge gutter"),
    "deck-r": ((1, 0), [(17.6, 7.5), (17.6, 12.0)], (17.9, 9.8), "pedestal pavers, 1:60 east; channel at the lobby and office doors"),
    "green-r": ((1, 0), [(16.1, 1.6), (16.1, 5.8)], (16.5, 3.6), "extensive green roof, root-resistant membrane; never north"),
    "roof-wc": ((0, 1), [(2.6, 12.85), (3.8, 12.85)], (3.2, 12.95), "small flat roof over the guest WC, 1:60 to an outlet on the south parapet, overflow scupper"),
    "fore": ((-1, 0), [(-0.5, 2.0), (-2.6, 6.8)], (-3.4, 9.0), "1.5-2 % to a DN200 channel 0.8 m inside a crest along the boundary; slot drain across each opening"),
    "rs-head": ((1, 0), [(-5.2, 11.8), (-5.9, 11.7)], (-5.5, 11.75), "30 mm hump at the gate and a 150 mm slot drain across the stair head, so road water never runs down the stair (WAT-N01)"),
    "fore-deck": ((-1, 0), [(-2.0, 9.5), (-3.2, 11.3)], (-3.4, 10.5), "deck falls to the boundary channel"),
    "porch": ((0, 1), [(1.0, 11.5), (1.9, 10.6)], (1.0, 11.6), "slot drain at the door, falls into the court"),
    "porch-r": ((-1, 0), [(0.3, 10.0), (0.3, 11.2)], (0.1, 10.6), "covered; 1:60 west to the forecourt's channel; slot drain at the door"),
    "court-w": ((0, 1), [(4.3, 15.8), (-2.8, 16.9)], (0.8, 15.9), "1:60 to a channel on the south edge, SE and SW gullies, DN150 outfall down the stair band; snow pit at the NW corner"),
    "loggia": ((0, 1), [(16.0, 15.9), (17.6, 15.9)], (16.8, 16.0), "suspended slab, 1:60 to a channel at the front"),
    "t-low": ((1, 0), [(20.1, 8.8), (20.1, 12.3)], (20.15, 10.5), "suspended slab, 1:60 east, outlets on the east wall into the cistern"),
    "pad-g": ((1, 0), [(18.8, 3.2), (18.8, 4.6)], (18.9, 3.9), "paving on the ground, 1:60 east to a channel at the lawn edge"),
    "lawn-up": ((1, 0), [(21.8, 2.0), (21.8, 7.0)], (21.9, 4.5), "1:60 east to a slot drain behind the garden wall GW-22; heel drain and weep pipes through the wall"),
    "walk-s": ((0, 1), [(10.5, 17.0), (15.0, 17.0)], (12.8, 17.1), "1:40 cross-fall to a channel, catch pits every 1.5 m of drop"),
    "lawn": ((1, 0), [(28.5, 3.0), (23.5, 13.0)], (25.8, 8.5), "1:60 east to a slot drain behind the east wall GW-E; heel drain, weep pipes, overflow to the level spreader; swale at the north cut"),
}
