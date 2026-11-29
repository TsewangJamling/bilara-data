---
name: pali-verse-board
description: Build and maintain a verse-of-the-day board from a Pali canon text in the vault: extract Buddha-spoken verses, theme them, shuffle into days, handle approvals and rejections, translate batches of 10.
---

# pali-verse-board

**Call it:** `/pali-verse-board`, or say what you want.

## What you say, and what happens

| You say | Claude does |
|---|---|
| "Translate the next 10 into Week 2" | Writes `Week N.md` with Pali, English, Hindi, Nepali, Thai, Burmese, Vietnamese (each at most 350 characters). If you rejected more than 3, it also translates replacements. |
| "Rebuild the board" | Reads your marks in the Week notes, keeps approved and published days in place, moves rejected verses to `Rejected.md`, reshuffles the rest, and rewrites the index in `Board.md`. |
| "Start Udāna" (or another text) | Extracts the Buddha-spoken verses, themes them and builds a new board. |
| "Change a rule" | Updates the skill so the change sticks. |

## Your marks (typed in the Week notes, under a day's heading)
- `> Approved` : keep this verse on its day.
- `> Rejected` : cut it, move it to `Rejected.md`.
- `Published on DD/MM/YYYY` : keep it; counts as Approved once that date has passed (applied at the next rebuild).

## Files it works with (inside `VOD/`)
- `Dhammapada/Segments.md` : all 409 verse units with source and theme.
- `Dhammapada/Board.md` : short index of days; kept by Claude, do not edit.
- `Dhammapada/Rejected.md` : rejected verses.
- `Week N.md` : the translated candidates you work in.
- `_tools/` : the scripts Claude runs.

## Rules in force
Only verses spoken by the Buddha. No theme repeats within 4 days. Seven different themes per week. Every translation at most 350 characters. English and Vietnamese lines start with a capital in the Week notes. Each language shows its source name in its own script and numerals. Thai, Burmese, Hindi and Nepali are Claude drafts, to be checked by a fluent reader. Only CC0 repo translations are used as reference.

Save to GitHub: Ctrl+P, **Git: Commit all changes**, then **Git: Push**. Close a note in Obsidian before asking Claude to write to it.
