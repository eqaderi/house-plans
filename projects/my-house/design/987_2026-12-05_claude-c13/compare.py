"""C12 ↔ C13 comparison (rule 8.5): a table of only what changed, and each floor side by side with the
changed rooms and terraces outlined in orange.

C12 is read with C12's own code in a separate process (c12_dump.py), so the two engines never mix.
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
C11_DIR = HERE.parent / "988_2026-12-05_claude-c12"

# What C12's own files and its review say, for the rows a geometry dump cannot show
C11_FACTS = {
    "Rooms with a toilet, a shower or a basin that have a window to the outside": "2 of 10: the road-level WC + shower and the master ensuite",
    "Main-floor WC, shower and wudu": "three rooms and a lobby with a basin in the wet cluster under the garage, no window",
    "Pantry": "walk-in, 4.4 m² clear, under the garage",
    "Road-level WC + shower": "on the south front, with a window",
    "Lower family bathroom": "basins, WC and shower in three rooms against the earth on the west side, no window",
    "Stair": "no window; a wall between the two flights",
    "Kitchen to dining opening": "in the middle of the wall",
    "Grandparents' ensuite": "against the earth on the north side, no window",
    "Water tanks": "in the lower store beside the laundry, on the wall of the boys' room",
    "Store on the lower floor (clear)": "5.1 m² under the stair + 6.0 m² that also held the tanks",
    "Workbench in the garage": "4.1 m",
    "Front door": "could still move to the entry's south wall (C12's decision 6)",
    "Grandparents' beds": "1.15 m apart",
    "Winter morning sun, north bedrooms' east glass (21 Dec, flat horizon)": None,
}


def _c12_items() -> dict:
    out = subprocess.run([sys.executable, str(HERE / "c12_dump.py"), "items"], capture_output=True, text=True, check=True).stdout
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
                            ("main", "entry", "Entry"), ("main", "wc-m", "Main-floor WC"), ("main", "sh-m", "Main-floor shower room"), ("main", "wudu", "Wudu"), ("main", "wlob", "Wudu lobby"), ("road", "wc-r", "Road-level WC + shower"),
                            ("lower", "gens", "Grandparents' ensuite"), ("lower", "gwalk", "Grandparents' dressing room / walk-in"),
                            ("lower", "lav", "Family bathroom (C12: basins only)"), ("lower", "sh-l", "Family shower"), ("lower", "wc-l", "Family WC"),
                            ("lower", "store-s", "Store"),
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
    c12 = _c12_items()
    c13 = C.items_of(opt)
    cdir = here / "compare"
    cdir.mkdir(exist_ok=True)
    caps = {}
    for key in LEVEL_KEYS:
        d11, d12 = differing(c12, c13, key)
        svg = cdir / f"c13-{key}.svg"
        drawn = E.draw_level(opt.levels[key], opt, svg, highlight=d12)
        crop = drawn["crop"]  # the house only: the garden did not change
        _crop_svg(svg, crop)
        subprocess.run([sys.executable, str(here / "c12_dump.py"), "render", key, str(cdir / f"c12-{key}.svg"), ",".join(sorted(d11)),
                        ",".join(f"{c:.1f}" for c in crop)], check=True)
        name11 = {i["id"]: i["name"].title() for i in c12[key]}
        name12 = {i["id"]: i["name"].title() for i in c13[key]}
        caps[key] = (sorted({name11[i] for i in d11 if name11.get(i)}), sorted({name12[i] for i in d12 if name12.get(i)}))
    c12_ew = json.loads((C11_DIR / "checks.json").read_text())["earthworks"]
    piles = sum(e.geom.length for e in elements if e.id.startswith("PW-"))
    t = {x.id: x for lv in opt.levels.values() for x in lv.terraces}
    gap = next(c[2] for c in report["claims"] if "grandparents" in c[0])
    low = opt.levels["lower"]
    c12_checks = json.loads((C11_DIR / "checks.json").read_text())
    extra12 = {
        "Rooms with a toilet, a shower or a basin that have a window to the outside": f"{report['wet_windows'][0]} of {report['wet_windows'][1]} (measured, check 6.9); the laundry has a tap and no window (your choice, stmt-041)",
        "Main-floor WC, shower and wudu": "WC at the front door, with a 0.8 m window to the arrival court; no second shower and no wudu room (stmt-040, stmt-043): a low tap for wudu at the shower bench of two bathrooms",
        "Pantry": "none (stmt-043): 3.55 m of tall larder cupboards in the kitchen and the hall",
        "Road-level WC + shower": "none (stmt-043): a small flat roof and a south window for the entrance hall",
        "Lower family bathroom": "one room in the south-west corner, 1.9 m wide, with two high windows above the court stair (sills 1.9 m and 2.2 m)",
        "Stair": "two windows in the north wall and one to the east at road level; no wall between the main floor's flights; a chandelier over the upper half-landing",
        "Kitchen to dining opening": "at the south wall",
        "Grandparents' ensuite": "on their east wall: a 0.65 m window to their own terrace, sill 1.6 m",
        "Water tanks": "none on the lower floor; the place for one tank and its pump is in the garage, beside the rising main (rule 6.10)",
        "Store on the lower floor (clear)": f"5.1 m² under the stair + {E.room_dims(low.room('store-s'))[2]:.1f} m² behind the laundry + cupboards in the family bathroom",
        "Workbench in the garage": "2.4 m; the tank's place takes the rest",
        "Front door": "stays in the porch: the guest WC stands on the entry's south wall",
        "Grandparents' beds": f"{gap:.2f} m apart",
        "Winter morning sun, north bedrooms' east glass (21 Dec, flat horizon)": "; ".join(f"{k} {v[1]:.1f} h" for k, v in report["winter_sun_h"].items()),
    }
    facts11 = dict(C11_FACTS)
    facts11["Winter morning sun, north bedrooms' east glass (21 Dec, flat horizon)"] = "; ".join(f"{k} {v[1]:.1f} h" for k, v in c12_checks["winter_sun_h"].items())
    t11 = metrics(c12, c12_ew, facts11)
    t12 = metrics(c13, report["earthworks"], extra12)
    keys = list(t12)
    differ = [k for k in keys if t11.get(k) != t12.get(k)]
    same = [k for k in keys if k not in differ]
    head = "<tr><th></th><th>C12<br><span class='sub'>5 Dec 2026, before your rule</span></th><th>C13<br><span class='sub'>this design</span></th></tr>"

    def rows(ks, mark):
        return "".join(f"<tr><td>{escape(k)}</td><td class='{'diff' if mark else ''}'>{escape(str(t11.get(k, '—')))}</td>"
                       f"<td class='{'diff' if mark else ''}'>{escape(str(t12.get(k, '—')))}</td></tr>" for k in ks)

    v = int(Path(here / "checks.py").stat().st_mtime)
    h = [f"<style>{CSS}</style><section class='cmp' id='compare'><h2>C12 and C13 side by side</h2>",
         "<p>The table shows <b>only what changed</b> (areas on the grid lines, the one measure both designs share). Below it, the same floor of C12 and C13 "
         "side by side, with every changed room or terrace outlined in orange.</p>",
         f"<table>{head}{rows(differ, True)}</table>",
         f"<details><summary>{len(same)} rows that did not change</summary><table>{head}{rows(same, False)}</table></details>"]
    panes = []
    for k, lab in (("lower", "Lower floor + garden"), ("main", "Main floor"), ("road", "Road level"), ("sec", "Sections")):
        h.append(f"<input type='radio' name='cmp' id='t-{k}'{' checked' if k == 'lower' else ''}><label for='t-{k}'>{lab}</label>")
        p = [f"<div class='pane' id='p-{k}'><div class='pair'>"]
        if k == "sec":
            p.append("<figure><a href='../988_2026-12-05_claude-c12/drawings/sections.png'><img src='../988_2026-12-05_claude-c12/drawings/sections.png' alt='C12 sections' loading='lazy'></a>"
                     "<figcaption><b>C12</b></figcaption></figure>")
            p.append(f"<figure><a href='drawings/sections.png'><img src='drawings/sections.png?v={v}' alt='C13 sections' loading='lazy'></a>"
                     "<figcaption><b>C13</b> · the same, with less ground dug under the garage (the main floor's old WC)</figcaption></figure>")
        else:
            c12c, c13c = caps[k]
            p.append(f"<figure><a href='compare/c12-{k}.png?v={v}'><img src='compare/c12-{k}.png?v={v}' alt='C12 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C12</b> · changed or removed: {escape(', '.join(c12c) or 'nothing')}</figcaption></figure>")
            p.append(f"<figure><a href='compare/c13-{k}.png?v={v}'><img src='compare/c13-{k}.png?v={v}' alt='C13 {LEVEL_NAMES[k]}' loading='lazy'></a>"
                     f"<figcaption><b>C13</b> · changed or new: {escape(', '.join(c13c) or 'nothing')}</figcaption></figure>")
        p.append("</div></div>")
        panes.append("".join(p))
    h.append("".join(panes) + "</section>")
    return "".join(h)
