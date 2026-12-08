# Using this skill

For the agent running a clean room, and for the person asking for one. Everything under "What went wrong in testing" was observed in the benchmark described in `benchmarks/RESULTS.md`, not guessed.

## What to give it

- The thing: a process, a system, a product, a team structure. A paragraph is enough to start.
- Who depends on it, if you know.
- Any history: roughly when it was set up and what prompted it. Dates make the audit much sharper.
- Search or documentation tools, if you have them. The audit asks what has changed in the world, and the model's own knowledge of the last year or two is thin.

## What comes back

1. What each dependent must get, with no mention of the current setup.
2. A table of every inherited assumption: when it was made, why, what has changed, and whether it still holds.
3. Several approaches that differ in kind, each with why it is viable now, its pros and cons, and what it would take.
4. A difference-by-difference comparison with the current version, and a verdict: rebuild, rebuild part, keep and fix, or leave alone.
5. Who is affected and how to get agreement, then a first step and the stages after it.
6. An offer to build a small proof of the approach you pick.

Expect roughly twice the length of an ordinary answer (about 1,800 words against 850 in testing). For a quick read, ask for "the short form: one paragraph per step and the verdict".

## Follow-ups that work

- "Prototype approach B." The skill ends by offering this; take it up.
- "Which rows in the table are you least sure of, and how would we check each one?"
- "Rerun the design step in a fresh subagent that sees only the contract and the changes." This is the real wall, and it is worth doing for anything important.
- "Write the contract as one page I can circulate." Getting people to agree on what the thing is for, before they see any design, is the most useful move when owners disagree.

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

## What was not tested

- Whether the model looks things up when it has tools. The benchmark ran with tools off.
- The fresh-subagent version of the design step, for the same reason.
- How well it builds the proof of concept it offers. 21 of 24 tested answers made the offer; none was taken up.
- Long back-and-forth sessions. Each test was one question and one answer.
- Models other than Claude Opus 5.5.

## When not to use it

- The how is fixed by a regulator or a certification: the implementation path is part of what must be delivered.
- The old version is the knowledge (clinical rules, tax edge cases, fraud rules): extract and re-house it. See `example-leave-it-alone.md`.
- People stay for the other people or the data: rebuilding the mechanism does not move them.
- The question is small. A two-line fix does not need four artifacts.
