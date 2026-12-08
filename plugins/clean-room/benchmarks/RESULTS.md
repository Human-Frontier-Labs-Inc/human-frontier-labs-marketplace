# clean-room: test results

This is the first round, run on version 1.0 with tools off. The second round, with tools on and version 1.1, is in `RESULTS-v2.md`.

Run on 2026-12-08. Raw scores are in `scores.tsv`, the grading rubric in `rubric.md`, the questions in `tasks.md`, the full table in `tally.txt`.

## What was tested

Four questions were put to Claude Opus 5.5, three times each, in several ways: on its own, with an earlier 87-line version of this skill, with a carefully written expert prompt, and with this skill. The questions were a tangled release sign-off process, a nine-year-old internal reporting system, a market question, and a hospital drug-interaction module where rebuilding from scratch is the wrong answer.

Each run was isolated: no tools, no memory, no other instructions. A different model (Claude Fable 5.2) graded every answer against `rubric.md` without being told how the answer was produced. 192 answers were graded.

## Result

Average score out of 40, 12 answers per row.

| What Claude was given | Score |
|---|---|
| The question alone | 19.6 |
| The question + the earlier skill | 25.2 |
| An expert-written prompt, no skill | 33.2 |
| **The question + this skill** | **34.5** |
| The expert prompt + this skill | 37.4 |

By area, each out of 5:

| Area | Question alone | Expert prompt | Question + this skill |
|---|---|---|---|
| States what dependents must get, without naming the current setup | 1.2 | 4.3 | 4.1 |
| Examines inherited assumptions | 2.2 | 4.0 | 4.9 |
| Designs from the outcomes, not by patching | 3.2 | 4.4 | 4.3 |
| Keeps what encodes real obligations or knowledge | 3.4 | 5.0 | 4.8 |
| People and path | 3.4 | 4.9 | 4.0 |
| Marks what is assumed and what is known | 2.8 | 4.4 | 3.8 |
| Says what has changed and what that makes viable now | 1.8 | 3.7 | 4.6 |
| Offers approaches that differ in kind | 1.5 | 2.4 | 4.0 |

## What the numbers say

- A plain question with this skill scores on par with an expert-written prompt (34.5 against 33.2, a gap inside chance), and about 15 points above Claude on its own. On the first six areas the expert prompt leads, 27.0 to 25.9; the skill's edge comes from the last two areas, which the expert prompt was not written to cover.
- The largest gains over Claude on its own: stating what dependents must get (1.2 to 4.1), saying what has changed since the design was made (1.8 to 4.6), examining inherited assumptions (2.2 to 4.9), and offering approaches that differ in kind (1.5 to 4.0). On the second and fourth, the ones the skill exists for, an expert prompt alone scores 3.7 and 2.4.
- Adding the skill to an expert prompt did not make it worse (37.4 against 33.2).
- On the hospital question, every answer with the skill scored 5 of 5 on keeping what the old module encodes. None recommended rebuilding blind to the old tables.
- It is weaker than an expert prompt at planning the path and at marking unchecked facts. See `skills/clean-room/references/using-this-skill.md`.

## Things that were measured and did not matter

- **The named thinkers.** The same skill with the lines about Aristotle, Descartes, Ackoff and Chesterton removed scored the same: 33.9 against 33.9. They are kept as attribution.
- **Later wording changes.** Six versions of the skill scored between 33.9 and 35.2 with a plain question. Differences of that size are within chance at 12 answers per row. The shipped version was chosen because it carries the author's stated purpose and scores highest on "what has changed", not because its total is highest.

## One thing that was measured and did matter

A paragraph telling the model that its own first answer is dated (the answer that comes to mind first is the common practice of a few years ago) changed behaviour that the total score does not show. This is a keyword count, not a graded result, and the keywords include the skill's own phrase "first instinct". Before the paragraph, 0 of 24 answers contained such a phrase; with it, 9 of 24 did; in the shipped version, 14 of 24. Across the 12 plain-question answers, "as of" beside a fact appeared once before and 11 times after.

## Limits

- One model generated the answers and one model graded them. No person graded them.
- 12 answers per row. The large gaps are well outside chance; gaps under about 2 points are not.
- Tools were off, so looking things up, and handing the design step to a fresh subagent, were not exercised.
- One question and one answer per run. The proof-of-concept offer was made in 21 of 24 answers and never taken up.
- The rubric was revised during the run: the last two areas were added after the first batch of answers had been generated, and the seventh was redefined once. All 192 answers were then graded under the final rubric.
- Two small edits were made after the last run: one attribution sentence was corrected and the list of reference files was added.
- The row names in `scores.tsv`: `naive` is the plain question, `expert` the expert prompt; `noskill` is no skill, `old` the earlier skill, `new` to `new6` are successive versions (`new6` shipped), and `new-plain` is `new` without the named thinkers.
