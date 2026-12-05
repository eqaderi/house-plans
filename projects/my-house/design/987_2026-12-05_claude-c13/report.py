"""index.html for C13: the idea, what changed from C12, daily life, the drawings, the checks, the decisions."""

from __future__ import annotations

import re
from html import escape
from pathlib import Path

import design as D
import engine as E
import shots
import checks as C
from report_text import ANSWERED, CHANGES, DECISIONS, IDEA, LIMITS, REVIEW, STANDS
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
    land, land11 = report["land"]["c13"], report["land"]["c12"]
    g12, g11 = report["gross"]["c13"], report["gross"]["c12"]
    ter = {t.id: t for lv in L.values() for t in lv.terraces}
    sw = report["site_walls"]
    cut11 = report["c12_cut"]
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
                walls11=report["walls_m"]["c12"], walls12=report["walls_m"]["c13"],
                paving_new=sum(ter[k].geom.area for k in ("pad-g", "path-g")), green=ter["green-r"].geom.area,
                circ=circ, circ_pct=100 * circ / g12,
                opt_a=g12 - (D.SOUTH_MAIN - 6.2) - (10.95 - 6.2),
                opt_b=g12 - sum(road.room(k).geom.area for k in ("office", "plant")), opt_c=g12 - (road.room("garage").geom.area - 40),
                opt_bc=g12 - sum(road.room(k).geom.area for k in ("office", "plant")) - (road.room("garage").geom.area - 40),
                sun_text="; ".join(f"{names[k]} {b:.1f} h" for k, (a, b) in sun.items()),
                sun_gdoor=sun["grandparents garden door"][1], gap=next(c[2] for c in report["claims"] if "grandparents" in c[0]),
                main_a=gross["main"], cut11=cut11,
                **{"cl_" + k.replace("-", "_"): E.room_dims(lv.room(k))[2] for lv in L.values()
                   for k in ("entry", "wc-m", "lav", "laundry", "store-s", "gens", "guest", "gwalk") if any(r.id == k for r in lv.rooms)},
                sun_half=min(v[1] for k, v in sun_half.items() if "door" in k),
                **{"s_" + k.replace("-", "_"): v for k, v in sup.items()})
    misses = [c for c in report["rules"] if c["status"] == "MISS"]

    p: list[str] = []
    a = p.append
    a("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>My House · C13</title><style>{CSS}</style></head><body><main>")
    a("<header><h1>My House · C13<br>C12 with every toilet and shower at a window to the outside</h1>"
      "<p class='sub'>Claude Code · 5 Dec 2026 · C12 after your rule of today: “having toilets with no windows to outside is not accptable at all” (stmt-032), “make sure the showers also have window” (stmt-038) "
      "and, after your review of the first drawings, “every place with water running, it needs to have a window outside” (stmt-040) and “just too many rooms” (stmt-042)</p></header>")
    a("<nav><a href='#idea'>The idea</a><a href='#compare'>C12 vs C13</a><a href='#life'>Daily life</a><a href='#3d'>3D</a><a href='#field'>Field</a><a href='#lower'>Lower floor + garden</a>"
      "<a href='#main'>Main floor</a><a href='#road'>Road level</a><a href='#stands'>What stands on what</a><a href='#outside'>Court + stairs</a><a href='#sections'>Sections</a>"
      "<a href='#review'>Review</a><a href='#rules'>Rule check</a><a href='#decisions'>Your decisions</a></nav>")
    a("<div class='notice'><b>Exploratory concept.</b> Nothing here is stored in the project record or validated. The site is still unconfirmed. "
      "Nothing is engineered, permit-ready or code-checked: the structure shown is a consistent concept for an engineer to design, not a design by one. "
      "<a href='#limits'>All limits</a>.</div>")

    a("<h2 id='idea'>The idea in one minute</h2><div class='split'><div>")
    if "house-se" in taken:
        a(fig("views/house-se.png", "<b>C13 on your field, from the south-east.</b> Road top left, the two lawns bottom right.", "3d.html"))
    a("</div><div><ul class='big'>" + "".join(f"<li><b>{escape(h.format(**nums))}</b> {escape(t.format(**nums))}</li>" for h, t in IDEA) + "</ul></div></div>")
    a("<div class='cards'>"
      f"<div class='card'><b>{report['wet_windows'][0]} of {report['wet_windows'][1]}</b><span>rooms with a toilet, a shower or a basin have a window that opens to the outside air (C12: 2 of 10). Measured by check 6.9. The laundry has none, by your choice (stmt-041)</span></div>"
      f"<div class='card'><b>{g12:.0f} m²</b><span>of floor on three floors (road {gross['road']:.0f}, main {gross['main']:.0f}, lower {gross['lower']:.0f}); C12: {g11:.0f} m². Target about 430 m²: <b style='display:inline;font-size:inherit' class='MISS'>not met</b></span></div>"
      f"<div class='card'><b>{land['lawn']:.0f} m²</b><span>of lawn on real ground, open to the sky, as in C12. Target about 110–120 m²: <b style='display:inline;font-size:inherit' class='MISS'>not met</b></span></div>"
      f"<div class='card'><b>{ew['total_cut_m3']:.0f} m³</b><span>to dig (C12: {cut11:.0f} m³); {ew['total_fill_m3']:.0f} m³ of fill, most of it under the lawns. Deepest dig {deepest:.1f} m</span></div>"
      f"<div class='card'><b>{nums['gap']:.2f} m</b><span>between the grandparents' beds (C12: 1.15 m)</span></div>"
      f"<div class='card'><b>{n_pass} pass</b><span>{len(fails)} fail, {len(misses)} targets not met, {n_open} wait for your decision</span></div></div>")
    a("<div class='notice'><b>The two targets of C12 are still not met.</b> I proposed a house of about 430 m² and a lawn of about 110–120 m², and you accepted. C13 is "
      f"{g12:.0f} m² with a {land['lawn']:.0f} m² lawn. This design changes the rooms with water and the stair, and takes out four small rooms. You accepted {g12:.0f} m² (stmt-044) and the garden walls with a {land['lawn']:.0f} m² lawn (stmt-045).</div>")
    if fails:
        a("<div class='notice'><b>Failing checks:</b> " + escape("; ".join(c["id"] for c in fails)) + "</div>")
    pans = next(c for c in report["rules"] if c["id"].startswith("6.9"))
    head69, tail69 = pans["evidence"].split(". Heights are", 1)
    cells = re.split("; (?=" + "|".join(re.escape(n) for n in C.TOILET_NAMES.values()) + ")", head69)
    a("<h3>Each room with a toilet, a shower or a basin, and its window</h3><table><tr><th>Room</th><th>Window, measured</th></tr>"
      + "".join(f"<tr><td>{escape(x.split(': ', 1)[0])}</td><td>{escape(x.split(': ', 1)[1])}</td></tr>" for x in cells)
      + "</table><p class='sub'>Every one is frosted and opens for air. Heights are" + escape(tail69) + ".</p>")

    a(cmp_html)
    a("<h3>What changed, in words</h3><table><tr><th>Where</th><th>Change</th></tr>"
      + "".join(f"<tr><td>{escape(h)}</td><td>{escape(t.format(**nums))}</td></tr>" for h, t in CHANGES) + "</table>")
    a("<h2 id='life'>Daily life, walked through the plan</h2><p>Eleven things your family does every day. Each walk is measured on the plan, "
      "and each has a limit of mine. Where a walk differs from C12, the table gives C12's number: the children's night walks to the WC are about as long as before, "
      "and the grandparents' walk is shorter.</p>" + walk_table(report))

    a("<h2 id='3d'>The 3D model</h2><p>Drag to turn, scroll to zoom. “What stands on what” shows the columns and walls. "
      "<a class='btn' href='3d.html'>Open full screen</a></p><iframe src='3d.html' title='3D model'></iframe>")

    a("<h2 id='field'>Your field and the house on it</h2><div class='two'>")
    if "field" in taken:
        a(fig("views/field.png", "<b>The bare field, coloured by height.</b> The two arrows are the two slopes."))
    a(fig("drawings/site.png", "<b>The house on the field.</b> Dashed lines: where the ground is exactly at the main and lower floor levels. A–H: the section cuts.", "drawings/site.svg"))
    a("</div>")

    intro = {"road": "You arrive here, by car or on foot. Floor 1677.50, level with the road. Nothing changed on this floor: its WC already had a window.",
             "main": "The family's day floor, one storey below the road. Floor 1673.60. The guest WC moved to the front door; the second shower, the wudu room, its lobby and the pantry are gone; the stair has windows; the master ensuite already had a window.",
             "lower": "Children, grandparents, the lounge and the garden. Floor 1670.00. The family bathroom and the grandparents' suite are rearranged; the garden is unchanged."}
    for key in ("lower", "main", "road"):
        lv = L[key]
        a(f"<h2 id='{key}'>{escape(lv.title.title())}</h2><p>{intro[key]}</p><div class='split'><div>")
        if f"open-{key}" in taken:
            a(fig(f"views/open-{key}.png", f"<b>{escape(lv.title.title())} in 3D,</b> everything above lifted off."))
        a("</div><div><h3>How this floor works</h3><ul>" + "".join(f"<li>{escape(n)}</li>" for n in lv.notes) + "</ul></div></div>")
        a(fig(f"drawings/{key}.png", f"<b>{escape(lv.title.title())} plan</b>, furnished. Black squares: columns. Purple dashes: beams overhead. Brown: retaining and site walls; "
              "dashed brown: foundations under this floor. Blue lines: 1.1 m guards. Arrows: grid north, true north, qibla. Click for full size.", f"drawings/{key}.svg"))
        a("<details><summary>Room sizes on this floor</summary>" + schedule(lv) + "</details>")

    a("<h2 id='stands'>What stands on what</h2>"
      "<p>Your question about C10 (<i>“Garage stays on top of what? Also the main floor stays on top of what?”</i>), answered again for C13. "
      "Two things changed: the main floor is smaller under the garage, and one lower wall became a beam on a pier. "
      "Each answer is measured: a script walks every 25 cm of every slab and finds what holds it.</p>")
    for h, t in STANDS:
        a(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>")
    a(fig("drawings/supports.png", "<b>What stands on what.</b> Each floor coloured by what carries it, over the walls, beams and columns of the storey below. "
          "No red: nothing stands on nothing.", "drawings/supports.svg"))
    if "structure" in taken:
        a(fig("views/structure.png", "<b>The structure in 3D</b>, upper floors lifted off: columns, retaining and foundation walls with their real heights.", "3d.html#mode=structure"))

    a("<h2 id='outside'>The arrival court and every outdoor stair</h2>"
      "<p>The arrival court and all three outdoor stairs are exactly as in C12 (rules 4.10, 4.11):</p><table><tr><th>Stair</th><th>Route</th><th>Flights</th><th>Landings</th><th>Width</th></tr>")
    for st in D.outdoor_stairs():
        fl = " + ".join(f"{f.risers} × {f.rise * 1000:.0f} mm / {f.going * 1000:.0f} mm" for f in st.flights)
        a(f"<tr><td>{escape(st.name.title())}</td><td>{escape(st.route)}</td><td>{fl}</td><td>≥ {st.landing_min:.1f} m between flights, top and bottom</td><td>{st.width_clear:.2f} m clear, {escape(st.handrails)}</td></tr>")
    a("</table>")
    a(f"<p>The court is {court:.1f} m² open plus a {porch:.1f} m² covered porch at the front door, as in C12.</p>")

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

    a("<h2 id='review'>Review: nobody else has checked C13</h2><p>C12 was read by two independent reviewers and C11 by 28 specialists. C13 was read by me only. "
      "What I looked at, and what I know is weak:</p><ul>"
      + "".join(f"<li>{escape(x.format(**nums))}</li>" for x in REVIEW) + "</ul>")

    a("<h2 id='rules'>Rule check (rule 8.1)</h2><p>Each of your rules, how it was checked, and the evidence. “Measured” means a script tested the geometry in design.py.</p>")
    a(checklist(report, "rule"))
    a("<h3>The quality steps you accepted on 5 Dec 2026 (rules 8.6–8.10 and 4.12)</h3>" + checklist(report, "quality"))
    a("<h3>The 22 checks the C10 reviewers asked for (CONSOLIDATED §7)</h3>" + checklist(report, "new"))
    a(f"<p class='sub'>Geometry hygiene: {escape('; '.join(c['evidence'] for c in report['rules'] if c['group'] == 'geom' and c['status'] != 'pass') or 'no overlapping rooms on any floor')}. "
      f"Overlapping labels: {escape(str({k: v for k, v in report['label_collisions'].items() if v}) or 'none')}.</p>")

    a("<h2 id='decisions'>Your decisions</h2><p>Every decision of C13 and of the designs before it is answered. What is left are the questions of C11, unchanged.</p>")
    a("<h3>What you have already answered</h3>" + "".join(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>" for h, t in ANSWERED) + "<h3>Still open</h3>")
    for k, (h, t, rec) in enumerate(DECISIONS, 1):
        a(f"<div class='q'><b>{k}. {escape(h.format(**nums))}</b>{escape(t.format(**nums))}<br><i>My recommendation:</i> {escape(rec.format(**nums))}</div>")
    a("<h2 id='limits'>Limits of this study</h2><ul>" + "".join(f"<li>{escape(x)}</li>" for x in LIMITS) + "</ul>")
    a("<p class='sub'>Rebuild: <code>.venv/bin/python projects/my-house/design/987_2026-12-05_claude-c13/build.py</code>. "
      "Geometry and structure are in design.py; plans, sections, the support sheet, the 3D model and the checks are drawn from it.</p></main></body></html>")
    (here / "index.html").write_text("".join(p))
