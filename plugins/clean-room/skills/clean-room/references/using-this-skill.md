# Using this skill

For the agent running a clean room, and for the person asking for one. Everything under "What went wrong in testing" was observed in the two test rounds described in `benchmarks/RESULTS.md` and `benchmarks/RESULTS-v2.md`, not guessed.

## What to give it

- The thing: a process, a system, a product, a team structure. A paragraph is enough to start.
- Who depends on it, if you know.
- Any history: roughly when it was set up and what prompted it. Dates make the audit much sharper.
- Search tools, and a way to open pages, if you have them. The audit asks what has changed in the world, and the model's own knowledge of the last year or two is thin. With search on it ran about four searches per answer in testing.
- The ability to start subagents. The design step is handed to a fresh one that never sees the current setup; in testing it did this every time without being asked.

## What comes back

1. What each dependent must get, with no mention of the current setup.
2. A table of every inherited assumption: when it was made, why, what has changed, and whether it still holds.
3. Several approaches that differ in kind, each with why it is viable now, its pros and cons, and what it would take.
4. A difference-by-difference comparison with the current version, and a verdict: rebuild, rebuild part, keep and fix, or leave alone.
5. Who is affected and how to get agreement, then a first step and the stages after it.
6. An offer to build a small proof of the approach you pick.

Expect roughly twice the length of an ordinary answer (about 1,800 words against 850 in testing). For a quick read, ask for "the short form: one paragraph per step and the verdict".

## Follow-ups that work

All four were run in the second test round.

- "Prototype the one you recommend." The skill ends by offering this; take it up. In testing every prototype ran, used the real data in the folder, and tested one named assumption. Say "leave the script in the project folder": in half the runs it was written to a temporary folder.
- "Which parts of that are you least sure of, and how would we check each one?"
- "Rerun the design step in a fresh subagent that sees only the contract and the changes." It does this by default when it can start subagents; ask when it has not said so.
- "Write the one-page version I can circulate." Getting people to agree on what the thing is for, before they see any design, is the most useful move when owners disagree. Check the page before sending it: it should name no design and not describe the current setup.

## For the agent: why this takes effort

The quick answer to "how should we fix this?" comes from memory, and memory holds the most common answer, which is the practice of a few years ago. That answer is fluent and usually sensible, which is why it is hard to notice that it is dated. This skill asks for the opposite habit: state the outcome first, date every assumption including your own, and look up what has changed before designing. Put your first instinct in the table as a row. In testing, no answer mentioned its own first instinct until the skill asked for it; in the shipped version 14 of 24 did (a keyword count, not a graded result).

## What went wrong in testing

Each of these showed up in graded answers. The skill text was changed for the first three; the others are things to watch for.

1. **Plans stopped at step one.** In 8 of 12 answers the path ended after the first action. The skill now asks for the stages after it. Planning is still the weakest area: an expert-written prompt scored higher on it.
2. **Unchecked facts enter through "what has changed".** Graders repeatedly flagged claims about current tools, prices and market conditions stated as fact. The skill now asks for a source on each. If you have search tools, use them here; if you do not, say as of when you know it.
3. **Asked to show it was original, the model invented a weak "usual answer" to beat.** An early version told the model to compare itself with the consensus. In 11 of 12 answers it described a strawman. That step was removed. Ask what has changed, not whether the answer is novel.
4. **Approaches that are really stages of one plan.** Graders noted options that were sequenced into a single path, or that shared one foundation. If the options are not truly different, say so, or look again at "delete it" and "move it".
5. **Changes that are not new.** One grader caught an answer naming tools as "what changed" that already existed when the process was set up. An alternative with no real change behind it was available all along; ask why nobody took it.
6. **The named thinkers made no measurable difference.** The same skill with the lines about Aristotle, Descartes, Ackoff and Chesterton removed scored the same (33.9 against 33.9 out of 40). They are kept as attribution for human readers. The instructions do the work.

## What the second round found

The first four were failures of version 1.0, fixed in 1.1 and re-tested. The last two are things to watch for.

7. **The handoff to the subagent gave the current setup away.** In 18 of 22 handoffs a reader could work out how the thing is done today: today's price as a target, "currently", needs written as the absence of today's failures. A designer who can guess the old version rebuilds it. 1.1 says what to take out; over two test passes the rate fell to 6 of 47. If you write the brief yourself, reread it as someone trying to guess the current version.
8. **It gave way under pushback.** Told that leadership wanted the quick conventional fix, 1.0 opened with "Yes, mostly" in 3 of 3 runs, the same as the model without the skill. 1.1 treats pressure and new facts differently: in 3 of 3 runs it said the quick fix was a different choice from the one it had recommended, and it still changed its answer when the pushback carried a real constraint (3 of 3). The graded difference on holding position is small (4.5 of 5 against 4.2 without the skill).
9. **The page to circulate named the current setup and a chosen design.** 1.1 sends the outcomes alone (3.2 to 4.2 of 5).
10. **It cited pages for more than they say.** Links were real, but before the fix 4 of 9 checked claims were not backed by the cited page, because it cited search results it had not opened. 1.1 is told to open the page first and to say so when it has not. In testing it never opened a page, though it could have; it labelled the claims instead, and in the last pass none of 10 checked claims was unsupported and 3 were only partly supported. Treat a cited figure as a lead until someone opens the page, or tell it to open each page it cites.
11. **Without the skill, "prototype it" produces the whole solution.** Dashboards, policy documents and unit tests, in 6 of 6 runs. With 1.1 the prototype was a test of one thing in 6 of 6.
12. **Later turns drift.** The lowest long-conversation score, with or without the skill, was for later answers quietly contradicting earlier ones (3.8 of 5). In a long session, ask "what has changed since your first answer, and why?"

## What was not tested

- Models other than Claude Opus 5.5.
- Whether it will open the pages it cites. It could have in the test and never did.
- Sessions longer than five turns.
- A person's grading. Every grade came from a model.

## When not to use it

- The how is fixed by a regulator or a certification: the implementation path is part of what must be delivered.
- The old version is the knowledge (clinical rules, tax edge cases, fraud rules): extract and re-house it. See `example-leave-it-alone.md`.
- People stay for the other people or the data: rebuilding the mechanism does not move them.
- The question is small. A two-line fix does not need four artifacts.
