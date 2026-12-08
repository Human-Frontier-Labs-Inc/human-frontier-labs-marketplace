# clean-room

Point it at any process, system, product or team structure that may be antiquated. It rebuilds the thing from what it does for the people who depend on it, without looking at how it is built today, and gives you several feasible ways to get the same results or better.

## The idea

The current version of anything was designed five or ten years ago, with the technology, the costs and the beliefs about how work should be done that were available then. The world has moved; the design has not. The people inside it can no longer tell which parts are requirements and which are leftovers.

The name comes from clean-room reverse engineering, where one team writes down what a system does and a second team that never saw the original builds from that description. There the wall keeps copied code out. Here it keeps inherited assumptions out.

## What it does

1. **Behaviour contract.** What each dependent must get, with no mention of the current setup.
2. **Assumption audit.** Every inherited assumption gets a row: when it was made, why it made sense then, what has changed since (in what is possible and in what people believe), and whether it still holds. The model's own first instinct goes in the table too.
3. **Clean design.** Several approaches that differ in kind (remove it, move it, rebuild it), each with why it is viable now, its pros and cons, and what it would take.
4. **Reconciliation.** Each difference from the current version is a leftover to drop, a fence to keep, or an unknown to investigate. Then a verdict, which can be "leave it alone".

It then covers who is affected and how to get agreement, the path from today to the target, and offers to build a small proof of the approach you choose.

## When it says no

It tells you when a rebuild is the wrong call: when the how is fixed by a regulator, when the old version is the knowledge, or when people stay for the network and not the mechanism.

## Use

```
/clean-room:clean-room our release sign-off process: four approvals in a weekly meeting, set up six years ago after an outage
```

A paragraph is enough. History helps (when it was set up, and why). Give the agent search tools if you can, because the audit asks what has changed in the world.

## Tested

Two rounds, on Claude Opus 5.5, graded by a different model that was not told which answer was which.

- **Round one, tools off (version 1.0):** a plain question with the skill scored 34.5 out of 40, against 19.6 for the question alone. That is on par with an expert-written prompt (33.2). See `benchmarks/RESULTS.md`.
- **Round two, tools on (version 1.1):** it searched in every session, handed the design step to a fresh subagent every time, and built prototypes that ran and tested one named assumption in 6 of 6 runs. Over five-turn conversations it scored 22.5 of 25 against 18.7 without the skill. This round also found four weaknesses in 1.0 and fixed them. See `benchmarks/RESULTS-v2.md`.

## What's inside

- `skills/clean-room/SKILL.md`: the method.
- `skills/clean-room/references/using-this-skill.md`: how to run it well, and what went wrong in testing.
- `skills/clean-room/references/example-reporting-system.md`: one question answered without and with the skill.
- `skills/clean-room/references/example-leave-it-alone.md`: a case where the answer is not to rebuild.
- `skills/clean-room/references/sources.md`: where each idea comes from.
- `benchmarks/`: results of both test rounds, rubric, questions, method and raw scores.

## Where the ideas come from

Clean-room reverse engineering, Aristotle on first principles, Descartes' rules of method, Russell Ackoff's idealized design, Michael Hammer's reengineering, Chesterton's fence, and recent reports on AI-assisted rewrites. Each is cited in `sources.md`. A search found these taught separately and did not find them combined this way; a search cannot prove nobody has.

## License

MIT
