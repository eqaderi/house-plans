"""C11 ↔ C12 comparison (rule 8.5): a table of only what changed, and each floor side by side with the
changed rooms and terraces outlined in orange.

C11 is read with C11's own code in a separate process (c11_dump.py), so the two engines never mix.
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
C11_DIR = HERE.parent / "989_2026-11-22_claude-c11"

# What C11's own files and its review say, for the rows a geometry dump cannot show
C11_FACTS = {
    "Under the garage": "a 17 m² water-tank room and an 11 m² bulk store, dug 2–4 m into the hill to carry the garage",
    "Water tanks": "in the room dug under the garage",
    "Pile wall on the north boundary": "16.0 m, in five runs",
    "Garden levels": "a 30 m² slab terrace at 1669.98, then 16 steps down to one lawn at 1667.60 and a tree bank",
    "Winter morning sun, north bedrooms' east glass (21 Dec, flat horizon)": "about 3.4 h",
    "Garden and site walls of 1 m or more": None,
    "Grass without a step from the lower floor": "none: the lawn is 2.4 m below the lounge",
    "East balcony": "1.60 m deep along the whole east front, 19 m²",
    "Master balcony": "1.60 m deep",
    "Drying place": "on the road-level roof terrace, two floors above the laundry",
    "Grandparents' beds": "1.75 m apart",
}


def _c11_items() -> dict:
    out = subprocess.run([sys.executable, str(HERE / "c11_dump.py"), "items"], capture_output=True, text=True, check=True).stdout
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
    land = C.land_use_items(items)
    rows["Lawn on real ground, open to the sky"] = ", ".join(f"{k} {v:.0f}" for k, v in land["lawns"].items()) + f" = {land['lawn']:.0f} m²"
    rows["Tree bank (sloping)"] = f"{land['bank']:.0f} m²"
    rows["Floors (grid): road / main / lower"] = " / ".join(f"{fps[k].area:.0f}" for k in LEVEL_KEYS) + f" = {sum(f.area for f in fps.values()):.0f} m²"
    rows["Ground under the building"] = f"{land['cover']:.0f} m² ({100 * land['cover'] / E.PARCEL.area:.0f}% of the field)"
    rows["Building plus all paving, slabs and stairs"] = f"{land['hard']:.0f} m² ({100 * land['hard'] / E.PARCEL.area:.0f}%)"
    for key, rid, label in (("main", "kitchen", "Kitchen"), ("main", "dining", "Dining"), ("main", "living", "Living"),
                            ("main", "master", "Master bedroom"), ("main", "pantry", "Pantry"), ("main", "hall", "Main family hall"),
                            ("main", "tanks", "Water-tank room"), ("main", "bulk", "Bulk store"),
                            ("lower", "boys", "Boys"), ("lower", "girls", "Girls"), ("lower", "guest", "Grandparents"),
                            ("lower", "lounge", "Garden lounge"), ("lower", "laundry", "Laundry"), ("lower", "hall-l", "Lower family hall"),
                            ("lower", "t-low", "Garden terrace (slab)"),
                            ("road", "garage", "Garage"), ("road", "office", "Quiet office")):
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
    c11 = _c11_items()
    c12 = C.items_of(opt)
    cdir = here / "compare"
    cdir.mkdir(exist_ok=True)
    caps = {}
    for key in LEVEL_KEYS:
        d11, d12 = differing(c11, c12, key)
        svg = cdir / f"c12-{key}.svg"
        drawn = E.draw_level(opt.levels[key], opt, svg, highlight=d12)
        crop = drawn["crop_garden"] if key == "lower" else drawn["crop"]  # the garden is what changed most: show all of it
        _crop_svg(svg, crop)
        subprocess.run([sys.executable, str(here / "c11_dump.py"), "render", key, str(cdir / f"c11-{key}.svg"), ",".join(sorted(d11)),
                        ",".join(f"{c:.1f}" for c in crop)], check=True)
        name11 = {i["id"]: i["name"].title() for i in c11[key]}
        name12 = {i["id"]: i["name"].title() for i in c12[key]}
        caps[key] = (sorted({name11[i] for i in d11 if name11.get(i)}), sorted({name12[i] for i in d12 if name12.get(i)}))
    c11_ew = json.loads((C11_DIR / "checks.json").read_text())["earthworks"]
    piles = sum(e.geom.length for e in elements if e.id.startswith("PW-"))
    t = {x.id: x for lv in opt.levels.values() for x in lv.terraces}
    gap = next(c[2] for c in report["claims"] if "grandparents" in c[0])
    extra12 = {
        "Under the garage": "nothing is dug: the garage slab spans between foundation walls over the hill; 0 m² of rooms",
        "Water tanks": "in the lower-floor store beside the laundry, on the ground",
        "Pile wall on the north boundary": f"{piles:.1f} m, in two runs and a short return",
        "Garden levels": f"a {t['t-low'].geom.area:.0f} m² terrace and a {t['lawn-up'].geom.area:.0f} m² upper lawn at 1669.98, then 16 steps down to the main lawn at 1667.60, "
                         "which runs to an east garden wall",
        "Grass without a step from the lower floor": f"the upper lawn, {t['lawn-up'].geom.area:.0f} m², from the lounge and from the grandparents' own door",
        "East balcony": "2.15 m deep, in front of the living room's door only, 10 m²",
        "Master balcony": "2.10 m deep, in the north-east recess",
        "Drying place": "on the upper lawn, on the laundry's own floor",
        "Grandparents' beds": f"{gap:.2f} m apart",
        "Winter morning sun, north bedrooms' east glass (21 Dec, flat horizon)": "; ".join(f"{k} {v[1]:.1f} h" for k, v in report["winter_sun_h"].items()),
        "Garden and site walls of 1 m or more": f"{report['walls_m']['c12']:.0f} m, up to {max(w['height'] for w in report['site_walls']):.1f} m high",
    }
    facts11 = dict(C11_FACTS)
    facts11["Garden and site walls of 1 m or more"] = f"{report['walls_m']['c11']:.0f} m"
    t11 = metrics(c11, c11_ew, facts11)
    t12 = metrics(c12, report["earthworks"], extra12)
    keys = list(t12)
    differ = [k for k in keys if t11.get(k) != t12.get(k)]
    same = [k for k in keys if k not in differ]
    head = "<tr><th></th><th>C11<br><span class='sub'>22 Nov 2026</span></th><th>C12<br><span class='sub'>this design</span></th></tr>"

    def rows(ks, mark):
        return "".join(f"<tr><td>{escape(k)}</td><td class='{'diff' if mark else ''}'>{escape(str(t11.get(k, '—')))}</td>"
                       f"<td class='{'diff' if mark else ''}'>{escape(str(t12.get(k, '—')))}</td></tr>" for k in ks)

    v = int(Path(here / "checks.py").stat().st_mtime)
    h = [f"<style>{CSS}</style><section class='cmp' id='compare'><h2>C11 and C12 side by side</h2>",
         "<p>The table shows <b>only what changed</b> (areas on the grid lines, the one measure both designs share). Below it, the same floor of C11 and C12 "
         "side by side, with every changed room or terrace outlined in orange.</p>",
         f"<table>{head}{rows(differ, True)}</table>",
         f"<details><summary>{len(same)} rows that did not change</summary><table>{head}{rows(same, False)}</table></details>"]
    panes = []
    for k, lab in (("lower", "Lower floor + garden"), ("main", "Main floor"), ("road", "Road level"), ("sec", "Sections")):
        h.append(f"<input type='radio' name='cmp' id='t-{k}'{' checked' if k == 'lower' else ''}><label for='t-{k}'>{lab}</label>")
        p = [f"<div class='pane' id='p-{k}'><div class='pair'>"]
        if k == "sec":
            p.append("<figure><a href='../989_2026-11-22_claude-c11/drawings/sections.png'><img src='../989_2026-11-22_claude-c11/drawings/sections.png' alt='C11 sections' loading='lazy'></a>"
                     "<figcaption><b>C11</b> · a room dug under the whole garage; a slab terrace and a bank in the garden</figcaption></figure>")
            p.append(f"<figure><a href='drawings/sections.png'><img src='drawings/sections.png?v={v}' alt='C12 sections' loading='lazy'></a>"
                     "<figcaption><b>C12</b> · the hill left under the garage's west half; two lawns held by garden walls</figcaption></figure>")
        else:
            c11c, c12c = caps[k]
            p.append(f"<figure><a href='compare/c11-{k}.png?v={v}'><img src='compare/c11-{k}.png?v={v}' alt='C11 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C11</b> · changed or removed: {escape(', '.join(c11c) or 'nothing')}</figcaption></figure>")
            p.append(f"<figure><a href='compare/c12-{k}.png?v={v}'><img src='compare/c12-{k}.png?v={v}' alt='C12 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C12</b> · changed or new: {escape(', '.join(c12c) or 'nothing')}</figcaption></figure>")
        p.append("</div></div>")
        panes.append("".join(p))
    h.append("".join(panes) + "</section>")
    return "".join(h)
