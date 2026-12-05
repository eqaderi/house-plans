---
name: design-study
description: Design study - a house design typed by hand in `design/<study>/`, judged by `house-ai study check`. Use when making or revising one, fixing one after a review, or before telling the owner any size or garden number.
---

# Design Study

## Purpose
A design study is a design typed by hand in `projects/<project>/design/<study>/`; `plan generate` makes plan options, not studies. The **judge** (`house-ai study check`, ADR 0036) marks a study; its author only shows the judge's result.

## When to invoke
- Making a new design study or revising one.
- Fixing a study after a review.
- Before telling the owner a size or garden number.

## Inputs
- `projects/<project>/design/targets.yaml` (`DesignTargets`): the owner's limits, each line with its source.
- Every study export on record (for `my-house`: `design/replay/exports/`).
- The export of the study being revised, when there is one.

## Outputs
- The study folder (naming in contract §9b) with drawings and page.
- `<study>/study.json`, the study export, and `<study>/judge.json`, the judge's report.
- `targets.yaml` with any new limit the owner gave.

## Exact commands

1. **Targets.** Record new owner words verbatim, then add each new limit to `targets.yaml` as `status: inference` with the statement as `source`.
   ```bash
   .venv/bin/house-ai statement add <project> --subject <subject> --words "<verbatim owner words>" \
     --channel "chat, <date>" --actor agent:<tool>
   .venv/bin/house-ai validate design_targets projects/<project>/design/targets.yaml
   ```
   Done when `validate` prints `valid` and every added line names its statement or rule.

2. **Feasibility sheet**, with every export on record as a `--precedent`.
   ```bash
   .venv/bin/house-ai study feasibility projects/<project>/design/targets.yaml \
     --precedent <export-1.json> --precedent <export-2.json>
   ```
   Done when its closing lines are read and a `CONFLICT` or `UNPROVEN` is handled (Failure handling).

3. **Draw** the garden and the size limits first, the rooms after. Start from the newest study's code in the project.
   Done when the study's build script runs clean.

4. **Export.** A script writes `<study>/study.json` from the geometry the drawings use (reference: `projects/my-house/design/replay/export_study.py`).
   Done when every room names the target it answers to, or is on your list of rooms to ask the owner about.

5. **Judge**, with `--previous` whenever the study revises another one.
   ```bash
   .venv/bin/house-ai study check <study>/study.json --targets projects/<project>/design/targets.yaml \
     --previous <previous-study.json> --project <project> --out <study>/judge.json
   ```
   Done when every row is `pass`, or each `FAIL` and `not checked` row is handled (Failure handling).

6. **Review** by two fresh agents who did not write the study: a house designer's read, and a check auditor (can each of the study's own checks fail; do the page's numbers match `judge.json`).
   Done when every finding is fixed or stated on the page, and step 5 has run again with the same `--previous`.

## Required validations
- The page opens with the judge's `result_line`, unchanged, and lists every `FAIL` and `not checked` row.
- The study's own checks sit below the judge's. One typed by the author is labelled "author's judgement" and counted apart.
- A fix round passes every `growth.*` row.
- `targets.yaml` changes only when the owner's words change; a missed target is reported as missed.
- The page calls the study "judged for size, garden, rooms and growth" and says that structure, ground, guards and routes lie outside the judge.

## Human-approval boundaries
- **NEVER** run `house-ai workflow approve <project> plan`. A design study stays exploratory: outside the project record and outside the gates.
- The owner alone makes a target the owner's (`status: preference`): ask in plain words, one limit at a time, record the answer with `statement add`, cite it in `confirmed_by`.
- The owner alone allows growth: a `growth_allowances` entry citing the recorded statement. Until then the `FAIL` is shown.

## Failure handling
- **`CONFLICT`** (the targets cannot all hold): stop before drawing. Show the owner the sheet's lines and ask which target gives way.
- **`UNPROVEN`** (no study on record meets the limits together): draw on, and call every size or garden number "untested" to the owner until a study meets it.
- **`FAIL`**: change the design, or show the owner the row with its measured value and ask. The export, the mapping and the targets stay as they are.
- **`not checked`**: give the export what the row names (a clear polygon, a room mapping, a reported quantity) and run step 5 again.
- **The export script fails**: report it. `study.json` comes only from the script.
