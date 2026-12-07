"""TV places in C15's living room and lounge (rule 3.4, stmt-076, stmt-094): direct sun on the screen, windows mirrored in it, glass beside it, who sees it. Run from this folder: `python tv_places.py`. A simple model: flat horizon, solar time, one seat, a 1.45 x 0.82 m screen."""
import math, sys
sys.path.insert(0, ".")
import engine as E
LAT = math.radians(34.97)
BU = E.U_BEARING + E.TRUE_NORTH          # true bearing of +u
def sun(dec_deg, minute):                 # minutes from solar noon -> unit vector towards the sun in (u, v, z), or None
    dec = math.radians(dec_deg); H = math.radians(minute / 4)
    alt = math.asin(math.sin(LAT)*math.sin(dec) + math.cos(LAT)*math.cos(dec)*math.cos(H))
    if alt <= math.radians(1): return None
    az = math.degrees(math.atan2(math.sin(H), math.cos(H)*math.sin(LAT) - math.tan(dec)*math.cos(LAT))) + 180
    r = math.radians(az - BU)
    return (math.cos(alt)*math.cos(r), math.cos(alt)*math.sin(r), math.sin(alt))
# glass: (name, axis, at, lo, hi, sill, head); axis "v" = wall on a line v=at spanning u lo..hi; "u" = wall u=at spanning v lo..hi
ROOMS = {
 "living": dict(glass=[("south door", "v", 13.0, 12.7, 15.1, 0.05, 2.3), ("south window", "v", 13.0, 15.7, 16.3, 0.9, 2.2),
                       ("east door", "u", 18.0, 9.1, 10.9, 0.05, 2.3), ("east window", "u", 18.0, 6.7, 8.5, 0.9, 2.2)],
                cover=[("v", 13.0, 14.0, 2.6)],          # canopy over the south glass: 1.0 m deep, 2.6 m up (assumed height)
                box=(12.6, 6.2, 18.0, 13.0),
                watchers={"hall, at the living room's opening": (12.3, 8.05), "middle of the hall": (9.0, 8.4), "dining table": (11.5, 11.0),
                          "south terrace, at the door": (13.9, 14.6), "east balcony": (19.2, 10.0)},
                doors=[("u", 12.6, 7.45, 8.65), ("u", 12.6, 10.0, 12.6), ("v", 13.0, 12.7, 15.1), ("u", 18.0, 9.1, 10.9)],
                cands={"A west side, on the screen (as drawn), facing east": ((14.2, 8.1), (1, 0), (16.9, 8.1)),
                       "B north wall, facing south": ((15.3, 6.3), (0, 1), (15.3, 9.6)),
                       "C west wall, between the two openings (1.35 m of wall)": ((12.7, 9.3), (1, 0), (16.0, 9.3)),
                       "D east wall, north of the door, facing west": ((17.9, 7.6), (-1, 0), (14.6, 7.6)),
                       "E south wall, in the solid corner, facing north": ((17.15, 12.9), (0, -1), (17.15, 9.6))}),
 "lounge": dict(glass=[("south door", "v", 10.95, 15.8, 17.6, 0.05, 2.3), ("east door", "u", 18.0, 9.0, 10.8, 0.05, 2.3),
                       ("east window", "u", 18.0, 6.6, 8.4, 0.9, 2.2)],
                cover=[("v", 10.95, 13.0, 3.3), ("u", 18.0, 20.25, 3.3)],   # the living room over the porch; the balcony over the garden terrace
                box=(12.6, 6.2, 18.0, 10.95),
                watchers={"hall, at the lounge's opening": (12.3, 9.35), "middle of the hall": (10.0, 9.0),
                          "garden terrace": (19.2, 9.9), "porch": (16.7, 12.0)},
                doors=[("u", 12.6, 8.0, 10.7), ("v", 10.95, 15.8, 17.6), ("u", 18.0, 9.0, 10.8)],
                cands={"A north wall, west end (as drawn), facing south": ((13.75, 6.75), (0, 1), (14.6, 9.6)),
                       "B west wall, north of the hall's opening, facing east": ((12.7, 7.1), (1, 0), (16.0, 7.4)),
                       "C east wall, between window and door? (0.6 m of wall: no room)": None,
                       "D south wall, west part (the girls' room behind it), facing north": ((14.0, 10.85), (0, -1), (14.0, 7.8))}),
}
def hit(p, d, g):
    """Where the ray p + t d meets the wall plane of g: the point if it lies in g's rectangle."""
    _, ax, at, lo, hi, z0, z1 = g
    k = 1 if ax == "v" else 0
    if abs(d[k]) < 1e-9: return None
    t = (at - p[k]) / d[k]
    if t <= 1e-6: return None
    q = [p[i] + t*d[i] for i in range(3)]
    return q if lo <= q[1-k] <= hi and z0 <= q[2] <= z1 else None
def covered(p, d, covers):
    for ax, a0, a1, z in covers:
        k = 1 if ax == "v" else 0
        if d[2] <= 0: continue
        t = (z - p[2]) / d[2]
        if t > 0 and a0 <= p[k] + t*d[k] <= a1: return True
    return False
def screen_pts(c, n, w=1.45, h=0.82, zc=1.1):
    tx, ty = -n[1], n[0]
    return [(c[0] + tx*a, c[1] + ty*a, zc + b) for a in [w*(i/8 - 0.5) for i in range(9)] for b in [h*(j/4 - 0.5) for j in range(5)]]
for room, R in ROOMS.items():
    print("==", room)
    for name, cand in R["cands"].items():
        if cand is None: print(" ", name); continue
        c, n, eye = cand
        pts = screen_pts(c, n)
        out = []
        for label, dec in (("21 Dec", -23.44), ("21 Mar/Sep", 0.0), ("21 Jun", 23.44)):
            mins = 0; first = last = None
            for m in range(-480, 481, 2):
                s = sun(dec, m)
                if s is None or s[0]*n[0] + s[1]*n[1] <= 0.02: continue
                lit = 0
                for p in pts:
                    for g in R["glass"]:
                        if hit(p, s, g) and not covered(p, s, R["cover"]): lit += 1; break
                if lit >= len(pts) * 0.2:
                    mins += 2; first = m if first is None else first; last = m
            f = lambda m: "%d:%02d" % divmod(int(12*60 + m), 60)
            out.append(f"{label} {mins/60:.1f} h" + (f" ({f(first)}–{f(last)} solar)" if mins else ""))
        # windows mirrored in the screen, seen from the seat
        e = (eye[0], eye[1], 1.1)
        dist = (e[0]-c[0])*n[0] + (e[1]-c[1])*n[1]
        em = (e[0] - 2*dist*n[0], e[1] - 2*dist*n[1], e[2])
        mir = {}
        for p in pts:
            d = tuple(p[i] - em[i] for i in range(3))
            for g in R["glass"]:
                if hit(p, d, g): mir[g[0]] = mir.get(g[0], 0) + 1; break
        mirs = ", ".join(f"{k} in {v*100//len(pts)}% of the screen" for k, v in mir.items()) or "no window"
        # glass beside the screen in the viewer's sight (within 30° of the line to the screen)
        ax = math.atan2(c[1]-e[1], c[0]-e[0]); beside = []
        for g in R["glass"]:
            gc = (g[2], (g[3]+g[4])/2) if g[1] == "u" else ((g[3]+g[4])/2, g[2])
            a = abs((math.degrees(math.atan2(gc[1]-e[1], gc[0]-e[0]) - ax) + 180) % 360 - 180)
            if a < 30: beside.append(f"{g[0]} {a:.0f}° off")
        # who sees the screen's face: a straight line from the watcher to the screen's middle through a door or opening
        seen = []
        for wname, w in R["watchers"].items():
            d = (c[0]-w[0], c[1]-w[1])
            if d[0]*n[0] + d[1]*n[1] >= -0.05: continue      # looks at its back or edge
            b = R["box"]; inside = b[0] < w[0] < b[2] and b[1] < w[1] < b[3]
            ok = inside
            for ax_, at, lo, hi in R["doors"]:
                k = 1 if ax_ == "v" else 0
                if abs(d[k]) < 1e-9: continue
                t = (at - w[k]) / d[k]
                if 0 < t < 1 and lo <= w[1-k] + t*d[1-k] <= hi: ok = True
            if ok: seen.append(wname)
        vd = math.dist(eye, c)
        print(f"  {name}\n     sun on the screen: {'; '.join(out)}\n     mirrored: {mirs}\n     glass beside the screen: {', '.join(beside) or 'none'}"
              f"\n     seen from: {', '.join(seen) or 'nowhere outside the room'}\n     seat {vd:.1f} m away")
