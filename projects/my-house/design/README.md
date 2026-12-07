# Design outputs

Interview exports and the space program go here (`house-ai program build my-house
--actor <you> --out projects/my-house/design/program`), then the floor-plan concepts
(`house-ai plan generate my-house --actor <you>` writes `design/concepts/`, only after
the owner approved the site and program gates), later 3D output. Everything here is
derived from the project record and can be regenerated.

Exception: [OWNER_DESIGN_RULES.md](OWNER_DESIGN_RULES.md) is owner input, not a derived
export. It holds the owner's binding design rules; read it before any layout work.

## Design study folders

Each design study (one round of options by one agent, or the owner's own drawings) has
its own folder, named so that a plain name sort puts the **newest at the top**:

```
<rank>_<YYYY-MM-DD>_<author>-c<NN>
```

- `rank`: three digits counting **down** from `999`. A new folder takes the smallest
  rank in use minus one, so it sorts above every older folder.
- `YYYY-MM-DD`: the day the study was made.
- `author`: the agent that made it: `claude`, `codex` or `gemini`. Older folders keep
  the name they were made with (`argon` was Gemini). The owner's own drawings use
  `user-designed` in place of `<author>-c<NN>`.
- `c<NN>`: the design cycle, counting up across all agents (C05 was deleted; the next
  is C16). Option IDs inside keep the bare series name (`claude-c09`, `C09-1`); only
  the folder carries rank and date.

Never rename an existing study folder. Add a row to the top of this table with each
new one.

| Folder | Date | Made by | Contents |
|---|---|---|---|
| [985_2026-12-07_claude-c15](985_2026-12-07_claude-c15/) | 2026-12-07 | Claude Code | C15: C14 after the owner's review and answers of 7 December (stmt-059 to stmt-066): the building on the same 230 m² of ground; the lawn stair off the lawn and a garden stair down the south side, with steps to it from the lounge's porch; an open railing in place of the wall beside the road stair; a wudu room and the walk-in pantry again, under the garage; a lobby with the household's store on the lower floor; the lower stair's foot pulled out with two wide steps; the balcony's corner taken back; 450 m², 115 m² of grass between the garden walls (C14: 99 the same way); a 3D model on three.js; judged against its own first review round and against C14 (`study.json`, `judge.json`, `judge_c14.json`); one review round, one fix round and one more pass after the fix-round audit; a C14 ↔ C15 comparison |
| [986_2026-12-06_claude-c14](986_2026-12-06_claude-c14/) | 2026-12-06 | Claude Code | C14: C13 after the owner's review (stmt-056, stmt-057): the lower stair opens 2.15 m onto the hall, the east balcony meets the south terrace round the corner, a covered entrance porch at road level, the lift drawn with its car and four people, the stair from one calculation, a rebuilt 3D model, a reason for every room; 440 m², lawn 107 m², 230 m² of ground under the building (the owner asked for more outdoor area, stmt-058: the brief for C15); the first study marked by the judge (`study.json`, `judge.json`); a C13 ↔ C14 comparison |
| [987_2026-12-05_claude-c13](987_2026-12-05_claude-c13/) | 2026-12-05 | Claude Code | C13: C12 with a window to the outside in every room with a toilet, a shower or a basin (owner rule 6.9, stmt-032, stmt-038, stmt-040) and fewer small rooms (rule 6.13, stmt-042, stmt-043): guest WC at the front door, one family bathroom in the south-west corner, grandparents' ensuite on their east wall; no second shower, wudu room, lobby or pantry on the main floor and no WC at road level; windows for the stair; a place for a water tank in the garage (rule 6.10); 446 m²; a C12 ↔ C13 comparison |
| [988_2026-12-05_claude-c12](988_2026-12-05_claude-c12/) | 2026-12-05 | Claude Code | C12: C11 made lighter (510 → 468 m², target 430 not met) with a 105 m² lawn on two levels (C11: 55 m²); nothing dug under the west half of the garage; size limits, daily-life walk-throughs and a C11 ↔ C12 comparison |
| [989_2026-11-22_claude-c11](989_2026-11-22_claude-c11/) | 2026-11-22 | Claude Code | C11: C10 corrected after the 27-reviewer review; every floor stands on a wall, column line or dug ground; full arrival court; easy outdoor stairs |
| [990_2026-11-18_claude-c10](990_2026-11-18_claude-c10/) | 2026-11-18 | Claude Code | C10: one design fitted to both falls of the field, with a 3D model of field and house |
| [991_2026-10-27_claude-c09](991_2026-10-27_claude-c09/) | 2026-10-27 | Claude Code | C09-1, C09-2: compact versions of C08 |
| [992_2026-10-27_claude-c08](992_2026-10-27_claude-c08/) | 2026-10-27 | Claude Code | C08-1 to 3, reworked from the owner's 0109-r5 |
| [993_2026-10-26_argon-c07](993_2026-10-26_argon-c07/) | 2026-10-26 | Gemini (argon) | C07 A, B, C |
| [994_2026-10-26_argon-c06](994_2026-10-26_argon-c06/) | 2026-10-26 | Gemini (argon) | C06 A, B, C |
| [995_2026-10-22_claude-c04](995_2026-10-22_claude-c04/) | 2026-10-22 | Claude Code | C04-A and section study |
| [996_2026-10-22_codex-c03](996_2026-10-22_codex-c03/) | 2026-10-22 | Codex | C03 A, B and earthwork |
| [997_2026-10-21_codex-c02](997_2026-10-21_codex-c02/) | 2026-10-21 | Codex | C02 A, B |
| [998_2026-10-21_codex-c01](998_2026-10-21_codex-c01/) | 2026-10-21 | Codex | C01 massing study |
| [999_2026-10-17_user-designed](999_2026-10-17_user-designed/) | 2026-10-13 to 17 | Owner | Redesign 0109-r5 (A, B, C) and review 0110-r2 |
