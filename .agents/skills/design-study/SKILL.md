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
- The drawings of the study, for the export audit.

## Outputs
- The study folder (naming in contract §9b) with drawings and page.
- `<study>/study.json`, the study export, and `<study>/judge.json`, the judge's report.
- `<study>/reviewed-<n>/`: the export and report review round `<n>` saw, kept unchanged.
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
     --precedent <export-1.json> --precedent <export-2.json> --project <project>
   ```
   Done when the sheet's verdict lines (`CONFLICT` with its bullets, or `No conflict found ...`, then any `UNPROVEN`) are copied onto the study page and a `CONFLICT` or `UNPROVEN` is handled (Failure handling).

3. **Draw** the garden and the size limits first, the rooms after. Start from the newest study's code in the project.
   Done when the study's build script runs clean.

4. **Export.** A script writes `<study>/study.json` from the geometry the drawings use (reference: `projects/my-house/design/replay/export_study.py`). A study that revises another one names it in `revises`, and so does a new study made after a review of an earlier one (C11 after the C10 review). Each outdoor surface sits under the level it stands on, with its own height in `level_m`. A stair, lift or shaft between split levels less than 2 m apart is drawn on each level it serves, as `circulation` or `shaft`; any room drawn there over or under another level's floor less than 2 m away FAILs as one place drawn twice.
   Done when every space the drawings show is in the export, and every room names the target it answers to or is on your list of rooms to ask the owner about.

5. **Judge**, with `--previous` whenever the export names a study in `revises`. The previous export is the one the reviewers of that study saw: its kept `reviewed-<n>/study.json` (the highest `<n>`), or its `study.json` when it was never reviewed.
   ```bash
   .venv/bin/house-ai study check <study>/study.json --targets projects/<project>/design/targets.yaml \
     --previous <previous-study.json> --project <project> --out <study>/judge.json
   ```
   Done when every row is `pass`, or each `FAIL` and `not checked` row is handled (Failure handling).

6. **Keep and review.** Before anyone reviews, keep what they will see; round `<n>` counts from 1, and a kept folder is never overwritten.
   ```bash
   mkdir <study>/reviewed-<n> && cp <study>/study.json <study>/judge.json <study>/reviewed-<n>/
   ```
   If `mkdir` fails, the round number is taken: count on, never copy over it.
   Then two fresh agents who did not write the study review it, each quoting the `export_sha256` of `reviewed-<n>/judge.json`:
   - A house designer reads the drawings.
   - An **export auditor** holds `reviewed-<n>/study.json` against the drawings and the study's own data, then audits the study's own checks. The export is the one input of the judge the author writes, so the auditor reports every difference: a space drawn and missing from the export; an outline or a clear polygon that is not the one drawn, above all a shaft, hole or notch in a room that the drawings do not show (each one makes the judge count less floor against a maximum); a `kind` the drawing contradicts (a store is a `room`; paving is not `lawn` or `planted`); a level at another height than drawn; a room or outdoor surface drawn twice, the copy on another level or at another height (the judge catches copies less than 2 m apart, not further); an outdoor surface listed under a level, or given a `level_m`, it does not stand on; a `target` that is not the room the drawing labels; a parcel that is not the targets' parcel; a reported quantity that differs from the study's own data; a `revises` that is missing or names the wrong study, and the file passed as `--previous`. For the study's own checks: can each one fail, and do the page's numbers match `judge.json`.

   Done when both reports are in, each quoting the digest. Every difference is a finding for step 7; `reviewed-<n>/` stays as it is.

7. **Fix round.** Fix the drawings and the export script, export, and judge against the kept export:
   ```bash
   .venv/bin/house-ai study check <study>/study.json --targets projects/<project>/design/targets.yaml \
     --previous <study>/reviewed-<n>/study.json --project <project> --out <study>/judge.json
   mkdir <study>/reviewed-<n+1> && cp <study>/study.json <study>/judge.json <study>/reviewed-<n+1>/
   ```
   Then a fresh agent who did not write the study audits the fix round, quoting the `export_sha256` of `reviewed-<n+1>/judge.json`:
   - It is the export auditor of step 6 for `reviewed-<n+1>/study.json` against the **fixed** drawings, the whole list. A fix-round export is judged on growth, so a space grown on the drawings and left out of the export is the one thing to look for first: every space and outdoor surface the fixed drawings show is in it.
   - The `growth.removed` row names every space and outdoor surface of the kept export that this one lacks; for each, the drawings show it gone.
   - `previous_sha256` in `judge.json` equals the digest the round-`<n>` reports quote, the result line reads `Growth: checked against <study id>`, every `growth.*` row is `pass` or shown to the owner as a `FAIL`, and every finding of round `<n>` is fixed or stated on the page.

   Done when that agent's report is in. Every difference it finds is a finding: fixing it is round `<n+2>`, judged against `reviewed-<n+1>/study.json`.

## Required validations
- The page opens with the judge's `result_line`, unchanged, and lists every `FAIL` and `not checked` row.
- The study's own checks sit below the judge's. One typed by the author is labelled "author's judgement" and counted apart.
- A fix round is judged against `reviewed-<n>/study.json`, and its own export is audited against the fixed drawings before the page is shown; a result line that reads `Growth: not checked` is not a fix round's result.
- `targets.yaml` changes only when the owner's words change; a missed target is reported as missed.
- The page says what the judge covered: "judged for size, garden and rooms", adding "and growth against <study id>" only when the result line says `Growth: checked`. It says that structure, ground, guards and routes lie outside the judge.

## Human-approval boundaries
- **NEVER** run `house-ai workflow approve <project> plan`. A design study stays exploratory: outside the project record and outside the gates.
- The owner alone makes a target the owner's (`status: preference`): ask in plain words, one limit at a time, record the answer with `statement add`, cite it in `confirmed_by`.
- The owner alone allows growth: a `growth_allowances` entry citing the recorded statement. Until then the `FAIL` is shown.

## Failure handling
- **`CONFLICT`** (the targets cannot all hold): stop before drawing. Show the owner the sheet's lines and ask which target gives way.
- **`UNPROVEN`** (no study on record meets the limits together): draw on, and call every size or garden number "untested" to the owner until a study meets it.
- **`FAIL`**: change the design, or show the owner the row with its measured value and ask. The export, the mapping and the targets stay as they are.
- **`not checked`**: give the export what the row names (a clear polygon, a room mapping, a reported quantity) and run step 5 again. A row that names the targets (no parcel, no `wall_take`, no limit on circulation) is a question for the owner, shown on the page.
- **`export.clear_floor` not checked**: a room's clear polygon lies outside the wall faces the targets allow, and the room is sized on the bounds instead. If the drawing has that wall (an open side, a thick retaining wall), say so on the page beside the room's size row. Otherwise the export is wrong: correct the export script. The bounds in `targets.yaml` change only with the owner's word.
- **The export script fails**: report it. `study.json` comes only from the script.
