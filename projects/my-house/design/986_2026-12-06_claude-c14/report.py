"""index.html for C14: the judge's result, the owner's questions answered, what changed from C13, a reason for every room, the drawings, the checks, the decisions."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

import design as D
import engine as E
import shots
import checks as C
from report_text import ANSWERED, ANSWERS, CHANGES, DECISIONS, IDEA, LIMITS, REASONS, REVIEW, REVIEW_C13, STANDS
from shapely.ops import unary_union

CSS = """
:root{--ink:#1d2f3a;--muted:#5c6a73;--line:#ddd8cc;--bg:#fbfaf6;--card:#fff;--ok:#2f7d5b;--warn:#a5671b;--bad:#b23a48;--accent:#1f6f6a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Helvetica,Arial,sans-serif}
main{max-width:1320px;margin:0 auto;padding:0 18px 90px}
header{padding:30px 0 6px}
h1{font-size:32px;margin:0 0 6px;line-height:1.2}
h2{font-size:24px;margin:56px 0 12px;border-top:2px solid var(--line);padding-top:26px;scroll-margin-top:60px}
h3{font-size:17px;margin:26px 0 8px;color:var(--accent)}
.sub{color:var(--muted)}
.notice{background:#fff4e0;color:#5b4210;border:1px solid #ecd3a3;padding:10px 14px;border-radius:6px;margin:14px 0;font-size:14.5px}
nav{position:sticky;top:0;background:rgba(251,250,246,.96);border-bottom:1px solid var(--line);padding:9px 0;z-index:5;margin:0 -18px;padding-left:18px}
nav a{margin-right:14px;color:var(--accent);text-decoration:none;font-weight:600;font-size:14px;white-space:nowrap}
table{border-collapse:collapse;width:100%;margin:8px 0 16px;font-size:14.5px}
th,td{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600}
.pass{color:var(--ok);font-weight:700}.manual{color:var(--muted);font-weight:700}.open{color:var(--warn);font-weight:700}.FAIL,.MISS{color:var(--bad);font-weight:700}
figure{margin:10px 0 18px}
figure img{width:100%;border:1px solid var(--line);border-radius:8px;background:#fbfaf6;display:block}
figcaption{font-size:14px;color:var(--muted);margin-top:6px}
figcaption b{color:var(--ink)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.split{display:grid;grid-template-columns:3fr 2fr;gap:22px;align-items:start}
@media (max-width:900px){.two,.split{grid-template-columns:1fr}}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:14px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.card b{display:block;font-size:24px;line-height:1.2}
.card span{color:var(--muted);font-size:13.5px}
ul{padding-left:22px}li{margin:5px 0}
.big li{margin:9px 0}
iframe{width:100%;height:780px;border:1px solid var(--line);border-radius:8px;background:#eef1f2;display:block}
details{margin:10px 0}summary{cursor:pointer;color:var(--accent);font-weight:600}
.btn{display:inline-block;background:var(--accent);color:#fff;border-radius:6px;padding:7px 13px;text-decoration:none;font-weight:600;font-size:14.5px}
.q{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--warn);border-radius:6px;padding:10px 14px;margin:10px 0}
.q b{display:block}
.ans{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:6px;padding:10px 14px;margin:10px 0}
.ans b{display:block;font-size:17px}
"""


def schedule(lv) -> str:
    rows = []
    for r in lv.rooms:
        if not r.name or r.kind in ("stair", "lift", "merge", "riser"):
            continue
        w, d, a = E.room_dims(r)
        rect = r.geom.area > 0.97 * r.geom.envelope.area
        u0, v0, u1, v1 = r.geom.bounds
        rows.append(f"<tr><td>{escape(r.name.title())}</td><td>{f'{u1 - u0:.1f} × {v1 - v0:.1f}' if rect else 'L-shaped'}</td>"
                    f"<td>{f'{w:.2f} × {d:.2f}' if rect else ''}</td><td>{a:.1f}</td></tr>")
    for t in lv.terraces:
        if t.name and t.kind not in ("stair", "bank"):
            rows.append(f"<tr><td>{escape(t.name.title())} <span class='sub'>(outside)</span></td><td></td><td></td><td>{t.geom.area:.0f}</td></tr>")
    return ("<table><tr><th>Room</th><th>On the grid (m)</th><th>Clear inside the walls (m)</th><th>Clear area (m²)</th></tr>"
            + "".join(rows) + "</table>")


def checklist(report: dict, group: str) -> str:
    label = {"pass": "PASS · measured", "manual": "designer's judgement", "open": "YOUR DECISION", "FAIL": "FAIL", "MISS": "TARGET NOT MET · measured"}
    names = {"doors.clear": "Doors clear of furniture", "daylight.rooms": "Daylight in every main room", "2.3.voids": "2.3 no leftover holes"}
    rows = []
    for c in report["rules"]:
        if c["group"] != group:
            continue
        rid = c["id"]
        for k, v in names.items():
            if rid.startswith(k):
                rid = f"{v} · {rid.rsplit('.', 1)[1]}"
        rows.append(f"<tr><td>{escape(rid)}</td><td class='{c['status']}'>{label[c['status']]}</td><td>{escape(c['evidence'])}</td></tr>")
    return "<table><tr><th>Check</th><th>Status</th><th>Evidence</th></tr>" + "".join(rows) + "</table>"


def walk_table(report: dict) -> str:
    rows = "".join(f"<tr><td>{escape(w['what'])}</td><td>{w['metres']:.1f} m</td><td>{w['limit']:g} m</td><td>{w['doors']}</td>"
                   f"<td class='{'pass' if w['ok'] else 'FAIL'}'>{'OK' if w['ok'] else 'FAILS'}</td><td>{escape(w['note'])}</td></tr>" for w in report["walkthroughs"])
    return ("<table><tr><th>What the family does</th><th>Walk</th><th>My limit</th><th>Doors to open</th><th></th><th>Note</th></tr>" + rows + "</table>"
            "<p class='sub'>Measured on the plan in straight lines from door to door, by a script. The limits are mine, not a standard. "
            "Furniture in the way of a door is checked separately (§7.10).</p>")


THREE_D = ("The 3D model is rebuilt. Each floor view shows that floor alone, with nothing of the floors above in the way; the hill under the garage is drawn as ground; "
           "the stair has every step, and there is a view of the stair and the lift alone, with the people in the lift. It opens from one file, without a network.")
THREE_D_SHORT = "Rebuilt: floor views without the structure of the floors above, real stair steps, the lift's car and people, a view of the stair and lift alone."


def judge_block(here: Path) -> str:
    """The judge's result line, unchanged, with every FAIL and not-checked row (design-study skill, required validations)."""
    path = here / "judge.json"
    if not path.exists():
        return "<div class='notice'><b>Not judged yet.</b> Run <code>house-ai study check</code> on study.json.</div>"
    rep = json.loads(path.read_text())
    rows = [c for c in rep["checks"] if c["status"] != "pass"]
    first = here / "reviewed-1" / "judge.json"
    if rep.get("previous_study_id") == rep.get("study_id") and first.exists():
        r1 = json.loads(first.read_text())
        against = ("This is the fix round after the review: its growth is checked against the first version of C14, the one the reviewers read, "
                   f"and that version was checked for growth against C13 ({sum(c['status'] == 'fail' for c in r1['checks'])} fails, the same four; every growth row the judge could check passed, "
                   "and the one it could not, whether the two things missing from the export are gone from the drawings, was confirmed by the auditor). "
                   "One thing these growth rows cannot see: the judge counts the pergola's open slats as terrace, so the 3.1 m² walkway laid across them in the fix round shows as no change.")
    else:
        against = "Growth is checked against C13."
    def text(c):
        return c.get("message") or c.get("evidence") or c.get("detail") or ""
    notes = {
        "site.gross_floor_area_m2": "Over the limit of 440 m², which is my reading of your “about 430”. The auditor found that a 3 m² garden store under the garden terrace is drawn and is not in "
                                    "this number: with it the house is about 443 m². C13 was 445 m² the same way, and you accepted 446 m² for it (stmt-044). 4.2 m² of the difference to C13 is the "
                                    "entrance porch, which is still a slab under a roof.",
        "site.lawn_m2": "Measured to the centre lines of the garden walls, as in C13; between the wall faces the grass is about 99 m². Your first decision at the end of this page.",
        "space.grandparents.area": "The guest room, as C13 drew it and as you kept it (stmt-050). Your second decision.",
        "program.unlisted": "“gwalk” is the guest room's dressing room. Your second decision.",
        "site.circulation_share": "You gave no limit for halls, stairs and lift, so the judge only reports them.",
        "growth.removed": "Both are gone from the drawings: the paved path across the upper lawn is grass, and the store behind the laundry is part of the laundry.",
    }
    body = "".join(f"<tr><td>{escape(c['id'])}</td><td class='{'FAIL' if c['status'] == 'fail' else 'open'}'>{'FAIL' if c['status'] == 'fail' else 'not checked'}</td>"
                   f"<td>{escape(text(c))}</td><td>{escape(notes.get(c['id'], ''))}</td></tr>" for c in rows)
    return ("<h2 id='judge'>The judge's result</h2><p>The project's judge is a program that measures a design against your limits. I did not write it and I cannot change its marks. "
            "This design was <b>judged for size, garden and rooms, and for growth</b>. " + against + " Structure, ground, guards and routes lie outside the judge.</p>"
            f"<div class='notice'><b>{escape(rep['result_line'])}</b></div>"
            "<table><tr><th>Row</th><th>Mark</th><th>What the judge measured</th><th>My note</th></tr>" + body + "</table>"
            "<p><b>What the auditor asked me to tell you.</b> Before drawing I brought the judge's list of limits up to your statements of 5 December: the pantry, the road-level WC and the "
            "main floor's WC, shower, wudu and lobby are no longer required. Against the list as it stood before, the judge would give 8 fails, not 4: the three rooms would be missing. "
            "You took the shower out in plain words (stmt-040); the other three rest on your “yes” to my question which of the three should go (stmt-043), which I read as all three. "
            "If you meant only some, say which comes back. No limit for size, lawn or the guest room was changed. "
            "The halls, stairs and lift did not grow only because the first 2 m of the road-level hall became the entrance porch; with them it would be 134.4 m² against C13's 130.4.</p>"
            "<p class='sub'>Every limit in the judge's list is my reading of your words until you confirm it. No study on record meets the size limit and the lawn limit together, "
            "so both stay <b>untested</b>: I cannot promise them. The judge's sheet says: “No conflict found by arithmetic. This does not prove a layout exists. UNPROVEN: None of the 9 studies "
            "on record meets all the site limits together.” The reviewers saw round 1, kept in <code>reviewed-1/</code>; the fix round is kept in <code>reviewed-2/</code>.</p>")


def review_block(here: Path) -> str:
    path = here / "review" / "summary.html"
    if path.exists():
        return path.read_text()
    return "<p><b>Nobody but the agent that drew C14 has read it yet.</b> C13 was not independently reviewed either; C12 was read by two reviewers and C11 by 28 specialists.</p>"


def stair_table() -> str:
    st = D.indoor_stair()
    rows = "".join(f"<tr><td>{escape(f['id'].split('-')[0].title())} floor, flight {f['id'][-1]} ({f['lane']} side)</td><td>{f['z_from']:.2f} → {f['z_to']:.2f} m</td>"
                   f"<td>{f['risers']} × {f['rise'] * 100:.2f} cm</td><td>{f['risers'] - 1} × {f['going'] * 100:.1f} cm</td>"
                   f"<td>{2 * f['rise'] + f['going']:.3f} m</td></tr>" for f in st["flights"])
    return ("<h3>The stair in numbers</h3><table><tr><th>Flight</th><th>From → to</th><th>Steps (rise)</th><th>Treads (depth)</th><th>2 × rise + tread</th></tr>" + rows + "</table>"
            f"<p class='sub'>Comfortable stairs have 2 × rise + tread between 0.60 and 0.66 m and a rise of at most 17.5 cm. The step height changes once, at the main floor. "
            f"Each flight is {st['lane_w']:.2f} m wide on the grid lines, {st['wall_bal_min']:.2f} to {st['wall_bal']:.3f} m from the wall to the balustrade and "
            f"{st['clear_w_min']:.2f} to {st['clear_w']:.3f} m between handrails (the narrow one is the west flight beside the lower floor's thicker wall). "
            f"Half-landings and floor landings are {st['rest']:.2f} m deep on the grid, {st['rest_clear']:.3f} m clear. "
            f"Headroom under the flight above: {st['headroom']['lower→main']:.2f} m and {st['headroom']['main→road']:.2f} m. The twelfth step of each flight is the landing itself. "
            "The same function draws the treads on the plans and builds the steps of the 3D model.</p>")


def reasons_table(L, nums) -> str:
    titles = {"road": "Road level", "main": "Main floor", "lower": "Lower floor"}
    out = ["<table><tr><th>Room</th><th>Inside (m²)</th><th>Why it stands there</th><th>Why this size</th></tr>"]
    seen = set()
    for key in ("road", "main", "lower"):
        out.append(f"<tr><th colspan='4'>{titles[key]}</th></tr>")
        for lvk, rid, why, size in REASONS:
            if lvk != key:
                continue
            r = L[key].room(rid)
            seen.add((key, rid))
            out.append(f"<tr><td>{escape((r.name or rid).title())}</td><td>{E.room_dims(r)[2]:.1f}</td><td>{escape(why.format(**nums))}</td><td>{escape(size.format(**nums))}</td></tr>")
    missing = [(k, r.id) for k, lv in L.items() for r in lv.rooms if r.kind != "riser" and (k, r.id) not in seen]
    assert not missing, f"rooms without a reason: {missing}"
    return "".join(out) + "</table>"


def fig(src: str, caption: str, link: str | None = None) -> str:
    img = f"<img src='{src}' alt='{escape(caption[:80], quote=True)}' loading='lazy'>"
    if link:
        img = f"<a href='{link}'>{img}</a>"
    return f"<figure>{img}<figcaption>{caption}</figcaption></figure>"


def build(opt, gm, report: dict, model: dict, here: Path, cmp_html: str, elements, swalls) -> None:
    shots.write_page(here, model)
    taken = shots.take(here)
    L = opt.levels
    ew = report["earthworks"]
    gross = {k: lv.footprint.area for k, lv in L.items()}
    covered = unary_union([lv.footprint for lv in L.values()]).area
    land, land11 = report["land"]["c14"], report["land"]["c13"]
    g12, g11 = report["gross"]["c14"], report["gross"]["c13"]
    ter = {t.id: t for lv in L.values() for t in lv.terraces}
    sw = report["site_walls"]
    cut11 = report["c13_cut"]
    pits = [r for r in ew["rows"] if r["kind"] in ("pit", "void")]
    deepest = max(r["max_cut_m"] for r in pits)
    fails = [c for c in report["rules"] if c["status"] == "FAIL"]
    n_pass = sum(c["status"] == "pass" for c in report["rules"])
    n_open = sum(c["status"] == "open" for c in report["rules"])
    sup = {r["id"]: r for r in report["support"]}
    court = next(t for t in L["main"].terraces if t.id == "court-w").geom.area
    porch = next(t for t in L["main"].terraces if t.id == "porch").geom.area
    lawn_edge11 = lambda v: 28.5 - 0.448 * v  # noqa: E731  C11's lawn edge, where its bank began
    bank_strip = sum((D.lawn_edge(v) - lawn_edge11(v)) * 0.1 for v in [D.LAWN_N + 0.05 + 0.1 * k for k in range(int((D.LAWN_S - D.LAWN_N) / 0.1))])
    road = L["road"]
    circ = sum(r.geom.area for lv in L.values() for r in lv.rooms if r.kind in ("hall", "stair", "lift"))
    sun, sun_half = C.winter_sun(opt), C.winter_sun(opt, fin=0.7)
    names = {"master garden door": "master's balcony door", "master east window": "master's corner window",
             "grandparents garden door": "grandparents' garden door", "grandparents east window": "grandparents' east window"}
    nums = dict(court=court, porch=porch, deepest=deepest, cut=ew["total_cut_m3"], fill=ew["total_fill_m3"],
                lawn=land["lawn"], lawn11=land11["lawn"], planted11=land11["lawn"] + land11["bank"], lawn_up=ter["lawn-up"].geom.area,
                lawn_main=land["lawns"]["Main Lawn"], t_low=ter["t-low"].geom.area, cover=land["cover"], cover11=land11["cover"],
                gross=g12, gross11=g11, cut_saved=cut11 - ew["total_cut_m3"], piles=sum(e.geom.length for e in elements if e.id.startswith("PW-")),
                piles_saved=16.0 - sum(e.geom.length for e in elements if e.id.startswith("PW-")),
                master=L["main"].room("master").geom.area, guest=L["lower"].room("guest").geom.area, lawn_bank=land["lawn"] - bank_strip,
                lawn_net=land["lawn"] - land["wall_m2"], north_strip=land["north_strip"],
                wall_22=max(w["height"] for w in sw if w["id"] == "GW-22"), wall_e=max(w["height"] for w in sw if w["id"] == "GW-E"),
                wall_n=max(w["height"] for w in sw if max(w["from"][1], w["to"][1]) < D.LAWN_N + 0.1 and min(w["from"][0], w["to"][0]) > 16),
                walls11=report["walls_m"]["c13"], walls12=report["walls_m"]["c14"],
                green=ter["green-r"].geom.area, lawn_gain=land["lawn"] - land11["lawn"], balc_e=ter["balc-e"].geom.area, t_south=ter["t-south"].geom.area, pergola=ter["pergola"].geom.area,
                link_m2=(D.BALC - D.EAST - 0.25) * (D.BALC_S - 13.0), under_balc=ter["t-low"].geom.area + ter["pad-g"].geom.area,
                stair_m2=sum(ter[k].geom.area for k in ("ls-top", "ls-f1", "ls-l1", "ls-f2")),
                east_land=E.ENVELOPE.intersection(E.R(D.EAST_N, D.LAWN_N, 40, D.LAWN_S)).difference(L["lower"].footprint.union(ter["loggia"].geom)).area,
                mouth=next(d.w for d in L["lower"].doors if {d.a, d.b} == {"hall-l", "stair-l"}), hall_l=L["lower"].room("hall-l").geom.area,
                road_a=gross["road"], r_low=(D.Z_MAIN - D.Z_LOWER) / 24 * 100, r_up=(D.Z_ROAD - D.Z_MAIN) / 24 * 100,
                going=D.indoor_stair()["going"] * 100, stair_clear=D.indoor_stair()["wall_bal"],
                mouth_clear=next(d.w for d in L["lower"].doors if {d.a, d.b} == {"hall-l", "stair-l"}) - 0.20,
                cover_pct=100 * land["cover"] / E.PARCEL.area, hard=land["hard"], hard_pct=100 * land["hard"] / E.PARCEL.area, open_ground=E.PARCEL.area - land["hard"],
                three_d=THREE_D, three_d_short=THREE_D_SHORT,
                circ=circ, circ_pct=100 * circ / g12,
                opt_a=g12 - (D.SOUTH_MAIN - 6.2) - (10.95 - 6.2),
                opt_b=g12 - sum(road.room(k).geom.area for k in ("office", "plant")), opt_c=g12 - (road.room("garage").geom.area - 40),
                opt_bc=g12 - sum(road.room(k).geom.area for k in ("office", "plant")) - (road.room("garage").geom.area - 40),
                sun_text="; ".join(f"{names[k]} {b:.1f} h" for k, (a, b) in sun.items()),
                sun_gdoor=sun["grandparents garden door"][1], gap=next(c[2] for c in report["claims"] if "grandparents" in c[0]),
                main_a=gross["main"], cut11=cut11,
                **{"cl_" + k.replace("-", "_"): E.room_dims(lv.room(k))[2] for lv in L.values()
                   for k in ("entry", "wc-m", "lav", "laundry", "store-u", "gens", "guest", "gwalk") if any(r.id == k for r in lv.rooms)},
                sun_half=min(v[1] for k, v in sun_half.items() if "door" in k),
                **{"s_" + k.replace("-", "_"): v for k, v in sup.items()})
    misses = [c for c in report["rules"] if c["status"] == "MISS"]

    p: list[str] = []
    a = p.append
    a("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>My House · C14</title><style>{CSS}</style></head><body><main>")
    a("<header><h1>My House · C14<br>C13 after your review: the stair, the lift, the corner balcony, a new 3D model, and what a bigger lawn needs</h1>"
      "<p class='sub'>Claude Code · 6 Dec 2026 · after your review of C13 (stmt-056) and your words on quality (stmt-057)</p></header>")
    a("<nav><a href='#judge'>Judge</a><a href='#answers'>Your questions</a><a href='#idea'>The idea</a><a href='#compare'>C13 vs C14</a><a href='#reasons'>Reasons</a><a href='#3d'>3D</a>"
      "<a href='#stair'>Stair + lift</a><a href='#lower'>Lower floor + garden</a><a href='#main'>Main floor</a><a href='#road'>Road level</a><a href='#life'>Daily life</a>"
      "<a href='#stands'>What stands on what</a><a href='#sections'>Sections</a><a href='#review'>Review</a><a href='#rules'>Rule check</a><a href='#decisions'>Your decisions</a></nav>")
    a("<div class='notice'><b>Exploratory concept.</b> Nothing here is stored in the project record or validated. The site is still unconfirmed. "
      "Nothing is engineered, permit-ready or code-checked: the structure shown is a consistent concept for an engineer to design, not a design by one. "
      "<a href='#limits'>All limits</a>.</div>")
    a(judge_block(here))
    a("<h2 id='answers'>Your questions of 6 December, answered</h2>"
      + "".join(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums).format(**nums))}</div>" for h, t in ANSWERS))

    a("<h2 id='idea'>The idea in one minute</h2><div class='split'><div>")
    if "house-se" in taken:
        a(fig("views/house-se.png", "<b>C14 on your field, from the south-east.</b> Road top left, the two lawns bottom right.", "3d.html"))
    a("</div><div><ul class='big'>" + "".join(f"<li><b>{escape(h.format(**nums))}</b> {escape(t.format(**nums))}</li>" for h, t in IDEA) + "</ul></div></div>")
    a("<div class='cards'>"
      f"<div class='card'><b>{land['cover']:.0f} m²</b><span>of your 600 m² under the building ({100 * land['cover'] / E.PARCEL.area:.0f}%); {land['hard']:.0f} m² with all paving and slabs ({100 * land['hard'] / E.PARCEL.area:.0f}%). You asked for less: your first decision</span></div>"
      f"<div class='card'><b>{land['lawn']:.0f} m²</b><span>of lawn on real ground, open to the sky (C13: {land11['lawn']:.0f}); about {land['lawn'] - land['wall_m2']:.0f} m² between the wall faces. Target about 110–120 m²: <b style='display:inline;font-size:inherit' class='MISS'>not met</b></span></div>"
      f"<div class='card'><b>{g12:.0f} m²</b><span>of floor on three floors (road {gross['road']:.0f}, main {gross['main']:.0f}, lower {gross['lower']:.0f}); C13: {g11:.0f} m². Target about 430 m²: <b style='display:inline;font-size:inherit' class='MISS'>not met</b></span></div>"
      f"<div class='card'><b>{nums['mouth']:.2f} m</b><span>the lower stair's opening onto the hall, on the plan's grid lines; {nums['mouth_clear']:.2f} m between the wall faces (C13: 1.20 m on the grid)</span></div>"
      f"<div class='card'><b>3 to 4 people</b><span>in the lift's 1.10 × 1.40 m car: comfortable for three, close for four (four are drawn); its plate says 8</span></div>"
      f"<div class='card'><b>{ew['total_cut_m3']:.0f} m³</b><span>to dig (C13: {cut11:.0f} m³); {ew['total_fill_m3']:.0f} m³ of fill, most of it under the lawns. Deepest dig {deepest:.1f} m</span></div>"
      f"<div class='card'><b>{n_pass} pass</b><span>of my own checks; {len(fails)} fail, {len(misses)} targets not met, {n_open} wait for your decision. The judge's marks are at the top</span></div></div>")
    if fails:
        a("<div class='notice'><b>Failing checks of mine:</b> " + escape("; ".join(c["id"] for c in fails)) + "</div>")

    a(cmp_html)
    a("<h3>What changed, in words</h3><table><tr><th>Where</th><th>Change</th></tr>"
      + "".join(f"<tr><td>{escape(h)}</td><td>{escape(t.format(**nums))}</td></tr>" for h, t in CHANGES) + "</table>")
    a("<h2 id='reasons'>A reason for every room</h2><p>You asked for a reason for everything (stmt-057). For each room: why it stands where it does, and why it has its size. "
      "Where my reason is weak, the row says “Weak”. The sizes are measured inside the walls.</p>" + reasons_table(L, nums))

    a("<h2 id='3d'>The 3D model</h2><p>Drag to turn, scroll to zoom. The buttons at the top switch between the whole house, each floor alone, the stair and lift, the field, "
      "the digging and the structure. <a class='btn' href='3d.html'>Open full screen</a></p><iframe src='3d.html' title='3D model'></iframe>")

    a("<h2 id='stair'>The stair and the lift</h2><div class='split'><div>")
    if "stair" in taken:
        a(fig("views/stair.png", "<b>The stair and the lift alone,</b> through all three floors. Four people stand in the lift.", "3d.html#mode=stair"))
    a("</div><div>" + stair_table()
      + "<h3>The lift</h3><p>Car 1.10 × 1.40 m inside, in a shaft 1.80 × 1.89 m, door on the hall side on every floor. It is comfortable for three people and close for four; "
        "the four drawn stand 1 cm from the walls and 4 cm apart. A wheelchair and a helper fit; the plate of a 630 kg car says 8. A stretcher, a bed or a sofa goes by the stair (stmt-054).</p></div></div>")

    a("<h2 id='field'>Your field and the house on it</h2><div class='two'>")
    if "field" in taken:
        a(fig("views/field.png", "<b>The bare field, coloured by height.</b> The two arrows are the two slopes."))
    a(fig("drawings/site.png", "<b>The house on the field.</b> Dashed lines: where the ground is exactly at the main and lower floor levels. A–H: the section cuts.", "drawings/site.svg"))
    a("</div>")

    intro = {"road": "You arrive here, by car or on foot. Floor 1677.50, level with the road. New: the front door stands 2 m back in a covered entrance porch.",
             "main": "The family's day floor, one storey below the road. Floor 1673.60. New: the east balcony runs round the corner to the south terrace. Everything else is C13's.",
             "lower": "Children, the guest room, the lounge and the garden. Floor 1670.00. New: the stair's wide landing and the hall that meets it, the laundry in the old store's place, "
                      "grass where the paved path was."}
    for key in ("lower", "main", "road"):
        lv = L[key]
        a(f"<h2 id='{key}'>{escape(lv.title.title())}</h2><p>{intro[key]}</p><div class='split'><div>")
        if f"open-{key}" in taken:
            a(fig(f"views/open-{key}.png", f"<b>{escape(lv.title.title())} in 3D,</b> everything above lifted off."))
        a("</div><div><h3>How this floor works</h3><ul>" + "".join(f"<li>{escape(n)}</li>" for n in lv.notes) + "</ul></div></div>")
        a(fig(f"drawings/{key}.png", f"<b>{escape(lv.title.title())} plan</b>, furnished. Black squares: columns. Purple dashes: beams overhead. Brown: retaining and site walls; "
              "dashed brown: foundations under this floor. Blue lines: 1.1 m guards. Arrows: grid north, true north, qibla. Click for full size.", f"drawings/{key}.svg"))
        a("<details><summary>Room sizes on this floor</summary>" + schedule(lv) + "</details>")

    a("<h2 id='life'>Daily life, walked through the plan</h2><p>Eleven things your family does every day. Each walk is measured on the plan, "
      "and each has a limit of mine. Where a walk differs from C13, the table gives C13's number.</p>" + walk_table(report))

    a("<h2 id='stands'>What stands on what</h2>"
      "<p>Your question about C10 (<i>“Garage stays on top of what? Also the main floor stays on top of what?”</i>), answered again for C14. "
      "Each answer is measured: a script walks every 25 cm of every slab and finds what holds it.</p>")
    for h, t in STANDS:
        a(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>")
    a(fig("drawings/supports.png", "<b>What stands on what.</b> Each floor coloured by what carries it, over the walls, beams and columns of the storey below. "
          "No red: nothing stands on nothing.", "drawings/supports.svg"))
    if "structure" in taken:
        a(fig("views/structure.png", "<b>The structure in 3D:</b> columns, beams, retaining and foundation walls with their real heights. Only this view shows them.", "3d.html#mode=structure"))

    a("<h2 id='outside'>The arrival court and every outdoor stair</h2>"
      "<p>The arrival court and all three outdoor stairs are exactly as in C13 (rules 4.10, 4.11):</p><table><tr><th>Stair</th><th>Route</th><th>Flights</th><th>Landings</th><th>Width</th></tr>")
    for st in D.outdoor_stairs():
        fl = " + ".join(f"{f.risers} × {f.rise * 1000:.0f} mm / {f.going * 1000:.0f} mm" for f in st.flights)
        a(f"<tr><td>{escape(st.name.title())}</td><td>{escape(st.route)}</td><td>{fl}</td><td>≥ {st.landing_min:.1f} m between flights, top and bottom</td><td>{st.width_clear:.2f} m clear, {escape(st.handrails)}</td></tr>")
    a("</table>")
    a(f"<p>The court is {court:.1f} m² open plus a {porch:.1f} m² covered porch at the front door, as in C13.</p>")

    a("<h2 id='sections'>Sections through the hill</h2><p>Eight cuts in true scale, two ways, through every outdoor stair, the lift pit and the forecourt deck. "
      "Every column and wall is drawn from the same list as the plans and the 3D model.</p>")
    a(fig("drawings/sections.png", "<b>Sections A–H.</b> Brown line: today's ground. Hatch: dug (brown) or filled (green). Black: columns and beams. Grey: walls with their real tops and footings.", "drawings/sections.svg"))
    a("<div class='split'><div>")
    if "dig" in taken:
        a(fig("views/dig.png", "<b>Digging and filling</b>, the house lifted off."))
    a("</div><div><h3>Earthwork</h3><table><tr><th>Where</th><th>Area</th><th>Dig</th><th>Fill</th></tr>")
    for r in ew["rows"]:
        nm = r["zone"].split(" (")[0].replace(" + Garden", "").strip() or "stair landing"
        dig = f"{r['cut_m3']:.0f} m³, up to {r['max_cut_m']:.1f} m" if r["cut_m3"] >= 1 else "–"
        fil = f"{r['fill_m3']:.0f} m³, up to {r['max_fill_m']:.1f} m" if r["fill_m3"] >= 1 else "–"
        a(f"<tr><td>{escape(nm)}</td><td>{r['area_m2']:.0f} m²</td><td>{dig}</td><td>{fil}</td></tr>")
    a(f"<tr><th>Total</th><th></th><th>≈ {ew['total_cut_m3']:.0f} m³</th><th>≈ {ew['total_fill_m3']:.0f} m³</th></tr></table>"
      f"<p class='sub'>{escape(ew['method'])} Inferred from the survey TIN, not a soil survey.</p></div></div>")

    a("<h2 id='review'>Review</h2>" + review_block(here)
      + "<h3>My own review of what C14 changed</h3><ul>" + "".join(f"<li>{escape(x.format(**nums))}</li>" for x in REVIEW) + "</ul>"
      + "<details><summary>Weak points carried over from C13, unchanged</summary><ul>" + "".join(f"<li>{escape(x)}</li>" for x in REVIEW_C13) + "</ul></details>")

    a("<h2 id='rules'>Rule check (rule 8.1)</h2><p>These are my own checks, below the judge's and separate from them. Each of your rules, how it was checked, and the evidence. “Measured” means a script tested the geometry "
      "in design.py; “designer's judgement” is my own opinion and counts for nothing with the judge.</p>")
    a(checklist(report, "rule"))
    a("<h3>The quality steps you accepted on 5 Dec 2026 (rules 8.6–8.10 and 4.12)</h3>" + checklist(report, "quality"))
    a("<h3>The 22 checks the C10 reviewers asked for (CONSOLIDATED §7)</h3>" + checklist(report, "new"))
    a(f"<p class='sub'>Geometry hygiene: {escape('; '.join(c['evidence'] for c in report['rules'] if c['group'] == 'geom' and c['status'] != 'pass') or 'no overlapping rooms on any floor')}. "
      f"Overlapping labels: {escape(str({k: v for k, v in report['label_collisions'].items() if v}) or 'none')}.</p>")

    a("<h2 id='decisions'>Your decisions</h2><p>Four are new in C14. I will ask them one at a time. The first one is the brief for C15.</p>")
    for k, (h, t, rec) in enumerate(DECISIONS, 1):
        body = re.sub(r" ([A-D])\. (?=[A-Z])", r"<br><b style='display:inline'>\1.</b> ", escape(t.format(**nums)))  # one option per line
        a(f"<div class='q'><b>{k}. {escape(h.format(**nums))}</b>{body}<br><i>My recommendation:</i> {escape(rec.format(**nums))}</div>")
    a("<details><summary>What you answered on 5 December (C12 and C13)</summary>"
      + "".join(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>" for h, t in ANSWERED) + "</details>")
    a("<h2 id='limits'>Limits of this study</h2><ul>" + "".join(f"<li>{escape(x)}</li>" for x in LIMITS) + "</ul>")
    a("<p class='sub'>Rebuild: <code>.venv/bin/python projects/my-house/design/986_2026-12-06_claude-c14/build.py</code>. "
      "Geometry and structure are in design.py; plans, sections, the support sheet, the 3D model and the checks are drawn from it.</p></main></body></html>")
    (here / "index.html").write_text("".join(p))
