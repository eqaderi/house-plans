"""C13 ↔ C14 comparison (rule 8.5): a table of only what changed, and each floor side by side with the
changed rooms and terraces outlined in orange.

C13 is read with C13's own code in a separate process (c13_dump.py), so the two engines never mix.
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
C11_DIR = HERE.parent / "987_2026-12-05_claude-c13"

# What C13's own files and its review say, for the rows a geometry dump cannot show
C11_FACTS = {
    "Lower stair: its opening onto the hall": "1.20 m, one flight wide, in the hall's north-west corner",
    "Paved path across the upper lawn": "4.2 m², for a wheelchair between the two terraces",
    "South terrace and east balcony": "apart: they touch only at the house's corner",
    "Road-level front door": "on the forecourt's edge, under a canopy",
    "Store on the lower floor (clear)": "5.1 m² under the stair + 2.0 m² behind the laundry + cupboards in the family bathroom",
    "Laundry (clear)": "4.7 m², beside the hall",
    "Lift on the plans": "the shaft with a crossed square",
    "Stair on the plans": "treads and a label “24R”",
    "3D floor views": "beams and columns of the floors above stand in the view; the stair is lines on the floor",
}


def _c13_items() -> dict:
    out = subprocess.run([sys.executable, str(HERE / "c13_dump.py"), "items"], capture_output=True, text=True, check=True).stdout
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
                            ("main", "master", "Master bedroom"), ("main", "hall", "Main family hall"),
                            ("main", "entry", "Entry"), ("main", "wc-m", "Guest WC"), ("main", "balc-e", "East balcony"),
                            ("lower", "gens", "Guest room's ensuite"), ("lower", "gwalk", "Guest room's dressing room"),
                            ("lower", "lav", "Family bathroom"), ("lower", "store-s", "Store behind the laundry"), ("lower", "store-u", "Store under the stair"),
                            ("lower", "stair-l", "Lower stair with its landing"),
                            ("lower", "boys", "Boys"), ("lower", "girls", "Girls"), ("lower", "guest", "Guest room"),
                            ("lower", "lounge", "Garden lounge"), ("lower", "laundry", "Laundry"), ("lower", "hall-l", "Lower family hall"),
                            ("lower", "t-low", "Garden terrace (slab)"), ("lower", "lawn-up", "Upper lawn (drawn)"), ("lower", "path-g", "Paved path on the upper lawn"),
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
    c13 = _c13_items()
    c14 = C.items_of(opt)
    cdir = here / "compare"
    cdir.mkdir(exist_ok=True)
    caps = {}
    for key in LEVEL_KEYS:
        d11, d12 = differing(c13, c14, key)
        svg = cdir / f"c14-{key}.svg"
        drawn = E.draw_level(opt.levels[key], opt, svg, highlight=d12)
        crop = drawn["crop"]  # the house only: the garden did not change
        _crop_svg(svg, crop)
        subprocess.run([sys.executable, str(here / "c13_dump.py"), "render", key, str(cdir / f"c13-{key}.svg"), ",".join(sorted(d11)),
                        ",".join(f"{c:.1f}" for c in crop)], check=True)
        name11 = {i["id"]: i["name"].title() for i in c13[key]}
        name12 = {i["id"]: i["name"].title() for i in c14[key]}
        caps[key] = (sorted({name11[i] for i in d11 if name11.get(i)}), sorted({name12[i] for i in d12 if name12.get(i)}))
    c13_ew = json.loads((C11_DIR / "checks.json").read_text())["earthworks"]
    piles = sum(e.geom.length for e in elements if e.id.startswith("PW-"))
    t = {x.id: x for lv in opt.levels.values() for x in lv.terraces}
    gap = next(c[2] for c in report["claims"] if "grandparents" in c[0])
    low = opt.levels["lower"]
    c13_checks = json.loads((C11_DIR / "checks.json").read_text())
    mouth = next(d.w for d in low.doors if {d.a, d.b} == {"hall-l", "stair-l"})
    extra12 = {
        "Lower stair: its opening onto the hall": f"{mouth:.2f} m on the grid ({mouth - 0.20:.2f} m clear): the landing is the full width of the stair, and the hall reaches west to meet it",
        "Paved path across the upper lawn": "none: grass. Between the two terraces a wheelchair goes indoors, on one level",
        "South terrace and east balcony": "joined: the balcony runs 1.2 m round the south-east corner on one more column, and a 1.2 m walkway crosses the pergola bay to the terrace",
        "Road-level front door": "2 m back from the forecourt, in a covered entrance porch",
        "Store on the lower floor (clear)": f"{E.room_dims(low.room('store-u'))[2]:.1f} m² under the stair + a tall cupboard in the hall + cupboards in the family bathroom",
        "Laundry (clear)": f"{E.room_dims(low.room('laundry'))[2]:.1f} m², in the old store's place, about 1.2 m further west",
        "Lift on the plans": "the car at its real size, 1.10 × 1.40 m, with four people",
        "Stair on the plans": "every tread, which way is up, and the steps' height, from one calculation that the 3D model reads too",
        "3D floor views": "each floor alone, nothing above it in the view; the stair with every step; a view of the stair and lift alone",
    }
    facts11 = dict(C11_FACTS)
    t11 = metrics(c13, c13_ew, facts11)
    t12 = metrics(c14, report["earthworks"], extra12)
    keys = list(t12)
    differ = [k for k in keys if t11.get(k) != t12.get(k)]
    same = [k for k in keys if k not in differ]
    head = "<tr><th></th><th>C13<br><span class='sub'>5 Dec 2026</span></th><th>C14<br><span class='sub'>this design</span></th></tr>"

    def rows(ks, mark):
        return "".join(f"<tr><td>{escape(k)}</td><td class='{'diff' if mark else ''}'>{escape(str(t11.get(k, '—')))}</td>"
                       f"<td class='{'diff' if mark else ''}'>{escape(str(t12.get(k, '—')))}</td></tr>" for k in ks)

    v = int(Path(here / "checks.py").stat().st_mtime)
    h = [f"<style>{CSS}</style><section class='cmp' id='compare'><h2>C13 and C14 side by side</h2>",
         "<p>The table shows <b>only what changed</b> (areas on the grid lines, the one measure both designs share). Below it, the same floor of C13 and C14 "
         "side by side, with every changed room or terrace outlined in orange.</p>",
         f"<table>{head}{rows(differ, True)}</table>",
         f"<details><summary>{len(same)} rows that did not change</summary><table>{head}{rows(same, False)}</table></details>"]
    panes = []
    for k, lab in (("lower", "Lower floor + garden"), ("main", "Main floor"), ("road", "Road level"), ("sec", "Sections")):
        h.append(f"<input type='radio' name='cmp' id='t-{k}'{' checked' if k == 'lower' else ''}><label for='t-{k}'>{lab}</label>")
        p = [f"<div class='pane' id='p-{k}'><div class='pair'>"]
        if k == "sec":
            p.append("<figure><a href='../987_2026-12-05_claude-c13/drawings/sections.png'><img src='../987_2026-12-05_claude-c13/drawings/sections.png' alt='C13 sections' loading='lazy'></a>"
                     "<figcaption><b>C13</b></figcaption></figure>")
            p.append(f"<figure><a href='drawings/sections.png'><img src='drawings/sections.png?v={v}' alt='C14 sections' loading='lazy'></a>"
                     "<figcaption><b>C14</b> · the same, with less ground dug under the garage (the main floor's old WC)</figcaption></figure>")
        else:
            c13c, c14c = caps[k]
            p.append(f"<figure><a href='compare/c13-{k}.png?v={v}'><img src='compare/c13-{k}.png?v={v}' alt='C13 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C13</b> · changed or removed: {escape(', '.join(c13c) or 'nothing')}</figcaption></figure>")
            p.append(f"<figure><a href='compare/c14-{k}.png?v={v}'><img src='compare/c14-{k}.png?v={v}' alt='C14 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C14</b> · changed or new: {escape(', '.join(c14c) or 'nothing')}</figcaption></figure>")
        p.append("</div></div>")
        panes.append("".join(p))
    h.append("".join(panes) + "</section>")
    return "".join(h)
