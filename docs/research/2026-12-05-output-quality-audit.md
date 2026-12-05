# Output-quality audit: why the plans keep having illogical problems, and what to build

Written 2026-12-05. Start here for a session about improving the app. Nothing below depends on an earlier conversation.

## The owner's request

The owner asked, on 2026-12-05, in their own words:

> "I also asked you how can we make this app much better, much smarter to significantly increase the quality of the outputs it generates and not have stupic logicall or engineering issues or any type of other issue for that matter"

A read-only audit agent then studied the repository. Its report is in sections 1–4, kept as written (paths made relative). Section 5 adds what the same day's design session (C12) showed. Section 6 is a prompt to start the work.

Nothing here is decided. No stage is opened in `docs/PROJECT_TRACKER.md` yet: opening one follows the tracker protocol ("Next stage").

**Most important finding.** The tested app does not design this house, and the code that designs this house is not tested. The generator in `src/house_ai` fails on the real project. So each recent design (C08–C12) is typed by hand by an agent in a throwaway folder, and the same agent then writes the checks that "prove" it is good.

## 1. Diagnosis

"Verified" means the audit agent ran or read it on 2026-12-05. "Inferred" means it is the agent's reading.

1. **The generator cannot design this house (verified).** The agent ran the preview on `my-house` (`plan generate --exploratory`, stores nothing).
   - 5 of 6 strategies return "CP-SAT found no layout", with no reason given.
   - The sixth has 3 hard and 68 soft problems: 29% circulation, and a floor up to 6.06 m above the ground with support "unresolved".
   - Its basic layout is rooms on both sides of a corridor (ADR 0013, decision 2). Owner rule 2.2 forbids exactly that.
   - It has no notion of south or view (`src/house_ai/evaluation/explain.py:124`), so "kitchen opens onto a south terrace" cannot be asked.
   - The tracker still says the pipeline is "verified ready to design the real house" (`docs/PROJECT_TRACKER.md:4282`). That was graded on a synthetic site (lines 2319–2322).

2. **Hand designs live outside the product (verified).**
   - C11's `design.py` has typed coordinates on 433 of its 706 lines, in its own data classes.
   - It is not the canonical `HouseModel`, so none of the product's route, furniture or hillside checkers ran on it.
   - About 4,100 lines of engine and checks are copied into each folder.
   - The design folders hold about 28,500 lines of Python and no tests. No skill describes this way of working.

3. **The designer marks its own exam (verified).**
   - C10: 40 pass, 0 fail. Reviewers then found 349 problems.
   - C11: 59 pass, 0 fail. Reviewers then found 118 new distinct problems, 17 of them blockers.
   - The guard check could not fail, and the support check counted glass as wall (C11 `CONSOLIDATED.md` §2, §8).
   - Rule 2.6 passes if a door merely exists (C11 `checks.py:167`).
   - Nine rules are typed `True` by the author, including cozy corner, "standard sizes" and south/east use (C11 `checks.py:176, 599–623`).
   - The garden check measured a zone, not grass (C11 `checks.py:182`).

4. **Two requirement lists contradict each other, and the machine-readable one is stale (verified).**
   - `projects/my-house/design/space_program.yaml` (21 Oct, brief v32; the brief is now v42): kitchen 23 m², garage 36, children's rooms 11 each, 225.5 m² indoors.
   - Owner rules: kitchen 15–17, garage 55–60, children's rooms 4.3 × 4.8 m (20.6).
   - The recent owner statements shown by `statement list` (stmt-014 to stmt-031) are filed as not formal, most with "no slot change".
   - So no design can be compared with a program. C11 has bedrooms 101 m² (program 48), stores and plant 70 (program 9), and halls, stairs and lift 136 (27%; the program's circulation factor is 0.2).

5. **Nothing guards size, and reviews only add.**
   - After the 27-reviewer round, floor area went from 459 to 510 m² (verified from both `checks.json`).
   - Per the review file: lawn 74 → 57 m², digging +74%, retaining walls 130 → 158 m. Only 24% of findings were fully fixed and 8 got worse.
   - The consolidation recommended keeping the 57 m² lawn. The owner's next complaint was "too big … small garden" (stmt-030).

6. **Rule conflicts are found by drawing, not by arithmetic (numbers verified, cause inferred).**
   - The owner's own designs A, B and C are 424–496 m² with a 61 m² soft garden (`projects/my-house/design/999_2026-10-17_user-designed/redesign-0109-r5/geometry.json`).
   - Rule 6.7 says to base the house on them. Rule 4.7 asks for about 150 m² of garden. Both cannot hold.
   - Nothing computed this before C08–C11 were drawn. C11 ended at 510 m² with a 61 m² lawn.

7. **The most repeated complaints have no measurement (inferred).** "Robotic", "cozy" and "logical" are judged by the author. Reviewers measured that C11's sofa looks 15 m down the hall while the check said pass.

## 2. Recommendations, ranked by quality gained per effort

Effort: S is one session, M is one stage, L is several stages.

1. **One typed targets file and a budget gate (S–M).**
   - Build `projects/my-house/design/targets.yaml`, with its schema in `house_ai.domain`.
   - Per room: min, target and max area, min width, floor, must-connect, must-face.
   - Per site: max floor area, min planted garden, max digging, east limit.
   - Each line cites its `stmt` and stays an inference until the owner confirms. Rebuild the stale program from it.
   - Any room not on the list needs an owner statement.
   - Prevents: too big (C08, C11), bloated rooms, rooms added by reviewers.
   - Proof: C08 and C11 FAIL on size and garden.

2. **Feasibility sheet before drawing (S).**
   - A calculator: area needed per floor (targets, core on three floors, walls) against the land inside the setbacks and the east limit, giving the garden left over.
   - It lists rules that cannot all hold, as choices for the owner.
   - Prevents: cause 6.
   - Proof: it reproduces the 6.7 against 4.7 conflict and the C12 decision (about 430 m², lawn 110–120 m²) from numbers alone.

3. **Move the engine, ground model, support analysis and checks into `src/house_ai/study/`, with tests (M).**
   - A study folder keeps only `design.py`.
   - Check status is pass, FAIL, owner-question or not-checked. The author can no longer type "True".
   - Every check has a small synthetic "bad twin" in `tests/` that must fail. Real house data may not go into tests.
   - Prevents: causes 2 and 3.
   - Proof: C11 rebuilt from the library gives an identical `checks.json`, and every check has a failing twin.

4. **Replay every past rejection (S, after 3).**
   - Run `house-ai study check <folder>` on the stored C08–C11. Each must fail for the reason the owner rejected it.
   - Add one synthetic twin per row of the "Rejected designs" table.
   - Proof: a table of rejection → check → FAIL, with no gaps.

5. **Walk-through checks with a body (M).**
   - Use the owner's 20 daily-life scenarios (`projects/my-house/design/999_2026-10-17_user-designed/redesign-0109-r5/three-day-household-review.json`: groceries, night toilet, wudu, laundry, guests).
   - Move a 0.8 m wide person along each route, past furniture, columns and risers. Report metres, doors, stairs and rooms crossed.
   - The product already has a route engine (`src/house_ai/evaluation/routes.py`).
   - Proof: on C11 as reviewed, these fail: the blocked shower, the column in the WC door, the riser in the ensuite doors, the store behind the tanks, the garden walk that does not connect.

6. **Numbers for "logical architecture" (S–M).**
   - Sightlines (sofa → hall, entry → WC), hall length and door count, circulation share, size band and proportion per room type, share of the south and east façade used by day rooms.
   - Proof: C11 flags its 10.6 m hall with 7 doors, 7.4 m of south façade used by WC, plant and store, and a master suite larger than the living room.

7. **New review procedure as a skill, `design-study` (S).**
   - Deterministic checks run first.
   - Then about 6 reviewers, not 28: daily life, architecture, ground and structure logic, owner's words, check auditor, and an editor whose only job is to remove.
   - A fix round may not raise floor area, paved share, digging or wall length without the owner's OK.
   - Proof: the C10 → C11 round would have been stopped.

8. **Generator: templates, not corridor bars (L, only after 1–5).**
   - Turn the owner's A, B, C and C11 into parametric templates (core, stacking, room graph). The solver only sizes rooms inside the targets.
   - It names the rule that makes a strategy impossible.
   - Proof: the preview on `my-house` gives at least 3 options with 0 hard violations that pass the study checks. Today it gives none.

9. **Build-difficulty signals with every option (S, after 3).** Digging in m³, retaining wall length × height, suspended slab area, number of founding levels.

## 3. What not to do

- **Another 28-reviewer round.** It found 349 things, fully fixed 24%, grew the house 11%, and missed the owner's main complaint.
- **More engineering detail now (pile depths, loads).** Heights come from 27 survey points and there is no soil data. Those numbers are assumptions, and they drive growth. Confirming the site (H1) helps more.
- **Tuning the present solver's weights.** Its corridor layout is what rule 2.2 bans.
- **More checks inside each study's own `checks.py`.** C10 had 51 and C11 has 70. Still 17 blockers.

## 4. Suggested first stage

**Stage S13 — Owner-rules checker and area budget.** The tracker already names an "owner-rules checker stage" in §K (ISS-52 to ISS-61) but does not define it.

| Field | Value |
|---|---|
| Kind | implementation |
| Branch | `stage/S13-owner-rules-checker` |
| Depends on | S12 |
| Objective | A hand-made design is checked by shared, tested code against the owner's confirmed targets. A design that is too big, or that breaks a past rejection reason, cannot be presented. |
| Scope | In: recommendations 1, 3 and 4, a first version of 2, and the `design-study` skill text. Out: solver changes, new designs, reviewer rounds. |
| Tasks | S13-01 targets schema and the `my-house` targets as inferences for the owner to confirm · S13-02 `house_ai/study/` library moved from C11, behaviour unchanged · S13-03 budget and size report (floor area, built-and-paved share, planted ground, flat lawn, circulation share, each room against its target) · S13-04 four statuses, and a failing synthetic twin per check · S13-05 `study check` replay on C08–C11 · S13-06 skill and contract §9b |
| Acceptance | C11 rebuilt from the library gives a byte-identical `checks.json`. Every check fails on its twin. C08 and C11 FAIL size and garden. C11 as reviewed FAILS guards, route continuity and support-on-glass. No check is an author-typed pass. |
| Tests | `tests/test_study_*.py`, synthetic data only; the full suite and the five contract commands |
| Demonstration | Replay table of rejection → check → result. Feasibility sheet for the current targets. |
| Review requirements | The reviewer breaks each check's behaviour and sees its test fail, then re-runs the replay. |

## 5. What the C12 session added as evidence (2026-12-05, after the audit)

The same day an agent built C12 (`projects/my-house/design/988_2026-12-05_claude-c12/`). It repeated several of the failures above, which makes them concrete test cases:

- **A target was promised without arithmetic.** The agent told the owner the house could go from 510 to about 430 m² and the lawn to 110–120 m². The owner accepted. Drawing showed 468 m² and 105 m². Twenty lines of arithmetic would have shown it first: the fixed stair and lift, the master bedroom's door and the 5 m living room pin the main floor's east wall at u 18.0; so does the row entry 2.4 + kitchen 5.0 + dining 3.2 + living 5.4 m on the south front. The reasoning is written out in `projects/my-house/design/988_2026-12-05_claude-c12/HANDOFF.md`. This is the first real case for recommendation 2.
- **The author's new checks were soft in the author's favour.** The size check could not fail (it turned a miss into "your decision"). The lawn check passed at 105 when the target said 110. The lawn count included grass under a balcony. A "wheelchair path" was 0.6 m wide and its check tested only that two shapes touch. Two independent reviewers found all four in one pass (`projects/my-house/reviews/c12-review-2026-12-05/`). This supports recommendation 3 (no author-typed pass) and the "check auditor" reviewer in recommendation 7.
- **Two reviewers were enough.** A designer's read and a check audit found 20 real problems, cost far less than 28 specialists, and the fix round shrank the lawn count instead of growing the house. This supports recommendation 7.
- **A side effect nobody measured.** Shrinking two bedrooms with a corner recess removed almost all winter morning sun from their east glass. No check existed; a reviewer found it with a hand calculation. C12 now has a small `winter_sun` function. Sun on bedroom and living-room glass belongs in recommendation 6.
- **Reusable pieces now exist in C12's `checks.py`** and should move into the product with tests rather than be copied again: `land_use_items` (lawn counted only where nothing hard lies on it or hangs over it; built-and-paved share), `OWNER_LIMITS` and the no-growth rule against the previous design, `walkthroughs` (door-to-door routes), `step_free` and `paved_route_width`, the editor's-pass list (rooms, floor, built ground, digging, wall length, fill), `winter_sun`, and the `MISS` status for a measured target that is not met.
- **The copy-forward cost was paid again.** C12 copied about 5,000 lines from C11 and changed the engine in two places. A design note to the owner ("C11 22 Nov") had to be patched in six files.
- **The rules file now holds process rules** (8.6–8.10 in `projects/my-house/design/OWNER_DESIGN_RULES.md`): size limits first, garden first, walk-throughs, an editor's pass that only removes, outdoor places that fit a table. They are the agent's proposal, accepted by the owner in stmt-031. S13 can make them code.

## 6. Prompt to start the app session

> Read `docs/AGENT_CONTRACT.md` and `docs/research/2026-12-05-output-quality-audit.md`. I want to improve the app so the plans it produces have no logical or engineering mistakes. Explain the recommended first stage to me in plain words, tell me what you would change in it, and then follow the tracker protocol ("Next stage") to open it. Do not design a new house in this session.
