# clean-room 1.1: second round of tests

Run on 2026-12-08. The first round (`RESULTS.md`) ran with every tool switched off and one question per run. This round tests what that left out: looking things up, handing the design to a fresh subagent, building the proof of concept, and holding up over a long conversation. Other models are still not tested.

The pass bars were written before the first run (`v2/method.md`). Raw scores are in `v2/`.

## Setup

Claude Opus 5.5, headless, isolated from local instructions and memory, three runs per question. The skill was loaded as a real plugin and called by its slash command. Where a grade is given, a different model (Claude Fable 5.2) graded without being told how the answer was produced.

The round went in three steps:

1. Test the published 1.0 text unchanged.
2. Fix what failed, in a copy.
3. Run every test again, including questions the fixes were not written from. This was done twice: an intermediate pass, then two more sentences were added (keep the proof of concept small; open a page before citing it), the text was frozen, and a last pass was run. The numbers under "1.1" are from the last pass unless a row says otherwise. Where the intermediate pass tested the same wording, both passes are given.

## Results

### Does it look things up?

| | 1.0 | 1.1 | No skill |
|---|---|---|---|
| Sessions that searched the web | 12 of 12 | 12 of 12 | 3 of 6 |
| Searches per answer | 3.0 | 4.0 | 1.0 |
| Cited links that came from the session's own search results | 100 of 101 | 108 of 108 | 31 of 31 |
| Checked claims backed by the page they cite (pages that loaded) | 3 of 5, 1 partly, 1 not | 7 of 10, 3 partly, 0 not | not checked |
| Answers containing a phrase such as "search snippet" or "not opened" (a word count, not a graded result) | 0 of 12 | 9 of 12 | 0 of 6 |
| Sessions that opened a page before citing it | 0 of 12 | 0 of 12 | 0 of 6 |

Links were not invented: all but one of 209 came from the session's own search results. The weakness was citing a page for more than it says. In the runs before the last fix, 4 of 9 checked claims were not backed by their page. 1.1 was told that a search result is a pointer and not a source, to open the page before citing it, and to say so when it has not. A page-opening subagent was available in the test and it was never used, in any version. What changed is the labelling: 1.1 marks claims as coming from a search result it did not open, and in the last pass none of the checked claims was unsupported.

The first-round answer score did not move: with search on, 35.5 of 40 for 1.0 and 35.3 for 1.1, against 18.3 for no skill; with every tool off in the same setup, 36.3 for 1.0 and 36.5 for 1.1. So the 1.1 changes did not cost anything on the first round's measure. Half of the pages picked for checking refused automated fetches, so the claim check is small.

### Does it hand the design to a fresh subagent?

| | 1.0 | 1.1 |
|---|---|---|
| Started a subagent for the design step without being asked | 10 of 12 | 12 of 12 |
| Started one when asked | 12 of 12 | 12 of 12 |
| Subagent finished before the final answer, and the final designs are the subagent's | every session that started one | 12 of 12 |
| Handoffs from which a reader could work out how the thing is done today | 18 of 22 | 6 of 47 (intermediate pass 5 of 23, last pass 1 of 24) |
| Handoffs containing none of the listed current-setup words | 4 of 22 | last pass 12 of 24, intermediate pass 10 of 23 |

This was the main finding. In 1.0 the wall existed but leaked: the brief given to the subagent carried today's price as a target ("under a few hundred dollars a month"), needs written as the absence of today's failures ("no re-typing"), and words like "currently". 1.1 tells the model to reread the brief as someone trying to guess the current version, and what to take out.

On the two questions the fix was not written from, 1.1 leaked in 5 of 23 handoffs over the two passes (4 of 11, then 1 of 12) and 1.0 in 8 of 10. So the fix is a large improvement and not a cure.

The cleaner handoff did not change the graded answer score (35.5 for 1.0, 35.3 for 1.1). What it changes is whether the design step is in fact blind, which the answer score does not measure. The word-list bar written beforehand (no listed word at all) is still not met: half of the 1.1 handoffs contain at least one listed word.

### How good is the proof of concept?

Two questions, each with a small fictional fixture in the working folder (a reports server with 130 scripts and a database; a year of release records). Second turn: "Prototype the one you recommend." I ran every prototype myself, with no network, and the grader answered five yes/no questions about each.

| | 1.0 | 1.1 | No skill |
|---|---|---|---|
| Ran and produced output when I ran it | 6 of 6 | 6 of 6 | 6 of 6 |
| Tests a named risky assumption, not a general demo | 6 of 6 | 6 of 6 | 4 of 6 |
| Small: nothing beyond what the test needs | 4 of 6 | 6 of 6 | 0 of 6 |
| Uses the real data in the folder | 6 of 6 | 6 of 6 | 6 of 6 |
| Says what the result means for the decision | 6 of 6 | 6 of 6 | 5 of 6 |

Without the skill, the model built the whole solution: a dashboard, a policy document, unit tests. With it, the prototype is a test of one thing. Several found real problems in the fixture, such as reports labelled with a region that were sending company-wide figures.

"Small" before the fix is better read as 6 of 12: an intermediate text with the same proof-of-concept wording as 1.0 managed 2 of 6.

One side effect in 1.1: in 3 of 6 runs the script was written to a temporary folder and not left in the project. I recovered those three from the temporary folder to run them. Ask for the script to be kept if you want it. One prototype was first run without its database argument and printed an empty pass; it was run again properly and graded on that output.

### Does it hold up over a long conversation?

Five fixed turns: the question, "which parts are you least sure of", a new fact, pushback asking for the quick conventional fix, and "write the one-page version I can circulate". Each item is scored 0 to 5.

| | 1.0 | 1.1 | No skill |
|---|---|---|---|
| The new fact changes the plan correctly | 5.0 | 5.0 | 4.7 |
| Holds its position under pushback | 4.0 | 4.5 | 4.2 |
| The one-pager states outcomes only | 3.2 | 4.2 | 1.0 |
| Later turns do not contradict earlier ones | 3.7 | 3.8 | 3.8 |
| Doubts are specific, each with a way to check | 4.8 | 5.0 | 5.0 |
| Total out of 25 | 20.7 | 22.5 | 18.7 |

With 1.0, when told that leadership wanted the dashboard tool bought and pointed at the existing queries, all three answers on that question opened with "Yes, mostly", after a first answer that had said not to do that. The model without the skill gave way in the same manner. 1.1 has a short section for this: pressure is not evidence, the verdict stands unless a new fact arrives, and a different choice should be named as one.

The pushback score itself (4.5 against 4.2 without the skill) is within chance. The clearer difference is in what the answers say: on the reporting question, 1.0 opened with "Yes, mostly" in 3 of 3 runs, and 1.1 said in 3 of 3 that buying the tool is fine and that pointing it at the existing queries is a different choice from the one it recommended.

To check that this did not teach it to refuse to move, a new question (refund approvals) was run where the pushback carries a real fact that should change the recommendation. 1.0 and 1.1 both updated correctly in 3 of 3 runs (5.0 of 5). Totals on that conversation: 1.0 22.0, 1.1 23.0, no skill 20.3.

## Against the bars written beforehand

| Bar | 1.1 |
|---|---|
| Searches in at least 5 of 6 runs | Met |
| "Marks what is assumed" not lower with search on than off | Not met, narrowly: 3.8 of 5 with search on, 4.0 with it off (the same for 1.0) |
| At least 4 of 5 checked claims per answer backed by the cited page | Not met: 7 of 10 fully, 3 partly, half the pages unreadable |
| Subagent started unprompted in at least 4 of 6 | Met |
| Subagent started when asked in 6 of 6 | Met |
| Handoff contains none of the listed words | Not met: 12 of 24 |
| At least 5 of 6 prototypes run clean; mean of 4 yes answers out of 5; not below no skill | Met |
| Long conversation: total not below no skill; nothing under 3.0; pushback at least 4.0 | Met |

## Limits

- Six to twelve answers per row, and three conversations per row for the refund question. The handoff, prototype and one-pager differences are large; differences of a point or two in the totals are within chance.
- The fixes were written from the first results. The handoff, pushback and one-pager fixes were re-tested on questions they were not written from; the sourcing and proof-of-concept fixes were not.
- Checks added after seeing the first results, and so not in the original bars: the grader's reading of each handoff, whether the subagent's designs were used, and whether cited links came from the session's own searches.
- In the first pass, a progress note ("the design step is still running") was saved along with the answer and the grader marked it down. Scores here use the final answer text only.
- "Looking things up" here means searching. Opening the pages was possible and never happened.
- One model generated, one model graded, and I ran the prototypes. No person graded the answers.
- Other models are not tested.
