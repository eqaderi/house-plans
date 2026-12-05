---
name: design-study
description: Make or revise a hand-made design study (an exploratory design typed by an agent) so that it is checked by the judge before the owner sees it - targets first, feasibility sheet, study export, `house-ai study check`, independent reviewers, and a fix round that may not grow.
---

# Design Study

## Purpose
Guide the agent through a hand-made design study: a design typed in `projects/<project>/design/<study>/`, not produced by `plan generate`. The study's author never marks their own work. The owner's limits are one typed file, arithmetic comes before drawing, and `house-ai study check` (the judge, ADR 0036) measures the study from a data file and prints the line the owner sees.

## When to invoke
- When the owner asks for a new design study or a revision of one (for `my-house`: C13 and later).
- When promising or proposing a size, garden or room number to the owner.
- When fixing a study after a review.
- Not for solver-backed plan options: use `generate-plan-options`.

## Inputs
- Project folder under `projects/` (`<project>`); for `my-house`, `design/OWNER_DESIGN_RULES.md` read in full.
- `projects/<project>/design/targets.yaml` (`DesignTargets`): site limits, room targets, planning assumptions.
- The study exports on record, for `my-house` in `design/replay/exports/`.
- The export of the study being revised, when there is one.

## Outputs
- The study folder `design/<rank>_<YYYY-MM-DD>_<tool>-c<NN>/` with its drawings and page (contract §9b).
- `study.json`: the study export (`StudyExport`), written by a script from the same geometry the drawings use.
- `judge.json`: the judge's report; its `result_line` is shown at the top of the page.
- Updated `targets.yaml` when the owner gave new limits, each line with its source.

## Exact commands

1. **Record the owner's words first** (verbatim), then put new limits into `targets.yaml` as `status: inference` with the statement as `source`:
   ```bash
   .venv/bin/house-ai statement add <project> --subject <subject> --words "<verbatim owner words>" \
     --channel "chat, <date>" --actor agent:<tool>
   .venv/bin/house-ai validate design_targets projects/<project>/design/targets.yaml
   ```
   A line becomes `status: preference` only with `confirmed_by: <statement id>` of a statement in which the owner confirms that number.

2. **Arithmetic before drawing, and before promising any number:**
   ```bash
   .venv/bin/house-ai study feasibility projects/<project>/design/targets.yaml \
     --precedent <export-1.json> --precedent <export-2.json>
   ```
   Give every export on record as a `--precedent`. `CONFLICT` means the targets cannot all hold: stop and take the choice to the owner with the sheet's numbers. `UNPROVEN` means no study has met the limits together: say so to the owner, and never present such a number as something the design will reach.

3. **Draw**, garden and size limits first. For `my-house` reuse the newest study's code.

4. **Write the study export** from the study's own geometry, mapping every room to the target it answers to. Reference script: `projects/my-house/design/replay/export_study.py`.

5. **Run the judge** (add `--previous` whenever the study revises another one):
   ```bash
   .venv/bin/house-ai study check <study>/study.json --targets projects/<project>/design/targets.yaml \
     --previous <previous-study.json> --project <project> --out <study>/judge.json
   ```
   Exit 1 means at least one FAIL.

6. **Independent review** by two fresh agents who did not write the study: one reads it as a designer of houses, one audits the study's own checks and wording (can each check fail, do the numbers on the page match the judge). Fix what they find, then run step 5 again against the same `--previous`.

## Required validations
- The page shows the judge's `result_line` unchanged, above the study's own checks. A FAIL or a not-checked row is listed on the page, never folded away.
- The study's own `checks.py` may add checks; it never replaces the judge, and a check typed as true by the author is labelled as the author's judgement and counted apart.
- Every room answers to a target. A room no target asks for needs the owner's word before it is drawn.
- A fix round may not raise floor area, built-and-paved area, the number of rooms, digging or retaining-wall length, nor shrink the lawn, against `--previous`. Only the owner can allow it: a `growth_allowances` entry citing the owner's statement.
- A target the study misses is reported as missed. Never move a limit in `targets.yaml` to make a study pass.
- The judge covers size, garden, rooms and growth. It says nothing about structure, ground, guards or routes; never describe a study as checked beyond that, and never as validated.

## Human-approval boundaries
- **NEVER** run `house-ai workflow approve <project> plan`: a design study is exploratory, stores nothing in the project record and passes no gate.
- Only the owner turns a target into the owner's own (`status: preference`). Ask in plain words, one limit at a time, record the answer with `statement add`, then cite that statement.
- Only the owner allows growth. Without a recorded statement the no-growth FAIL stands and is shown.

## Failure handling
- **`CONFLICT` on the feasibility sheet**: do not draw. Show the owner the sheet's lines and ask which target gives way.
- **`UNPROVEN`**: drawing may go on; every size or garden number told to the owner is called untested until a study meets it.
- **FAIL from the judge**: fix the design, or show the owner the FAIL with its measured value and ask. Do not edit the export, the mapping or the targets to make it go away.
- **`not checked` rows**: give the export what the check needs (a clear polygon, a room mapping, a reported quantity) and run again.
- **The study's code cannot write an export**: report it; do not hand-type polygons into `study.json`.
