"""C14 ↔ C15 comparison (rule 8.5): a table of only what changed, and each floor side by side with the
changed rooms and terraces outlined in orange.

C14 is read with C14's own code in a separate process (prev_dump.py), so the two engines never mix.
Areas in the table are on the grid lines (gross), the measure both designs share.
"""

from __future__ import annotations

import json
import subprocess
import sys
from html import escape
from pathlib import Path

import checks as C
import engine as E
from shapely import wkt as W

LEVEL_KEYS = ("road", "main", "lower")
LEVEL_NAMES = {"road": "Road level", "main": "Main floor", "lower": "Lower floor + garden"}
HERE = Path(__file__).resolve().parent
C11_DIR = HERE.parent / "986_2026-12-06_claude-c14"  # the design before this one

# What C14's own files and its reviews say, for the rows a geometry dump cannot show
C11_FACTS = {
    "The way from the road to the main lawn": "court stair, a 1.1 m walk, through the loggia past its table, a 1.85 m gap, the garden terrace, then the lawn stair in the middle of the lawn",
    "The way from the lounge to the main lawn": "east door, garden terrace, platform, 16 steps along the garden wall",
    "Grass between the faces of the garden walls": "99 m²",
    "Largest clear rectangle of the main lawn": "3.25 × 6.25 m",
    "Wall on the court side of the road stair": "at forecourt height all the way down: up to 3.85 m above the steps",
    "Forecourt's southern part": "drawn as a timber deck",
    "Wudu": "a low tap at the shower bench of two bathrooms; no room",
    "Dry food": "tall larder cupboards in the kitchen and the hall; no pantry",
    "South terrace and east balcony": "joined: the balcony ran 1.2 m round the corner on one more column, with a walkway across the slats",
    "Store on the lower floor (clear)": "4.0 m² under the stair, and the guest room's dressing room (6.9 m²), reached only through the guest room",
    "Guest room": "20.0 m² with its entrance corner; a dressing room behind the lift",
    "Foot of the lower stair": "first step 1.4 m inside the stair box, seen from 58% of the hall and not from the lounge (a reviewer's measure)",
    "Boys' room: way past the wardrobe": "0.50 m",
    "Living room: bookcase screen inside the hall's opening": "0.70 m",
    "Guard lines on the plans": "also across the head of the road stair, across the forecourt, across the garage doors and between the garden terrace and the upper lawn",
    "East side of the lounge's porch": "a concrete wall 3.6 m above the porch's floor (drawn on the main-floor plan only)",
    "A table outdoors at the lounge's level": "a table for four in the loggia, in the way to the garden terrace",
    "Garden store under the garden terrace": "about 3 m², drawn with a door from the lawn, not in the floor area",
    "3D model": "rails by a rule of its own (glass across two stairs); the digging view with beams, columns and walls; one structure view",
}


def _c13_items() -> dict:
    out = subprocess.run([sys.executable, str(HERE / "prev_dump.py"), "items"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def _sig(it) -> str:
    g = W.loads(it["wkt"]).normalize().simplify(0.01)
    return f"{it['name']}|{g.wkt}"


def differing(old: dict, new: dict, key: str) -> tuple[set, set]:
    a = {i["id"]: _sig(i) for i in old[key] if i["name"]}
    b = {i["id"]: _sig(i) for i in new[key] if i["name"]}
    da = {k for k, v in a.items() if b.get(k) != v}
    db = {k for k, v in b.items() if a.get(k) != v}
    return da, db


def _area(items, key, rid):
    it = next((i for i in items[key] if i["id"] == rid), None)
    return f"{it['area']:.1f} m²" if it else "—"


def metrics(items: dict, ew: dict, extra: dict) -> dict:
    rows = {}
    fps = {k: W.loads(items[k + "_footprint"]) for k in LEVEL_KEYS}
    # the house's outer walls are given so that a planting bed is counted to their faces, as in the field table (audit G-04)
    land = C.land_use_items(items, house=[fp.buffer(E.EXT_OUT, join_style=2) for fp in fps.values()])
    rows["Lawn, to the garden walls' centre lines"] = ", ".join(f"{k} {v:.0f}" for k, v in land["lawns"].items()) + f" = {land['lawn']:.0f} m²"
    rows["Planting beds"] = f"{land['bank']:.0f} m²"
    rows["Terraces and courts on the ground"] = f"{land['places']:.0f} m²"
    rows["Paths and stair landings"] = f"{land['paths']:.0f} m²"
    rows["Outdoor stairs"] = f"{land['stairs']:.0f} m²"
    rows["Floors (grid): road / main / lower"] = " / ".join(f"{fps[k].area:.0f}" for k in LEVEL_KEYS) + f" = {sum(f.area for f in fps.values()):.0f} m²"
    rows["Ground under the building"] = f"{land['cover']:.0f} m² ({100 * land['cover'] / E.PARCEL.area:.0f}% of the field)"
    rows["Building plus all paving, slabs and stairs"] = f"{land['hard']:.0f} m² ({100 * land['hard'] / E.PARCEL.area:.0f}%)"
    for key, rid, label in (("main", "kitchen", "Kitchen"), ("main", "dining", "Dining"), ("main", "living", "Living"),
                            ("main", "master", "Master bedroom"), ("main", "hall", "Main family hall"),
                            ("main", "entry", "Entry"), ("main", "wc-m", "Guest WC"), ("main", "wudu", "Wudu room"), ("main", "pantry", "Pantry"),
                            ("main", "balc-e", "East balcony"), ("main", "t-south", "South terrace"),
                            ("lower", "gens", "Guest room's ensuite"), ("lower", "gwalk", "Room behind the lift (dressing room, now the household store)"),
                            ("lower", "lobby-g", "Lobby at the guest room"),
                            ("lower", "lav", "Family bathroom"), ("lower", "store-u", "Store under the stair"),
                            ("lower", "stair-l", "Lower stair (in C15 with the open alcove under its upper flight)"), ("lower", "loggia", "Lounge porch (the old loggia)"),
                            ("lower", "boys", "Boys"), ("lower", "girls", "Girls"), ("lower", "guest", "Guest room"),
                            ("lower", "lounge", "Garden lounge"), ("lower", "laundry", "Laundry"), ("lower", "hall-l", "Lower family hall"),
                            ("lower", "t-low", "Garden terrace (slab)"), ("lower", "lawn-up", "Upper lawn (drawn)"),
                            ("road", "garage", "Garage"), ("road", "office", "Quiet office"), ("road", "hall-r", "Road-level entrance hall"),
                            ("road", "porch-r", "Road-level entrance porch (outside)")):
        rows[f"{label} (grid)"] = _area(items, key, rid)
    rows["Floor extents u: road / main / lower"] = " / ".join(f"{fps[k].bounds[0]:.1f}–{fps[k].bounds[2]:.1f}" for k in LEVEL_KEYS)
    terr = {i["name"].title(): i["area"] for i in items["main"] if i["kind"] in ("terrace",) and i["name"]}
    rows["Main-floor terraces"] = ", ".join(f"{k} {v:.0f}" for k, v in terr.items()) + f" = {sum(terr.values()):.0f} m²"
    court = next((i for i in items["main"] if i["id"] == "court-w"), None)
    porch = next((i for i in items["main"] if i["id"] == "porch"), None)
    rows["Arrival court"] = f"{court['area']:.1f} m²" + (f" + {porch['area']:.1f} m² covered porch" if porch else "")
    rows["Earthwork (inferred)"] = f"dig {ew['total_cut_m3']:.0f} m³ · fill {ew['total_fill_m3']:.0f} m³"
    pits = [r for r in ew["rows"] if r["kind"] in ("pit", "void")]
    rows["Deepest building cut"] = f"{max(r['max_cut_m'] for r in pits):.2f} m"
    rows.update(extra)
    return rows


def _crop_svg(svg: Path, crop) -> None:
    x0, y0, x1, y1 = crop
    txt = svg.read_text()
    head, rest = txt.split(">", 1)
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" '
            f'viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}"')
    svg.write_text(head + ">" + rest)
    subprocess.run(["rsvg-convert", "-w", "1400", "-o", str(svg.with_suffix(".png")), str(svg)], check=True)


CSS = """
.cmp table td.diff{background:rgba(240,138,60,.13)}
.cmp input[type=radio]{position:absolute;opacity:0}
.cmp label{display:inline-block;margin:14px 6px 10px 0;border:1px solid #ddd8cc;border-radius:6px;padding:6px 12px;cursor:pointer;font-weight:600;font-size:14px;background:#fff}
.cmp input:checked+label{background:#1f6f6a;color:#fff;border-color:#1f6f6a}
.cmp .pane{display:none}
.cmp #t-main:checked~#p-main,.cmp #t-lower:checked~#p-lower,.cmp #t-road:checked~#p-road,.cmp #t-sec:checked~#p-sec{display:block}
.cmp .pair{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media (max-width:900px){.cmp .pair{grid-template-columns:1fr}}
"""


def section(opt, report: dict, here: Path, elements=()) -> str:
    c13 = _c13_items()  # C14, the design before this one
    c14 = C.items_of(opt)  # C15
    cdir = here / "compare"
    cdir.mkdir(exist_ok=True)
    caps = {}
    for key in LEVEL_KEYS:
        d11, d12 = differing(c13, c14, key)
        svg = cdir / f"c15-{key}.svg"
        drawn = E.draw_level(opt.levels[key], opt, svg, highlight=d12)
        crop = drawn.get("crop_garden", drawn["crop"]) if key == "lower" else drawn["crop"]  # the lower floor with its garden: that is where C15 differs
        if key == "main":  # with the arrival court and the road stair, whose wall changed
            x0, y0, x1, y1 = drawn["crop"]
            crop = (min(x0, 230.0), y0, x1, max(y1, 1720.0))
        _crop_svg(svg, crop)
        subprocess.run([sys.executable, str(here / "prev_dump.py"), "render", key, str(cdir / f"c14-{key}.svg"), ",".join(sorted(d11)),
                        ",".join(f"{c:.1f}" for c in crop)], check=True)
        name11 = {i["id"]: i["name"].title() for i in c13[key]}
        name12 = {i["id"]: i["name"].title() for i in c14[key]}
        caps[key] = (sorted({name11[i] for i in d11 if name11.get(i)}), sorted({name12[i] for i in d12 if name12.get(i)}))
    c13_ew = json.loads((C11_DIR / "checks.json").read_text())["earthworks"]
    low, main = opt.levels["lower"], opt.levels["main"]
    ms = report["measures"]
    extra12 = {
        "The way from the road to the main lawn": f"court stair, then the garden stair down the south side: {ms['steps_road']} steps from the road in the open, across no sitting place",
        "The way from the lounge to the main lawn": f"south door, the porch, 8 steps down to the garden stair's landing, 8 more: {ms['steps_lounge']} steps",
        "Grass between the faces of the garden walls": f"{ms['grass']:.0f} m²",
        "Largest clear rectangle of the main lawn": f"{ms['rect'][0]:.2f} × {ms['rect'][1]:.2f} m",
        "Wall on the court side of the road stair": f"follows the steps, at most {ms['w3_max']:.2f} m above them, with an open railing",
        "Forecourt's southern part": "a slab on piers, paved like the rest of the forecourt",
        "Wudu": f"a room of its own beside the front door, {E.room_dims(main.room('wudu'))[2]:.1f} m² inside, two places, no toilet in it (stmt-063)",
        "Dry food": f"a walk-in pantry across the hall from the kitchen's opening, {E.room_dims(main.room('pantry'))[2]:.1f} m² inside (stmt-064)",
        "South terrace and east balcony": "apart again: the balcony ends at the house's corner; no column in the lawn, no walkway (stmt-059)",
        "Store on the lower floor (clear)": f"the household store behind the lift, {E.room_dims(low.room('gwalk'))[2]:.1f} m², reached from a lobby off the hall (stmt-061); the store under the stair is gone, an open alcove with a bench and low cupboards is in its place",
        "Guest room": "16.6 m², the rectangle without the entrance corner, which is a lobby; its wardrobe in the room",
        "Foot of the lower stair": f"pulled 0.62 m out, two steps 2.3 m wide: seen from {100 * ms['seen']['hall']:.0f}% of the hall and from the southern part of the lounge's opening; an open alcove with a bench under the upper flight",
        "Boys' room: way past the wardrobe": "0.65 m (the wardrobe on the east wall)",
        "Living room: bookcase screen inside the hall's opening": f"{ms['way_in']:.2f} m",
        "Guard lines on the plans": f"only where there is a drop; a check finds no rail, wall or furniture across any of the {ms['joints']} places where two outdoor surfaces meet at one height",
        "East side of the lounge's porch": "open to the main lawn: a railing on the foundation wall and one post at the corner",
        "A table outdoors at the lounge's level": "none drawn: the garden terrace is a way (decision 4)",
        "Garden store under the garden terrace": "taken out (decision 5)",
        "3D model": "rails from the plans' guard lines; the digging view with the field alone; what stands on what, one floor at a time; views at eye height",
    }
    facts11 = dict(C11_FACTS)
    t11 = metrics(c13, c13_ew, facts11)
    t12 = metrics(c14, report["earthworks"], extra12)
    keys = list(t12)
    differ = [k for k in keys if t11.get(k) != t12.get(k)]
    same = [k for k in keys if k not in differ]
    head = "<tr><th></th><th>C14<br><span class='sub'>6 Dec 2026</span></th><th>C15<br><span class='sub'>this design</span></th></tr>"

    def rows(ks, mark):
        return "".join(f"<tr><td>{escape(k)}</td><td class='{'diff' if mark else ''}'>{escape(str(t11.get(k, '—')))}</td>"
                       f"<td class='{'diff' if mark else ''}'>{escape(str(t12.get(k, '—')))}</td></tr>" for k in ks)

    v = int(Path(here / "checks.py").stat().st_mtime)
    h = [f"<style>{CSS}</style><section class='cmp' id='compare'><h2>C14 and C15 side by side</h2>",
         "<p>The table shows <b>only what changed</b> (areas on the grid lines, the one measure both designs share). Below it, the same floor of C14 and C15 "
         "side by side, with every changed room or terrace outlined in orange.</p>",
         f"<table>{head}{rows(differ, True)}</table>",
         f"<details><summary>{len(same)} rows that did not change</summary><table>{head}{rows(same, False)}</table></details>"]
    panes = []
    for k, lab in (("lower", "Lower floor + garden"), ("main", "Main floor"), ("road", "Road level"), ("sec", "Sections")):
        h.append(f"<input type='radio' name='cmp' id='t-{k}'{' checked' if k == 'lower' else ''}><label for='t-{k}'>{lab}</label>")
        p = [f"<div class='pane' id='p-{k}'><div class='pair'>"]
        if k == "sec":
            p.append("<figure><a href='../986_2026-12-06_claude-c14/drawings/sections.png'><img src='../986_2026-12-06_claude-c14/drawings/sections.png' alt='C14 sections' loading='lazy'></a>"
                     "<figcaption><b>C14</b></figcaption></figure>")
            p.append(f"<figure><a href='drawings/sections.png'><img src='drawings/sections.png?v={v}' alt='C15 sections' loading='lazy'></a>"
                     "<figcaption><b>C15</b> · the garden stair down the south side and the porch steps in place of the lawn stair; the wudu room and the pantry under the garage</figcaption></figure>")
        else:
            c13c, c14c = caps[k]
            p.append(f"<figure><a href='compare/c14-{k}.png?v={v}'><img src='compare/c14-{k}.png?v={v}' alt='C14 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C14</b> · changed or removed: {escape(', '.join(c13c) or 'nothing')}</figcaption></figure>")
            p.append(f"<figure><a href='compare/c15-{k}.png?v={v}'><img src='compare/c15-{k}.png?v={v}' alt='C15 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C15</b> · changed or new: {escape(', '.join(c14c) or 'nothing')}</figcaption></figure>")
        p.append("</div></div>")
        panes.append("".join(p))
    h.append("".join(panes) + "</section>")
    return "".join(h)
