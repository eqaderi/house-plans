"""index.html for C15: the judge's result, the owner's review answered, what changed from C14, a reason for every room, the drawings, the checks, the decisions."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

import design as D
import engine as E
import shots
import checks as C
from report_text import ANSWERED, ANSWERS, CHANGES, DECISIONS, HIDDEN, IDEA, INDOOR_WEAK, LIMITS, OUTDOOR_USE, REASONS, REVIEW, REVIEW_PREV, STANDS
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
        if t.name and t.kind not in ("stair", "bank", "pergola"):  # the open slats are not a floor (audits A-09, F-07)
            rows.append(f"<tr><td>{escape(t.name.title())} <span class='sub'>(outside{', grass between the walls' if hasattr(t, 'grass_m2') else ''})</span></td><td></td><td></td>"
                        f"<td>{getattr(t, 'grass_m2', t.geom.area):.0f}</td></tr>")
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
            "Outdoors the walk is measured from the middle of one surface to the middle of the next. Furniture in the way of a door is checked separately (§7.10).</p>")


# The 3D model in words: filled in from what the model's own build reports (see threed_text)
def threed_text(here: Path) -> dict:
    notes = here / "vendor" / "README.md"
    ver = re.search(r"three(?:\.js)?[^0-9\n]{0,20}(\d+\.\d+\.\d+)", notes.read_text()) if notes.exists() else None
    lib = ("three.js " + ver.group(1) if ver else "three.js") if notes.exists() else "the project's own renderer"
    size = (here / "3d.html").stat().st_size / 1e6 if (here / "3d.html").exists() else 0
    return {
        "three_d": ("All three views are rebuilt. “What stands on what” now shows one floor at a time: the floor's plate, coloured by what carries each part, and under it only "
                    "the walls, columns and beams that carry it, with the ground where it stands on the ground; three buttons choose the floor. “Digging and filling” shows the field "
                    "alone: the surveyed ground, every dug place cut into it in shades of orange and every filled place raised on it in green, each with its cubic metres and its "
                    "greatest depth, and a thin outline of the house; no beam, column or wall is in it. The bare field has a labelled contour line every metre, the two slopes with "
                    "their drop, the road, the boundary, north, and its highest and lowest point."),
        "three_d_short": (f"Rebuilt on {lib}: rails only where the plans have a guard, an open railing at the road stair, the digging view with the field alone, "
                          "“what stands on what” one floor at a time, and four views at eye height. Double-click a place to stand there."),
        "three_d_lib": (f"The 3D model is drawn with {lib}, packed into the one file 3d.html ({size:.1f} MB), which opens without a network. Its version, source and licence are "
                        "noted in the study's vendor folder. It has physically based light, a sun with soft shadows and open railings instead of glass sheets, and it draws a frame in "
                        "a few thousandths of a second on this machine. Every view was looked at again in a browser after the change, the ones you found fine too."),
    }


def judge_block(here: Path) -> str:
    """The judge's result line, unchanged, with every FAIL and not-checked row (design-study skill, required validations)."""
    path = here / "judge.json"
    if not path.exists():
        return "<div class='notice'><b>Not judged yet.</b> Run <code>house-ai study check</code> on study.json.</div>"
    rep = json.loads(path.read_text())
    rows = [c for c in rep["checks"] if c["status"] != "pass"]
    rounds = sorted(p for p in here.glob("reviewed-*") if (p / "judge.json").exists())
    growth_checked = "Growth: checked" in rep["result_line"]
    vs_c14 = ""
    if rep.get("previous_study_id") == rep.get("study_id") and rounds:
        covered = "judged for size, garden and rooms, and for growth against the version of C15 that the reviewers read"
        against = (f"This is the fix round after the review: nothing may have grown since the version the reviewers read, which is kept in <code>{rounds[0].name}/</code>. "
                   "What grew since C14 is in the second table below.")
        side = here / "judge_c14.json"
        if side.exists():  # the same input judged against C14's export, with today's list of limits: what grew since the design before
            r14 = json.loads(side.read_text())
            g14 = [c for c in r14["checks"] if c["id"].startswith("growth.") and c["status"] != "pass"]
            vs_c14 = ("<h3>The same design against C14</h3><p>The judge's line when this design is compared with C14, the design before it: "
                      f"<i>{escape(r14['result_line'])}</i> The rows that are not a pass for growth:</p>"
                      "<table><tr><th>Row</th><th>Mark</th><th>What the judge measured</th><th>My note</th></tr>@@ROWS14@@</table>")
            vs_c14 = (vs_c14, g14)
    else:
        covered = "judged for size, garden and rooms" + (", and for growth against C14" if growth_checked else "")
        against = "Growth means: nothing may get bigger than in C14 without your word, and the lawn may not get smaller." if growth_checked else ""

    def text(c):
        return c.get("message") or c.get("evidence") or c.get("detail") or ""
    notes = {
        "site.gross_floor_area_m2": "Over the limit of 440 m², which is my reading of your “about 430”. C14 was 440.4 m²; the 9.5 m² more are the wudu room you asked for (stmt-063) and "
                                    "the pantry you chose (stmt-064), with my figure of “about 450 m²” in the question. The growth row for the floor passes on that answer; this row "
                                    "stays a fail because the limit itself is unchanged.",
        "site.circulation_share": "You gave no limit for halls, stairs and lift, so the judge only reports them.",
        "growth.circulation_m2": "9.1 m² more floor is counted as hall or stair: 3.3 m² are the lobby you chose (stmt-061), which was part of the guest room; 5.8 m² are the "
                                 "alcove under the lower stair, which was C14's store under the stair. No room became bigger. You chose the store again on 7 December "
                                 "(stmt-073, decision 2); it is drawn with the next design, so this row stays a fail for C15.",
        "growth.cut_m3": "9 m³ more digging: about 6.5 m³ for the wudu room, about 2 m³ for the pantry. You were told “a little digging”, not a number; you accepted 329 m³ on 7 December (stmt-070), asked on its own.",
        "growth.room_count": "One room more: the wudu room you asked for (stmt-063) and the pantry you chose (stmt-064) came in, the store under the stair went out. You accepted "
                             "20 rooms on 7 December (stmt-068), asked on its own.",
        "growth.retaining_wall_m": "",
        "growth.removed": "In the first round the judge named eight things of C14 that C15's input lacks; the auditor found seven gone from the drawings (the lawn stair's four "
                          "pieces, the walk's two slabs, the store under the stair) and one still drawn and left out on purpose: the open slats over the garden steps, which are not a floor.",
        "export.clear_floor": "",
    }
    def table(cs):
        return "".join(f"<tr><td>{escape(c['id'])}</td><td class='{'FAIL' if c['status'] == 'fail' else 'open'}'>{'FAIL' if c['status'] == 'fail' else 'not checked'}</td>"
                       f"<td>{escape(text(c))}</td><td>{escape(notes.get(c['id'], ''))}</td></tr>" for c in cs)

    body = table(rows)
    if vs_c14:
        vs_c14 = vs_c14[0].replace("@@ROWS14@@", table(vs_c14[1]))
    sheet = (here / "feasibility.txt").read_text().strip().splitlines() if (here / "feasibility.txt").exists() else []
    verdict = " ".join(ln.strip() for ln in sheet if ln.startswith(("No conflict", "CONFLICT", "UNPROVEN")))
    conf = sum(1 for c in rep["checks"] if c.get("limit_status") == "preference")
    sheet2 = (here / "feasibility_after.txt").read_text().splitlines() if (here / "feasibility_after.txt").exists() else []
    after = next((ln.strip(" -") for ln in sheet2 if ln.strip().startswith("- c15:") and "meets all" in ln), "")
    return ("<h2 id='judge'>The judge's result</h2><p>The project's judge is a program that measures a design against your limits. I did not write it and I cannot change its marks. "
            f"This design was <b>{covered}</b>. {against} Structure, ground, guards and routes lie outside the judge.</p>"
            f"<div class='notice'><b>{escape(rep['result_line'])}</b></div>"
            "<table><tr><th>Row</th><th>Mark</th><th>What the judge measured</th><th>My note</th></tr>" + body + "</table>" + vs_c14
            + "<p><b>What I changed in the judge's list of limits before drawing, from your answers of 7 December:</b> the building on at most 230 m² of ground (stmt-060, new); a wudu room "
            "on the main floor (stmt-063, new); the pantry required again (stmt-064); the guest room at 16 m² or more instead of 21 (stmt-061: you chose the 16.6 m² room; the 16 is my reading); and one "
            "allowance for C15 alone: floor area up to 450 m², the figure I put in the question about the pantry (it held the wudu room too); it now reads 449.9 m², "
            "the number you accepted on 7 December (stmt-071). The limits for the house's size "
            "(440 m²) and the lawn (110 m²) did not change before C15 was drawn and reviewed; on 7 December, after seeing C15, you made the size limit 450 m² (stmt-072), "
            "and the judge's line above is run with that. The auditor ran the first version of C15 against the list as C14 left it: 7 fails instead of 3 (the four more: "
            "the guest room under 21 m², the floor area and the room count as growth, and the wudu room answering a line that did not exist). In the first round I had also written an allowance for 21 rooms and marked it as "
            "confirmed by you; the auditor found that your answer names no number of rooms, so I took it out, and the room count is a fail until you say. "
            + (f"{'One row rests' if conf == 1 else f'{conf} rows rest'} on a limit that the list marks as confirmed by you, all of 7 December and each asked on its own: 20 rooms (stmt-068), "
               "329 m³ of digging (stmt-070), 449.9 m² of floor for C15 (stmt-071), and the general limit of 450 m² for the house's size (stmt-072; it was 440 m², my reading "
               "of your “about 430”). Every other limit is my reading of your words until you confirm it." if conf else
               "Every limit in the list is my reading of your words until you confirm it.") + "</p>"
            f"<p class='sub'>The judge's arithmetic sheet, run before drawing with every earlier study on record and the size limit at 440 m², said: “{escape(verdict)}” "
            + (f"Run again with your limit of 450 m² and with C15 on record, it lists C15 as meeting the size, lawn and ground limits together, and none of the seven older studies on that sheet (C08 to C11) does "
               f"(“{escape(after)}”). That is measured on a concept, not built or engineered. " if after else
               "So the size and lawn limits stay <b>untested</b> together. ")
            + "The judge compares C15's grass, counted between the wall faces, "
            "with C14's lawn as C14 counted it, to the walls' centre lines; that is not in C15's favour.</p>")


def review_block(here: Path) -> str:
    path = here / "review" / "summary.html"
    if path.exists():
        return path.read_text()
    return "<p><b>Nobody but the agent that drew C15 has read it yet.</b></p>"


def land_table(report: dict) -> str:
    land, prev = report["land"]["this"], report["land"]["prev"]
    rows = [("The building", "cover"), ("Lawn (to the garden walls' centre lines)", "lawn"), ("Planting beds", "bank"), ("Terraces and courts on the ground", "places"),
            ("Paths and stair landings", "paths"), ("Outdoor stairs", "stairs"), ("Strips outside the garden walls and at the road", "left")]
    body = "".join(f"<tr><td>{n}</td><td>{prev[k]:.0f} m²</td><td>{land[k]:.0f} m²</td></tr>" for n, k in rows)
    return ("<table><tr><th>Seen from above</th><th>C14</th><th>C15</th></tr>" + body
            + f"<tr><th>The field</th><th>{sum(prev[k] for _, k in rows):.0f} m²</th><th>{sum(land[k] for _, k in rows):.0f} m²</th></tr>"
            f"<tr><td>Grass between the faces of the garden walls</td><td>{prev['lawn'] - prev['wall_m2']:.0f} m²</td><td><b>{land['lawn'] - land['wall_m2']:.0f} m²</b></td></tr>"
            f"<tr><td><b>Ground outdoors that you can be on, open to the sky</b> (grass, beds, courts and terraces, between the wall faces)</td><td>{prev['open_sky']:.0f} m²</td><td><b>{land['open_sky']:.0f} m²</b></td></tr>"
            f"<tr><td>of that, the forecourt, where the cars turn (its whole area is {land['forecourt']:.0f} m²; the rest lies under its walls)</td><td>{prev['forecourt_open']:.0f} m²</td><td>{land['forecourt_open']:.0f} m²</td></tr>"
            f"<tr><td>Terrace and porch on the ground under a balcony or a roof (not in the line above)</td><td>{prev['under_cover']:.0f} m²</td><td>{land['under_cover']:.0f} m²</td></tr></table>"
            "<p class='sub'>Each square metre of the field is counted once, by what you see from above. A balcony over a terrace is not counted again. The first seven rows add up "
            "to the field by construction; the lawn in them runs to the middle of the garden walls. "
            "The strips are the ground between the garden walls and the boundaries (0.5 m on the north, 1 m on the east and south) and the wedge at the road; they are too narrow to use.</p>")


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
            f"The lowest flight starts {st['foot_out']:.2f} m nearer the hall than the others, and its first {D.STAIR_FOOT_OUT} steps are {st['foot_wide'][1] - st['foot_wide'][0]:.1f} m wide. "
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


def spaces_block(L, ms: dict, nums: dict) -> str:
    """Rule 2.7 (stmt-069): every outdoor surface with its measured way in and its typed use; the ground left over; the hollows; the weak rooms."""
    acc, lo = ms["space_access"], ms["leftover"]
    names = {r.id: (r.name or r.id).title() for lv in L.values() for r in lv.rooms}
    word = {"ok": ("pass", "has a use"), "weak": ("FAIL", "weak"), "ask": ("open", "your choice"), "roof": ("manual", "a roof")}
    groups: dict = {}
    for lv in L.values():
        for t in lv.terraces:
            name, verdict, use, cost = OUTDOOR_USE[t.id]  # a surface without a row stops the build
            g = groups.setdefault(name, {"ids": [], "m2": 0.0, "verdict": verdict, "use": use, "cost": cost, "doors": set(), "house": True, "road": True, "kind": t.kind})
            g["ids"].append(t.id)
            g["m2"] += t.geom.area
            g["doors"] |= set(acc[t.id]["doors"])
            g["house"] &= acc[t.id]["house"]
            g["road"] &= acc[t.id]["road"]
            if cost and not g["cost"]:
                g["cost"] = cost
            if use != "See above.":
                g["use"] = use
    rows = []
    for name, g in groups.items():
        if g["kind"] in C.NOT_FOR_PEOPLE:
            way = "No way in, and none is meant"
        elif g["doors"]:
            way = "A door from " + ", ".join(sorted(names.get(d, d) for d in g["doors"])) + ("; also from the road, outdoors" if g["road"] else "; from that room only")
        else:
            way = "On foot over the surfaces next to it" + (", from the house and from the road" if g["house"] and g["road"] else "")
        cls, w = word[g["verdict"]]
        rows.append(f"<tr><td>{escape(name)}</td><td>{g['m2']:.0f}</td><td>{escape(way)}</td><td>{escape(g['use'])}</td>"
                    f"<td class='{cls}'>{w}</td><td>{escape(g['cost'])}</td></tr>")
    left = "".join(f"<tr><td>{escape(k.capitalize())}</td><td>{v['m2']:.0f} m²</td><td>about {v['wide_m']:.1f} m wide, {v['long_m']:.0f} m long</td></tr>" for k, v in lo["parts"].items())
    hidden = "".join(f"<tr><td>{escape(a)}</td><td>{escape(b.format(**nums))}</td><td>{escape(c)}</td><td>{escape(d)}</td></tr>" for a, b, c, d in HIDDEN)
    return ("<h2 id='spaces'>Every space: how you get there and what it is for</h2>"
            "<p>You said: <i>“we should have a reason for everything we make … A user shouldn't look at this and say, ‘What the hell is this doing here? You can't even go "
            "there or you can't even do anything with that.’”</i> (stmt-069). The way into each space is measured from the model. What it is for, and whether that is "
            "reason enough, is my judgement: where I think the reason is weak I say so, with what it costs. Nothing here is changed in the drawings yet; each weak row is a "
            "question for the next design.</p>"
            "<h3>Outdoors</h3><table><tr><th>Space</th><th>m²</th><th>How you get there (measured)</th><th>What it is for</th><th>My verdict</th><th>What is weak, and what it costs</th></tr>"
            + "".join(rows) + "</table>"
            f"<h3>Ground that is left over</h3><p><b>{lo['total_m2']:.0f} m² of your 600 m² ({100 * lo['share']:.0f}%) is neither house nor any drawn place</b>, and no drawn way "
            "leads onto it. It is the strips between the garden's walls and the boundaries. They exist because the design keeps 1 m free along the boundaries (rule 4.7; you "
            "confirmed it for the east side on 7 December) and because the garden stands on walls. From the garden you cannot reach them: a wall with a railing is in the way. "
            "The bins and the gas tank are drawn in the north strip beside the garage, on bare ground, with no path to them.</p>"
            "<table><tr><th>Where</th><th>Area</th><th>Shape</th></tr>" + left + "</table>"
            "<p>What could be done with them, none of it drawn: plant them once with something that needs no care; pave a path from the forecourt to the bins and the gas tank; "
            "or, if the rule on the 1 m strip may give way on the south side, let the garden stair use it and be 1 m wider, which would also end decision 6. "
            "Whether a wall may stand on the boundary is not known (permit rules).</p>"
            "<h3>Made, and never entered</h3><table><tr><th>Space</th><th>Size</th><th>Why it is there</th><th>What I would ask</th></tr>" + hidden + "</table>"
            "<h3>Indoors</h3><p>Every room has its row in “A reason for every room” above, and every room is joined to its floor's stair by doors or openings (check 2.7). "
            "The rooms and corners whose use I find weak:</p><ul>" + "".join(f"<li>{escape(x.format(**nums))}</li>" for x in INDOOR_WEAK) + "</ul>")


def fig(src: str, caption: str, link: str | None = None) -> str:
    img = f"<img src='{src}' alt='{escape(caption[:80], quote=True)}' loading='lazy'>"
    if link:
        img = f"<a href='{link}'>{img}</a>"
    return f"<figure>{img}<figcaption>{caption}</figcaption></figure>"


def build(opt, gm, report: dict, model: dict, here: Path, cmp_html: str, elements, swalls) -> None:
    import os

    if os.environ.get("C15_NO_SHOTS"):  # the page alone, with the stills already in views/ (used while the 3D model is being worked on)
        taken = sorted(p_.stem for p_ in (here / "views").glob("*.png")) if (here / "views").exists() else []
    else:
        shots.write_page(here, model)
        taken = shots.take(here)
    L = opt.levels
    ew = report["earthworks"]
    gross = {k: lv.footprint.area for k, lv in L.items()}
    land, land0 = report["land"]["this"], report["land"]["prev"]
    g1, g0 = report["gross"]["this"], report["gross"]["prev"]
    ter = {t.id: t for lv in L.values() for t in lv.terraces}
    sw = report["site_walls"]
    cut0 = report["prev_cut"]
    prev_checks = json.loads((here.parent / "986_2026-12-06_claude-c14" / "checks.json").read_text())
    pits = [r for r in ew["rows"] if r["kind"] in ("pit", "void")]
    deepest = max(r["max_cut_m"] for r in pits)
    fails = [c for c in report["rules"] if c["status"] == "FAIL"]
    n_pass = sum(c["status"] == "pass" for c in report["rules"])
    n_open = sum(c["status"] == "open" for c in report["rules"])
    n_manual = sum(c["status"] == "manual" for c in report["rules"])
    sup = {r["id"]: r for r in report["support"]}
    court = next(t for t in L["main"].terraces if t.id == "court-w").geom.area
    porch = next(t for t in L["main"].terraces if t.id == "porch").geom.area
    circ = sum(r.geom.area for lv in L.values() for r in lv.rooms if r.kind in ("hall", "stair", "lift", "riser"))
    jd = json.loads((here / "judge.json").read_text()) if (here / "judge.json").exists() else {"checks": []}
    jrow = {c["id"]: c for c in jd["checks"]}
    import re as _re
    def jnum(cid, k):  # the k-th number in a judge row's message
        return float(_re.findall(r"(\d+(?:\.\d+)?) m[²³]", jrow[cid]["message"])[k]) if cid in jrow else 0.0
    j14 = json.loads((here / "judge_c14.json").read_text()) if (here / "judge_c14.json").exists() else {"checks": []}
    circ14 = next((float(_re.findall(r"was (\d+(?:\.\d+)?) m²", c["message"])[0]) for c in j14["checks"] if c["id"] == "growth.circulation_m2"), 130.24)  # C14's figure (audit F-02)
    ms = dict(report["measures"])
    ms["grass"] = jnum("site.lawn_m2", 0) or ms["grass"]  # the judge's figure, so the page gives one number (audit F-04)
    sun = C.winter_sun(opt)
    names = {"master garden door": "master's balcony door", "master east window": "master's corner window",
             "grandparents garden door": "guest room's garden door", "grandparents east window": "guest room's east window"}
    st = D.indoor_stair()
    main, lower = L["main"], L["lower"]
    wd = next(d for d in main.doors if "wudu" in (d.a, d.b))
    gw = next(d for d in main.doors if "wc-m" in (d.a, d.b))
    sun_half = C.winter_sun(opt, fin=0.7)
    r3 = ms.get("rails_3d")
    nums = dict(court=court, porch=porch, deepest=deepest, cut=ew["total_cut_m3"], cut0=cut0, cut_gain=ew["total_cut_m3"] - cut0,
                fill=ew["total_fill_m3"], fill0=prev_checks["earthworks"]["total_fill_m3"],
                cover=land["cover"], cover_pct=100 * land["cover"] / E.PARCEL.area,
                gross=g1, gross0=g0, gross_gain=g1 - g0,
                grass=ms["grass"], grass0=ms["grass_prev"], grass_gain=ms["grass"] - ms["grass_prev"],
                rect_u=ms["rect"][0], rect_v=ms["rect"][1], rect0_u=ms["rect_prev"][0], rect0_v=ms["rect_prev"][1],
                open_sky=land["open_sky"], open_sky0=land0["open_sky"], open_gain=land["open_sky"] - land0["open_sky"], forecourt=land["forecourt"],
                grass_b=ms["grass"] - 4.6, wudu_front=ms["wudu_front"],
                walls=report["walls_m"]["this"], walls0=report["walls_m"]["prev"],
                wall_22=max(w["height"] for w in sw if w["id"] == "GW-22"), wall_e=max(w["height"] for w in sw if w["id"] == "GW-E"),
                wall_n=max(w["height"] for w in sw if max(w["from"][1], w["to"][1]) < D.LAWN_N + 0.1 and min(w["from"][0], w["to"][0]) > 16),
                balc_e=ter["balc-e"].geom.area, balc_e0=14.2, t_south=ter["t-south"].geom.area, loggia=ter["loggia"].geom.area, ps=ter["ps-f1"].geom.area,
                fore_deck=ter["fore-deck"].geom.area, gs_land=D.GS_B0 - D.GS_A1,
                steps_road=ms["steps_road"], steps_lounge=ms["steps_lounge"], joints=ms["joints"], w3_max=ms["w3_max"], way_in=ms["way_in"],
                seen_hall=100 * ms["seen"]["hall"], foot_out=st["foot_out"], foot_w=st["foot_wide"][1] - st["foot_wide"][0],
                wudu_w=E.room_dims(main.room("wudu"))[0], wudu_d=E.room_dims(main.room("wudu"))[1], wudu_grid=main.room("wudu").geom.area,
                wudu_wc=((wd.u - gw.u) ** 2 + (wd.v - gw.v) ** 2) ** 0.5, pantry_grid=main.room("pantry").geom.area,
                pantry_walk=abs(next(d.v for d in main.doors if {d.a, d.b} == {"hall", "kitchen"}) - next(d.v for d in main.doors if {d.a, d.b} == {"hall", "pantry"})),
                cl_lobby_grid=lower.room("lobby-g").geom.area, undug=D.UNDUG.area,
                circ=jnum("site.circulation_share", 0) or circ, circ0=circ14,
                circ_pct=100 * (jnum("site.circulation_share", 0) or circ) / g1,
                rails_3d=("The railings the 3D model itself draws were tested against the same joints: none closes a way." if r3 == [] else
                          ("The 3D model's rails still close: " + "; ".join(r3) + "." if r3 else "")),
                forecourt_open=land["forecourt_open"],
                leftover=ms["leftover"]["total_m2"], leftover_pct=100 * ms["leftover"]["share"],
                halls_road=E.room_dims(L["road"].room("hall-r"))[2] + E.room_dims(L["road"].room("lobby-r"))[2],
                joints_closed=("None is closed." if not ms.get("joints_closed") else
                               "One is too narrow by that measure: " + "; ".join(ms["joints_closed"]).replace("→", "to") + ". It is the foot of the porch steps (decision 6)."),
                joint_min=ms.get("joint_min", 0.0),
                w2_lo=ms["w2"]["rs-f1"][0], w2_hi=ms["w2"]["rs-f1"][1], w4_lo=ms["w4"]["rs-f2"][0], w4_hi=ms["w4"]["rs-f2"][1], w4_land=ms["w4"]["rs-l1"][1],
                seat_wall=ms["wudu"]["seat_to_wall"], seat_trough=D.WUDU_TROUGH_N - D.WUDU_SEATS[0][3], seat_side=ms["wudu"]["seat_side"],
                wudu_mid=100 * ms["wudu"]["floor_from_mid"], wudu_any=100 * ms["wudu"]["floor_from_any"],
                ps_w=ms["flight_clear"]["ps-f1"]["min"], gs1_w=ms["flight_clear"]["gs-f1"]["min"], gs2_w=ms["flight_clear"]["gs-f2"]["min"],
                cs_w=min(ms["flight_clear"][k]["min"] for k in ("cs-f1", "cs-f2", "cs-f3")), rs_w=min(ms["flight_clear"][k]["min"] for k in ("rs-f1", "rs-f2")),
                bench_gap=8.0 - D.ALCOVE_BENCH[2], cup_w=D.ALCOVE_CUPBOARDS[2] - D.ALCOVE_CUPBOARDS[0], cup_d=D.ALCOVE_CUPBOARDS[3] - D.ALCOVE_CUPBOARDS[1],
                tree_fill_lo=ms["tree_fill"][0], tree_fill_hi=ms["tree_fill"][1], tree_min=ms["tree_min"],
                sun_text="; ".join(f"{names[k]} {b:.1f} h" for k, (a, b) in sun.items()), sun_half=min(v[1] for k, v in sun_half.items() if "door" in k),
                **threed_text(here),
                **{"cl_" + k.replace("-", "_"): E.room_dims(lv.room(k))[2] for lv in L.values()
                   for k in ("entry", "wc-m", "lav", "laundry", "gens", "guest", "gwalk", "lobby-g", "wudu", "pantry") if any(r.id == k for r in lv.rooms)},
                **{"s_" + k.replace("-", "_"): v for k, v in sup.items()})
    misses = [c for c in report["rules"] if c["status"] == "MISS"]
    cuts = len(opt.sections["ew"]) + len(opt.sections["ns"])
    last_cut = "ABCDEFGHIJKL"[cuts - 1]
    n_cuts_word = {8: "Eight", 9: "Nine", 10: "Ten"}.get(cuts, str(cuts))

    p: list[str] = []
    a = p.append
    a("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>My House · C15</title><style>{CSS}</style></head><body><main>")
    a("<header><h1>My House · C15<br>C14 after your review: a clear lawn, an open way down to it, a wudu room and a pantry</h1>"
      "<p class='sub'>Claude Code · 7 Dec 2026 · after your review of C14 (stmt-058, stmt-059) and your answers of 7 December (stmt-060 to stmt-066)</p></header>")
    a("<nav><a href='#judge'>Judge</a><a href='#answers'>Your review</a><a href='#idea'>The idea</a><a href='#compare'>C14 vs C15</a><a href='#field2'>The field</a><a href='#reasons'>Reasons</a><a href='#spaces'>Every space</a>"
      "<a href='#3d'>3D</a><a href='#stair'>Stair + lift</a><a href='#lower'>Lower floor + garden</a><a href='#main'>Main floor</a><a href='#road'>Road level</a><a href='#life'>Daily life</a>"
      "<a href='#stands'>What stands on what</a><a href='#sections'>Sections</a><a href='#review'>Review</a><a href='#rules'>Rule check</a><a href='#decisions'>Your decisions</a></nav>")
    a("<div class='notice'><b>Exploratory concept.</b> Nothing here is stored in the project record or validated. The site is still unconfirmed. "
      "Nothing is engineered, permit-ready or code-checked: the structure shown is a consistent concept for an engineer to design, not a design by one. "
      "<a href='#limits'>All limits</a>.</div>")
    a(judge_block(here))
    a("<h2 id='answers'>Your review of 7 December, point by point</h2>"
      + "".join(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>" for h, t in ANSWERS))

    a("<h2 id='idea'>The idea in one minute</h2><div class='split'><div>")
    if "house-se" in taken:
        a(fig("views/house-se.png", "<b>C15 on your field, from the south-east.</b> Road top left, the two lawns bottom right, the garden stair along the south side.", "3d.html"))
    a("</div><div><ul class='big'>" + "".join(f"<li><b>{escape(h.format(**nums))}</b> {escape(t.format(**nums))}</li>" for h, t in IDEA) + "</ul></div></div>")
    miss = "<b style='display:inline;font-size:inherit' class='MISS'>not met</b>"
    met = "<b style='display:inline;font-size:inherit' class='pass'>met</b>"
    a("<div class='cards'>"
      f"<div class='card'><b>{land['cover']:.0f} m²</b><span>of your 600 m² under the building ({100 * land['cover'] / E.PARCEL.area:.0f}%), as in C14 and as you chose (stmt-060)</span></div>"
      f"<div class='card'><b>{ms['grass']:.0f} m²</b><span>of grass between the garden walls, open to the sky (C14: {ms['grass_prev']:.0f}, counted the same way). Target about 110–120 m²: {met if ms['grass'] >= 110 else miss}</span></div>"
      f"<div class='card'><b>{ms['rect'][0]:.2f} × {ms['rect'][1]:.2f} m</b><span>the largest clear rectangle of the main lawn (C14: {ms['rect_prev'][0]:.2f} × {ms['rect_prev'][1]:.2f} m)</span></div>"
      f"<div class='card'><b>{land['open_sky']:.0f} m²</b><span>of ground outdoors that you can be on, open to the sky (C14: {land0['open_sky']:.0f}); {land['forecourt_open']:.0f} m² of it are the forecourt</span></div>"
      f"<div class='card'><b>{g1:.0f} m²</b><span>of floor on three floors (road {gross['road']:.0f}, main {gross['main']:.0f}, lower {gross['lower']:.0f}); C14: {g0:.0f} m². Your limit since 7 December, at most 450 m² (stmt-072): {met if g1 <= 450 else miss}</span></div>"
      f"<div class='card'><b>{ms['steps_road']} steps</b><span>from the road to the main lawn, in the open, across no sitting place; {ms['steps_lounge']} from the lounge</span></div>"
      f"<div class='card'><b>{ew['total_cut_m3']:.0f} m³</b><span>to dig (C14: {cut0:.0f} m³); {ew['total_fill_m3']:.0f} m³ of fill, most of it under the lawns. Deepest dig {deepest:.1f} m</span></div>"
      f"<div class='card'><b>{n_pass} pass</b><span>of my own checks; {len(fails)} fail, {len(misses)} target not met, {n_open} waits for your decision; {n_manual} more are my judgement, not measured. The judge's marks are at the top</span></div></div>")
    if fails:
        a("<div class='notice'><b>Failing checks of mine:</b> " + escape("; ".join(c["id"] for c in fails)) + "</div>")

    a(cmp_html)
    a("<h3>What changed, in words</h3><table><tr><th>Where</th><th>Change</th></tr>"
      + "".join(f"<tr><td>{escape(h)}</td><td>{escape(t.format(**nums))}</td></tr>" for h, t in CHANGES) + "</table>")
    a("<h2 id='field2'>Your field, piece by piece</h2><p>You said that by “lawn” you meant the outdoor area, and that it may be grass or paving (stmt-058, stmt-059). "
      "This table counts the whole field once, seen from above.</p>" + land_table(report))
    a("<h2 id='reasons'>A reason for every room</h2><p>You asked for a reason for everything (stmt-057). For each room: why it stands where it does, and why it has its size. "
      "Where my reason is weak, the row says “Weak”. The sizes are measured inside the walls.</p>" + reasons_table(L, nums))
    a(spaces_block(L, ms, nums))

    a("<h2 id='3d'>The 3D model</h2><p>Drag to turn, scroll to zoom. The buttons at the top switch between the whole house, each floor alone, the stair and lift, the field, "
      "the digging and what stands on what. <a class='btn' href='3d.html'>Open full screen</a></p><iframe src='3d.html' title='3D model'></iframe>")
    eye = [("eye-road-stair", "<b>At the head of the road stair.</b> An open railing on the court side; you look over the court and down the hill."),
           ("eye-garden-stair", "<b>At the foot of the court stair,</b> looking down the garden stair to the main lawn."),
           ("eye-porch", "<b>From the main lawn:</b> the garden stair's foot, the lounge's porch with its railing, and the garden terrace."),
           ("eye-stair-foot", "<b>Lower floor, standing in the hall in front of the stair:</b> the two wide steps, the flight with its balustrade on the right, "
            "and on the left the alcove with its bench and the low cupboards behind it, under the upper flight. From near the lounge's opening you see only a corner of the wide steps.")]
    got = [(n, c) for n, c in eye if n in taken]
    if got:
        a("<h3>Four places at eye height</h3><div class='two'>" + "".join(fig(f"views/{n}.png", c, "3d.html") for n, c in got) + "</div>")

    a("<h2 id='stair'>The stair and the lift</h2><div class='split'><div>")
    if "stair" in taken:
        a(fig("views/stair.png", "<b>The stair and the lift alone,</b> through all three floors. Four people stand in the lift.", "3d.html#mode=stair"))
    a("</div><div>" + stair_table()
      + "<h3>The lift</h3><p>Unchanged (stmt-062). Car 1.10 × 1.40 m inside, in a shaft 1.80 × 1.89 m, door on the hall side on every floor. It is comfortable for three people and close for four; "
        "the four drawn stand 1 cm from the walls and 4 cm apart. A wheelchair and a helper fit; the plate of a 630 kg car says 8. A stretcher, a bed or a sofa goes by the stair (stmt-054).</p></div></div>")

    a("<h2 id='field'>Your field and the house on it</h2><div class='two'>")
    if "field" in taken:
        a(fig("views/field.png", "<b>The bare field.</b> Contour lines with their heights; the two arrows are the two slopes.", "3d.html#mode=field"))
    a(fig("drawings/site.png", f"<b>The house on the field.</b> Dashed lines: where the ground is exactly at the main and lower floor levels. A–{last_cut}: the section cuts.", "drawings/site.svg"))
    a("</div>")

    intro = {"road": "You arrive here, by car or on foot. Floor 1677.50, level with the road. New: the forecourt is drawn as one paved surface, and the stair down to the court has an open railing.",
             "main": "The family's day floor, one storey below the road. Floor 1673.60. New: the wudu room beside the front door and the pantry opposite the kitchen; the balcony ends at the corner again.",
             "lower": "Children, the guest room, the lounge and the garden. Floor 1670.00. New: the garden stair down the south side and the porch steps; a clear lawn; "
                      "the lobby with the household store; the stair's wide first steps."}
    for key in ("lower", "main", "road"):
        lv = L[key]
        a(f"<h2 id='{key}'>{escape(lv.title.title())}</h2><p>{intro[key]}</p><div class='split'><div>")
        if f"open-{key}" in taken:
            a(fig(f"views/open-{key}.png", f"<b>{escape(lv.title.title())} in 3D,</b> everything above lifted off.", f"3d.html#mode={key}"))
        a("</div><div><h3>How this floor works</h3><ul>" + "".join(f"<li>{escape(n)}</li>" for n in lv.notes) + "</ul></div></div>")
        a(fig(f"drawings/{key}.png", f"<b>{escape(lv.title.title())} plan</b>, furnished. Black squares: columns. Purple dashes: beams overhead. Brown: retaining and site walls that stand there; "
              "dashed grey: walls under this floor or under paving that people walk across. Blue lines: 1.1 m guards. Arrows: grid north, true north, qibla. Click for full size.", f"drawings/{key}.svg"))
        a("<details><summary>Room sizes on this floor</summary>" + schedule(lv) + "</details>")

    a(f"<h2 id='life'>Daily life, walked through the plan</h2><p>{len(report['walkthroughs'])} things your family does. Each walk is measured on the plan, "
      "and each has a limit of mine. Where a walk differs from C14, the check below gives C14's number.</p>" + walk_table(report))

    a("<h2 id='stands'>What stands on what</h2>"
      "<p>Your question about C10 (<i>“Garage stays on top of what? Also the main floor stays on top of what?”</i>), answered again for C15. "
      "Each answer is measured: a script walks every 25 cm of every slab and finds what holds it. You found C14's 3D view of this a mess; it is rebuilt to show one floor at a time.</p>")
    for h, t in STANDS:
        a(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>")
    three = [(n, c) for n, c in (("structure-road", "<b>The garage floor</b> and what carries it."), ("structure-main", "<b>The main floor</b> and what carries it."),
                                 ("structure-lower", "<b>The lower floor</b> and what carries it.")) if n in taken]
    if three:
        a("<div class='two'>" + "".join(fig(f"views/{n}.png", c, "3d.html#mode=structure") for n, c in three) + "</div>")
    elif "structure" in taken:
        a(fig("views/structure.png", "<b>What stands on what, in 3D.</b>", "3d.html#mode=structure"))
    a("<details><summary>The same on one sheet, as a plan of each floor</summary>"
      + fig("drawings/supports.png", "<b>What stands on what.</b> Each floor coloured by what carries it, over the walls, beams and columns of the storey below. "
            "No red: nothing stands on nothing.", "drawings/supports.svg") + "</details>")

    a("<h2 id='outside'>The arrival court and every outdoor stair</h2>"
      "<p>The road stair and the court stair have C14's steps; the garden stair and the porch steps are new, and the lawn stair is gone (rules 4.10, 4.11):</p>"
      "<table><tr><th>Stair</th><th>Route</th><th>Flights</th><th>Landings</th><th>Width between the wall faces, as the plans draw them</th></tr>")
    fc = ms["flight_clear"]
    for st_ in D.outdoor_stairs():
        fl = " + ".join(f"{f.risers} × {f.rise * 1000:.0f} mm / {f.going * 1000:.0f} mm" for f in st_.flights)
        ws = [fc[f.id]["min"] for f in st_.flights]
        wtxt = (f"{ws[0]:.2f} m" if len(set(ws)) == 1 else
                ", ".join(f"{w:.2f} m" for w in ws) + " (one figure per flight, from the top down)")
        low = min(ws) < 1.0
        a(f"<tr><td>{escape(st_.name.title())}</td><td>{escape(st_.route)}</td><td>{fl}</td><td>≥ {st_.landing_min:.1f} m between flights, top and bottom</td>"
          f"<td{' class=FAIL' if low else ''}>{wtxt}{'; under the 1.0 m my check asks for' if low else ''}; handrails {escape(st_.handrails)}</td></tr>")
    a("</table><p class='sub'>The widths are measured on the plan at 19 places down each flight, between the faces of the walls drawn beside it; the narrowest is given. "
      "A handrail on each side takes about 0.1 m more. Earlier versions of this page gave typed figures (1.40, 1.27, 1.10 and 1.0 m).</p>")
    a(f"<p>The court is {court:.1f} m² open plus a {porch:.1f} m² covered porch at the front door, as in C14. The wudu room's window looks into that porch.</p>")

    a(f"<h2 id='sections'>Sections through the hill</h2><p>{n_cuts_word} cuts in true scale, two ways, through every outdoor stair, the lift pit, the forecourt and the wudu room. "
      "Every column and wall is drawn from the same list as the plans and the 3D model.</p>")
    a(fig("drawings/sections.png", f"<b>Sections A–{last_cut}.</b> Brown line: today's ground. Hatch: dug (brown) or filled (green). Black: columns and beams. Grey: walls with their real tops and footings.", "drawings/sections.svg"))
    a("<div class='split'><div>")
    if "dig" in taken:
        a(fig("views/dig.png", "<b>Digging and filling:</b> the field alone, with what is dug and what is filled.", "3d.html#mode=dig"))
    a("</div><div><h3>Earthwork</h3><table><tr><th>Where</th><th>Area</th><th>Dig</th><th>Fill</th></tr>")
    for r in ew["rows"]:
        nm = r["zone"].split(" (")[0].replace(" + Garden", "").strip() or "stair landing"
        dig = f"{r['cut_m3']:.0f} m³, up to {r['max_cut_m']:.1f} m" if r["cut_m3"] >= 1 else "–"
        fil = f"{r['fill_m3']:.0f} m³, up to {r['max_fill_m']:.1f} m" if r["fill_m3"] >= 1 else "–"
        a(f"<tr><td>{escape(nm)}</td><td>{r['area_m2']:.0f} m²</td><td>{dig}</td><td>{fil}</td></tr>")
    a(f"<tr><th>Total</th><th></th><th>≈ {ew['total_cut_m3']:.0f} m³</th><th>≈ {ew['total_fill_m3']:.0f} m³</th></tr></table>"
      f"<p class='sub'>The main floor has two rows: the wudu room with the entry, and the pantry. {escape(ew['method'])} Inferred from the survey TIN, not a soil survey.</p></div></div>")

    a("<h2 id='review'>Review</h2>" + review_block(here)
      + "<h3>My own review of C15</h3><ul>" + "".join(f"<li>{escape(x.format(**nums))}</li>" for x in REVIEW) + "</ul>"
      + "<details><summary>Weak points carried over from C13 and C14, unchanged</summary><ul>" + "".join(f"<li>{escape(x)}</li>" for x in REVIEW_PREV) + "</ul></details>")

    a("<h2 id='rules'>Rule check (rule 8.1)</h2><p>These are my own checks, below the judge's and separate from them. Each of your rules, how it was checked, and the evidence. “Measured” means a script tested the geometry "
      "in design.py; “designer's judgement” is my own opinion and counts for nothing with the judge.</p>")
    a(checklist(report, "rule"))
    a("<h3>The quality steps you accepted on 5 Dec 2026 (rules 8.6–8.10 and 4.12)</h3>" + checklist(report, "quality"))
    a("<h3>The checks the reviewers asked for (CONSOLIDATED §7, and the C14 review)</h3>" + checklist(report, "new"))
    a(f"<p class='sub'>Geometry hygiene: {escape('; '.join(c['evidence'] for c in report['rules'] if c['group'] == 'geom' and c['status'] != 'pass') or 'no overlapping rooms on any floor')}. "
      f"Overlapping labels: {escape(str({k: v for k, v in report['label_collisions'].items() if v}) or 'none')}.</p>")

    a("<h2 id='decisions'>Your decisions</h2><p>Seven are new in C15, and the ninth holds your review of 7 December. I will ask them one at a time, and each number in the first one on its own.</p>")
    for k, (h, t, rec) in enumerate(DECISIONS, 1):
        body = re.sub(r" ([A-D])\. (?=[A-Z])", r"<br><b style='display:inline'>\1.</b> ", escape(t.format(**nums)))  # one option per line
        a(f"<div class='q'><b>{k}. {escape(h.format(**nums))}</b>{body}<br><i>My recommendation:</i> {escape(rec.format(**nums))}</div>")
    a("<details><summary>What you answered before (C12, C13 and C14)</summary>"
      + "".join(f"<div class='ans'><b>{escape(h)}</b>{escape(t.format(**nums))}</div>" for h, t in ANSWERED) + "</details>")
    a("<h2 id='limits'>Limits of this study</h2><ul>" + "".join(f"<li>{escape(x)}</li>" for x in LIMITS) + "</ul>")
    a("<p class='sub'>Rebuild: <code>.venv/bin/python projects/my-house/design/985_2026-12-07_claude-c15/build.py</code>, then <code>export.py</code> and the judge (README.md). "
      "Geometry and structure are in design.py; plans, sections, the support sheet, the 3D model and the checks are drawn from it.</p></main></body></html>")
    (here / "index.html").write_text("".join(p))
