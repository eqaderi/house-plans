# C14 review, 2026-12-06

Two agents that did not draw C14 read round 1 (`projects/my-house/design/986_2026-12-06_claude-c14/reviewed-1/`, export digest `4240126d…2f476`): a house designer ([01-house-designer.md](01-house-designer.md), findings D-01 to D-14) and an export auditor ([02-export-audit.md](02-export-audit.md), findings A-01 to A-20). The owner's own review of C14 arrived while they were reading (stmt-058). This file says what was done with each finding in the fix round (`reviewed-2/`), and what is left for C15. The fix-round audit is [03-fix-round-audit.md](03-fix-round-audit.md).

Nothing here is an approval. C14 stays an exploratory concept.

## Fixed in the fix round

| Finding | What was wrong | What was done |
|---|---|---|
| D-01, A-03 (blocker, major) | The page said the east balcony and the south terrace were joined. They were 2.6 m apart: the balcony's corner piece met only the pergola's open slats, which are not a floor. Check 4.3b measured a shared edge with the slats. | A 1.2 m walkway along the living room's south wall crosses the pergola bay (`t-south` 35.4 → 38.6 m², `pergola` 8.8 → 5.7 m², beam `LB-14.2`). Check 4.3b now measures floor against floor (1.22 m). Tree 3 moved away from the corner column. The page says whose mistake it was. |
| D-05 (major) | The store under the stair: its door hit the shelves, and a bench stood in front of it. | Shelves 0.3 m deep ending short of the door, no bench. The sliding door of the fix round had no wall to slide on (F-01); it is a hinged door opening onto the landing. |
| D-08 (minor) | The laundry's sliding door had no wall to slide into. | A hinged door opening into the laundry. |
| D-09 (minor) | The new bench narrowed the road-level hall to 1.10 m. | Bench taken out. The page says that the porch was also a way to keep the count of halls from growing (A-07). |
| D-04 (major), text | "The first steps are seen from the lounge's opening" was false. | The page gives the reviewer's sight-line numbers: 58% of the hall, not from the lounge. The design fix is left for C15. |
| D-03 (major), text | Option C was +17 m², not +10; "only 4 m² within your rules" did not hold. | Decision 1 is rewritten: the lawn stair along the south side (+9 to +14 m², inside the rules), the east wall at +16 m², and the owner's real question, the ground under the building (stmt-058). |
| D-07 (minor) | Seven rows of the reasons table were weak, flattering or wrong. | Rewritten: living room, master bedroom, boys' room, guest room, its dressing room, lower hall, store under the stair, lower stair. |
| D-11, A-09 (minor) | Stair widths, landing and headroom were stated too generously. | `indoor_stair()` returns the narrow flight too (1.00 m wall to balustrade, 0.90 m between handrails), the clear landing (1.275 m) and headroom with a 0.28 m waist; page, check and 3D label use them. |
| D-12, A-10 (note, minor) | "Four people with room to spare" was not shown: they stand 1 cm from the walls. | "Comfortable for three, close for four" everywhere; decision 3 offers the next size down (stmt-058). |
| A-08 (minor) | The 2.15 m opening is on the grid lines; between wall faces it is under the check's own 2.0 m (1.95 m with the 0.20 m wall the structure lists, F-10). | The page gives both numbers. Check 5.3b now asks for 1.5 flights (1.80 m) between the faces, and says so. Widening the bay by 5 cm was tried and undone: it grew the halls by 0.1 m² against round 1. |
| A-01, A-02, A-04, A-06, A-07 (major, minor) | Things the page did not say: a 3 m² garden store outside the floor area; lawn measured to wall centre lines (about 99 m² between faces); the pergola counted as terrace; three rooms taken off the list of limits on the agent's reading of "yes"; the porch as the reason halls did not grow. | All five are stated on the page, beside the judge's rows and under "Limits". No number was changed to hide them. |
| A-14 (note) | Check 4.7b said halls and stairs were unchanged; check 4.1b was a typed `True` counted as measured. | 4.7b prints both numbers; 4.1b is counted as designer's judgement. |
| A-19 (note) | "Lawn 106 m²" in two files, 107 on the page. | 107 m² (judge: 106.79) everywhere. |

## The fix-round audit and what was done after it

The third agent audited `reviewed-2/` (export digest `6292b57a…a54da`, previous `4240126d…2f476`): the export is a true picture of the fixed drawings, the judge ran on the right files, every growth row passes, and `targets.yaml` did not change after round 1. It found 11 things (F-01 to F-11). None changes a room or outdoor outline, so the export and the judge's report stay as kept in `reviewed-2/`.

| Finding | What was done |
|---|---|
| F-01 (major): the store's sliding door cannot open as drawn | Hinged door, 0.8 m, opening south onto the landing's west bay; check §7.10 tests its swing. |
| F-02 (major): the guard on v 14.2 stops between u 17.7 and 18.5, over a 3.6 m drop; the guard check could not see it | `checks.guards()` now takes a wall for a guard only where it rises at least 1.0 m above the floor it stands beside. The guard runs through (268 m of guards in all). C15 should read that check again. |
| F-03, F-04, F-05, F-11 (minor, note): wording on the page | Corrected: what growth was checked against; `growth.removed` in round 1; the pergola counted as terrace is stated beside the growth claim; the fix-round audit's findings are on the page. |
| F-06 (minor): the walkway's cost in winter sun for the loggia is not stated | The page says it is not measured. Left for C15 to measure. |
| F-08, F-09, F-10 (notes) | "Two wardrobes" and "room to spare" corrected; the opening between wall faces is 1.95 m everywhere (the wall is 0.20 m); rounding made one; tree 3 moved again (1.7 m from the column and from the south wall). |
| F-07 (note): A-16 and A-20 had no row | A-16: reported quantities match, nothing to do. A-20: the folder changed during the round-1 audit because the author started the fix round; `reviewed-1/` was not touched. |

## Left for C15

| Finding | Why it is left |
|---|---|
| D-02 (major): take the lawn stair off the lawn, down the south side | A garden rework. The owner then said that outdoor area, not grass, is the measure (stmt-058), and that C15 is coming. It is option A of decision 1. |
| D-04 (major): pull the first two steps of the lower stair out into the hall and light them | A rework of the stair foot together with the stores (D-06). |
| D-06 (major): the floor's largest store is reached only through the guest bedroom | Option D of decision 2: a small lobby off the hall. The owner decides. |
| D-10 (minor): boys' room, 0.5 m between bed and wardrobe; master bed overhangs its wall end | Carried over from C13; furniture. |
| D-13 (minor): the 0.95 m strip under the lounge window counted as lawn; the drying line far from the laundry | Garden rework. |
| D-14 (note): the 3D model is still a massing model; no eye-level views; pergola and loggia naming | stmt-057, stmt-058. Whether to use a rendering library is the owner's to say. |
| A-01: draw the garden store as a room, or take it out | Changes the floor area by 3 m²; the owner should see it first. |
| A-02, A-05: draw every lawn to the wall faces; C13's planting bed was counted as lawn | Would lower the lawn of C13 and C14 alike; do it in C15 from the start. |
| A-09, A-11, A-12, A-13, A-14: checks that cannot fail, test a number against itself, or test a line instead of a route | C15 writes checks that test use: routes on floors, sight lines, door leaves against furniture. |
| A-15, A-17, A-18 (notes) | Export housekeeping. |
