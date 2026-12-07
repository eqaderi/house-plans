"""Render C15: plans, sections, the support sheet, the site plan, the 3D model, the checks and index.html.

Rebuild from the repository root:
    .venv/bin/python projects/my-house/design/985_2026-12-07_claude-c15/build.py [--plans-only]
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import checks as C  # noqa: E402
from report_text import OUTDOOR_USE  # noqa: E402
import design as D  # noqa: E402
import engine as E  # noqa: E402
import structure as S  # noqa: E402


def png(svg: Path, width: int = 2200) -> None:
    subprocess.run(["rsvg-convert", "-w", str(width), "-o", str(svg.with_suffix(".png")), str(svg)], check=True)


def claims(opt, gm, ew, els_=(), sw_=()) -> list[tuple]:
    """Numbers written in the notes, recomputed from the geometry: (what, written, measured, tolerance)."""
    L = opt.levels
    tr_ = {t.id: t for lv in L.values() for t in lv.terraces}
    main, lower, road = L["main"], L["lower"], L["road"]
    lw, ld, _ = E.room_dims(main.room("living"))
    gd = next(d for d in road.doors if d.kind == "fire")
    ld_ = next(d for d in road.doors if d.b == "lift-r")
    walk = abs(ld_.u - gd.u) + abs(gd.v - (ld_.v + 0.75))
    boys = lower.room("boys").geom.bounds
    plant = road.room("plant").geom.bounds
    beds = [f.geom.bounds for f in lower.furniture if f.geom.geom_type == "Polygon" and abs(f.geom.area - 1.8) < 0.01]
    gap = min(abs(b[0] - a[2]) for a in beds for b in beds if a != b and abs(a[1] - b[1]) < 0.01 and b[0] > a[2]) if len(beds) > 1 else 0
    return [
        ("living clear width (note: 5.2)", 5.2, lw, 0.05), ("living clear depth (note: 6.5)", 6.5, ld, 0.06),
        ("garage door → lift door walk (note: 4.4 m)", 4.4, round(walk, 2), 0.15),
        ("court stair risers (note: 24 × 15.1 cm)", 24, sum(f.risers for f in D.outdoor_stairs()[1].flights), 0),
        ("garden stair risers (note: 8 + 8)", 16, sum(f.risers for f in D.outdoor_stairs()[2].flights), 0),
        ("garden stair landing length (note: 2.7 m)", 2.7, round(D.GS_B0 - D.GS_A1, 2), 0.01),
        ("lower stair foot pulled out (note: 0.62 m)", 0.62, round(D.indoor_stair()["foot_out"], 2), 0.01),
        ("household store clear m² (note: 6.9)", 6.9, E.room_dims(lower.room("gwalk"))[2], 0.05),
        ("wudu room's door to the front door (note: 2.3 m)", 2.3, round(abs(next(d.v for d in main.doors if {d.a, d.b} == {"hall", "wudu"})
                                                                    - next(d.v for d in main.doors if d.a == "entry" and d.b == "ext")), 2), 0.05),
        ("pantry door west of the kitchen's opening (note: 0.4 m)", 0.4, round(next(d.u for d in main.doors if {d.a, d.b} == {"hall", "kitchen"})
                                                                             - next(d.u for d in main.doors if {d.a, d.b} == {"hall", "pantry"}), 2), 0.01),
        ("alcove under the stair (note: 1.9 m long)", 1.9, round(D.STAIR[3] - D.STAIR_REST - D.STAIR_ALCOVE_N, 2), 0.03),
        ("alcove bench to the balustrade (note: 0.55 m)", 0.55, round(8.0 - D.ALCOVE_BENCH[2], 2), 0.005),
        ("low cupboards under the stair, width (note: 0.83 m)", 0.83, round(D.ALCOVE_CUPBOARDS[2] - D.ALCOVE_CUPBOARDS[0], 2), 0.005),
        ("low cupboards under the stair, depth (note: 2.6 m)", 2.6, round(D.ALCOVE_CUPBOARDS[3] - D.ALCOVE_CUPBOARDS[1], 2), 0.005),
        ("wudu seat's front edge to the tap wall (note: 0.45 m)", 0.45, round(E.clear_geom(main.room("wudu")).bounds[3] - D.WUDU_SEATS[0][3], 2), 0.005),
        ("wudu seat's front edge to the trough (note: 0.10 m)", 0.10, round(D.WUDU_TROUGH_N - D.WUDU_SEATS[0][3], 2), 0.005),
        ("wudu room's door to the guest WC's door (note: 3.5 m)", 3.5, round(math.dist(*[(d.u, d.v) for d in main.doors if "wudu" in (d.a, d.b) or "wc-m" in (d.a, d.b)]), 1), 0.05),
        ("garden stair between its walls, upper flight (note: 1.12 m)", 1.12, C.flight_clear(opt, tr_["gs-f1"], els_, sw_)["min"], 0.005),
        ("garden stair between its walls, lower flight (note: 0.97 m)", 0.97, C.flight_clear(opt, tr_["gs-f2"], els_, sw_)["min"], 0.005),
        ("porch steps between their walls (note: 0.89 m)", 0.89, C.flight_clear(opt, tr_["ps-f1"], els_, sw_)["min"], 0.005),
        ("guest room on the grid m² (note: 16.6)", 16.6, round(lower.room("guest").geom.area, 1), 0.05),
        ("pantry door to kitchen opening across the hall (note: 2.2 m)", 2.2, round(next(d.v for d in main.doors if {d.a, d.b} == {"hall", "kitchen"})
                                                                                 - next(d.v for d in main.doors if {d.a, d.b} == {"hall", "pantry"}), 2), 0.01),
        ("laundry clear m² (note: about 5)", 5.0, E.room_dims(lower.room("laundry"))[2], 0.5),
        ("open ground in front of the children's windows (note: 2.4 m)", 2.4, round(18.42 - (boys[3] + E.EXT_OUT), 2), 0.05),
        ("space between the guest room's beds (note: 1.1 m)", 1.1, round(gap, 2), 0.01),
        ("plant room on the grid (note: 5.0 × 1.7 m)", 5.0 * 1.7, round((plant[2] - plant[0]) * (plant[3] - plant[1]), 2), 0.01),
        ("master balcony starts south of the north wall (note: 1.5 m)", 1.5, round(main.terraces[3].geom.bounds[1] - 1.1, 2), 0.01),
        ("stools at the island (note: 3)", 3, sum(1 for f in main.furniture if f.geom.geom_type == "Polygon" and abs(f.geom.area - math.pi * 0.19 ** 2) < 0.02
                                                 and main.room("kitchen").geom.contains(f.geom.centroid)), 0),
    ]


def main() -> None:
    opt = D.build()
    gm = E.GroundModel(opt)
    els = D.structure()
    swalls = S.site_walls(gm, els)
    gd = C.guards(opt, gm, els, swalls)

    def walked(geom, z_top, derived=False):  # the parts of a wall people walk across at one height: the plans draw them dashed (fix-round audit F-01)
        return C.walked_across(opt, gm, geom, z_top, plinth=derived)

    plan_walls = {key: S.plan_walls(lv, els, swalls, walked) for key, lv in opt.levels.items()}  # what each plan draws; check 4.11d reads it
    # the lawns' labels give the grass between the faces of the garden walls, the number the page and the export use (audit A-04)
    bodies = C.wall_bodies(els, swalls, opt)
    for lv in opt.levels.values():
        for t in lv.terraces:
            if t.kind == "lawn":
                t.grass_m2 = t.geom.difference(bodies).area
                t.note = f"{t.grass_m2:.0f} m² of grass · {t.z:.2f}"
    out = HERE / "drawings"
    out.mkdir(exist_ok=True)
    labels, drawn_plans = {}, {}

    def overlay(lv):
        def f(sheet):
            ids = S.draw_on_plan(sheet, lv, els, swalls, walked)
            for ln in gd["lines"].get(lv.key, []):
                sheet.path(ln, "guard")
            for t in lv.terraces:  # outlets (dots), overflow (ring) and fall (arrow), from the same table the water check reads
                if t.id in D.WATER:
                    fall, outs, ovf, _ = D.WATER[t.id]
                    for o in outs:
                        sheet.path(E.Point(o).buffer(0.12), "drain")
                    sheet.path(E.Point(ovf).buffer(0.12).exterior, "fall")
                    c = t.geom.representative_point()
                    sheet.path(E.LineString([(c.x - fall[0] * 0.6, c.y - fall[1] * 0.6), (c.x + fall[0] * 0.6, c.y + fall[1] * 0.6)]), "fall")
            return ids
        return f

    for key, lv in opt.levels.items():
        svg = out / f"{key}.svg"
        r = E.draw_level(lv, opt, svg, overlay=overlay(lv))
        labels[key] = r["label_collisions"]
        drawn_plans[key] = r["drawn"]
        png(svg)
    ew = E.earthworks(gm)
    drawn_sec = E.draw_sections(opt, gm, out / "sections.svg", els, swalls)
    png(out / "sections.svg", 2250)
    rep = S.support_report(opt, gm, els)
    S.draw_support_sheet(opt, gm, els, rep, out / "supports.svg", (D.GRID_U, D.GRID_V))
    png(out / "supports.svg", 2400)
    import model3d  # noqa: E402

    import inspect  # noqa: E402

    kw = {"guards": gd["lines"]} if "guards" in inspect.signature(model3d.build_model).parameters else {}
    model, drawn_3d = model3d.build_model(opt, gm, els, swalls, **kw)
    # stmt-059: no rail of the 3D model may close a way the plan leaves open. The rails tested are the ones the model draws
    # (model3d.rail_lines), not the plans' guard lines they are laid on (fix-round audit F-11)
    rails_3d = model3d.blocked_joints(opt, model3d.rail_lines(opt, gm, gd["lines"], els))
    # ... and nothing solid of the model may stand on a surface people walk on (the owner saw the main floor's plinth in the lounge's
    # porch, 2026-12-07): read from the model's own triangles
    rails_3d = rails_3d + model["joints"]["standing_on_surfaces"]
    c10_doors = set()  # the doors of the design before this one: C14
    dump = subprocess.run([sys.executable, str(HERE / "prev_dump.py"), "doors"], capture_output=True, text=True, check=True)
    for lvk, a, b in json.loads(dump.stdout):
        c10_doors.add((lvk, frozenset((a, b))))
    prev_items = json.loads(subprocess.run([sys.executable, str(HERE / "prev_dump.py"), "items"], capture_output=True, text=True, check=True).stdout)
    prev_checks = json.loads((HERE.parent / "986_2026-12-06_claude-c14" / "checks.json").read_text())
    prev_walls = [(E.LineString([w["from"], w["to"]]), 0.30) for w in prev_checks["site_walls"]]
    prev = {"items": prev_items, "land": C.land_use_items(prev_items, prev_walls), "ew": prev_checks["earthworks"],
            "gross": sum(C.wkt_area(prev_items[k + "_footprint"]) for k in ("road", "main", "lower")),
            "core": sum(i["area"] for k in ("road", "main", "lower") for i in prev_items[k] if i["id"].startswith(("stair-", "lift-"))),
            "halls": sum(i["area"] for k in ("road", "main", "lower") for i in prev_items[k] if i["kind"] == "hall"),
            "wall_m": sum(math.dist(w["from"], w["to"]) for w in prev_checks["site_walls"] if w["height"] >= 1.0),
            "walks": {w["what"]: w["metres"] for w in prev_checks["walkthroughs"]}, "sun": {k: v[1] for k, v in prev_checks["winter_sun_h"].items()}}
    court = next(t for t in opt.levels["main"].terraces if t.id == "court-w").geom.area
    porch = next(t for t in opt.levels["main"].terraces if t.id == "porch").geom.area
    extras = {"support": rep, "wall_over_wall": S.wall_over_wall(opt, els), "columns_beams": S.columns_and_beams(opt, gm, els),
              "lower_foundations": S.lower_foundations(opt, els), "routes": C.routes(opt, gm),
              "guards": gd, "water": D.WATER, "pans": D.WC_PANS, "taps": D.TAP_ROOMS, "claims": claims(opt, gm, ew, els, swalls), "facades": C.facades(opt, gm),
              "c10_doors": c10_doors, "labels": labels, "court_area": court, "porch_area": porch,
              "prev": prev, "walks": C.walkthroughs(opt, gm), "step_free": C.step_free(opt, gm), "rails_3d": rails_3d, "swalls": swalls,
              "plan_solid": {key: [band for _, band, cls in rows if cls == "rwall"] for key, rows in plan_walls.items()},
              "elements": els, "wall_m": sum(w.geom.length for w in swalls if w.height >= 1.0), "outdoor_use": OUTDOOR_USE}
    report = C.check_option(opt, ew, gm, els, swalls, {"plans": drawn_plans, "sections": drawn_sec, "3d": drawn_3d},
                            D.outdoor_stairs(), extras)
    report["label_collisions"] = labels
    report["wet_windows"] = list(extras["wet_windows"])
    report["earthworks"] = ew
    report["support"] = rep.slabs
    report["wall_over_wall"] = extras["wall_over_wall"]
    report["site_walls"] = [{"id": w.id, "from": [round(c, 2) for c in w.geom.coords[0]], "to": [round(c, 2) for c in w.geom.coords[-1]],
                             "top": w.z_top, "bottom": w.z_bot, "height": round(w.height, 2)} for w in swalls]
    report["elements"] = [{"id": e.id, "kind": e.kind, "z_bot": e.z_bot, "z_top": e.z_top, "t": e.t, "note": e.note} for e in els]
    report["claims"] = [list(c) for c in extras["claims"]]
    report["facades"] = extras["facades"]
    report["guards_m"] = round(gd["total_m"], 1)
    report["land"] = {"this": C.land_use(opt, els, swalls), "prev": prev["land"]}
    report["gross"] = {"this": round(sum(lv.footprint.area for lv in opt.levels.values()), 1), "prev": round(prev["gross"], 1)}
    report["walkthroughs"] = extras["walks"]
    report["prev_cut"] = prev["ew"]["total_cut_m3"]
    report["walls_m"] = {"this": round(extras["wall_m"], 1), "prev": round(prev["wall_m"], 1)}
    report["measures"] = extras.get("measures", {})
    report["winter_sun_h"] = {k: [round(x, 2) for x in v] for k, v in C.winter_sun(opt).items()}
    (HERE / "checks.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    fails = [(c["id"], c["evidence"][:400]) for c in report["rules"] if c["status"] in ("FAIL", "MISS")]
    print(opt.code, "FAIL:", len(fails))
    for f in fails:
        print("  ", f)
    print("labels:", {k: v for k, v in labels.items() if v})
    for r in ew["rows"]:
        print("  ", r["zone"], r["cut_m3"], r["fill_m3"], r["max_cut_m"], r["max_fill_m"])
    print("   total cut", ew["total_cut_m3"], "fill", ew["total_fill_m3"])
    if "--plans-only" in sys.argv:
        return
    from compare import section as compare_section  # noqa: E402
    from report import build  # noqa: E402
    from sitemap import draw_site  # noqa: E402

    draw_site(opt, gm, out / "site.svg")
    png(out / "site.svg")
    cmp_html = compare_section(opt, report, HERE, els)
    build(opt, gm, report, model, HERE, cmp_html, els, swalls)


if __name__ == "__main__":
    main()
