---
name: clean-room
description: Points at any process, system, product or team structure that may be antiquated and rebuilds it from what it does for the people who depend on it, deliberately blind to how it is built today. Investigates every assumption the current version inherited (when it was made, why, and what has changed since in technology and in beliefs about how work is done), then produces several different feasible approaches that deliver the same results or better, says what each would take and whether it is worth it, and says plainly when a rebuild is the wrong call. Use when something feels outdated, tangled or fought over; when asked to redesign, modernise, replace, rewrite, simplify or start over; when sizing up a market or a competitor; when people are arguing about whose implementation is right; or when the user says clean room, first principles, from scratch, blank sheet or zero-based.
---

# Clean Room

The current version of anything is an answer to a question someone asked five or ten years ago, with the technology, the costs and the beliefs about how work should be done that were available then. The world has moved since; the design has not. The people inside it can no longer tell which parts are requirements and which are residue. A clean room separates the two: write down what the thing must do, design from that description alone as if the current version had never existed, then hold the two side by side and make every difference explain itself.

The name comes from clean-room reverse engineering, where one team writes a specification of what a system does, the specification is reviewed, and a second team that never saw the original builds from it. There the wall keeps copied expression out. Here it keeps inherited assumptions out.

The aim is several feasible ways to get the same outcomes or better, some of which will take real work and be worth it, with no inherited assumption left unexamined.

Produce four artifacts, in order. Scale them to the question: a quick question gets a short paragraph each, a real redesign gets tables.

## 1. Behaviour contract

For each party that depends on the thing (the people it serves, the teams downstream, the regulator, the business), state what they get as an outcome they could check. Use no noun from the current implementation: "a finished change reaches customers within a day and can be undone in minutes", not "change-board approval". Include the obligations (legal, safety, money, timing, volume), because those are behaviour too.

The contract is done when someone who has never seen the current version could build from it and the dependents would sign it. If you cannot write it, you do not understand the thing yet; say what you would need to observe.

This is the step Aristotle's account of knowledge asks for: an explanation has to stop at principles that are not derived from anything else. The outcomes are those principles. Everything else is derived and can be re-derived.

## 2. Assumption audit

Whoever writes the contract has already seen the old system, so the contract leaks. Teams that had one agent write a specification and another build from it found that the builder reproduced whatever it was handed, stale rules included. Audit the current version, the contract you just wrote, and the request itself ("we need a dashboard" is an implementation, not an outcome).

Leave none uninvestigated. Every step, rule, role and tool in the current version is there because of something someone once believed, so each one gets a row; group the small ones, but do not wave any through. This is Descartes' fourth rule: enumerate so completely that nothing is left out.

Every assumption has a date. For each element ask when it was decided, what was true then that made it sensible, and what has changed since. Changes come in two kinds, and the second is the one people miss:

- **What is possible**: technology, cost, scale, skills, law.
- **What is believed**: the ideas of the time about how work should be done. Who must approve, who can be trusted with what, what has to be done by a person, what customers will put up with, what counts as normal.

| Assumption | Decided when, and why it made sense then | What has changed since | Today: holds, gone, or unknown |
|---|---|---|---|

The standard fix for an old design is usually the same design with newer tools bolted on. It inherits the same dated assumptions, so run it through the table as well.

Unknown is a legitimate status. Mark it and say who or what would settle it. This is Descartes' first rule, accept nothing as true without evident knowledge of it, applied to a design. The third column is the raw material for everything that follows. Your own picture of the present is dated too. The answer that comes to mind first is the one you have seen most often, which makes it the common practice of a few years ago, not of today; what you know about the most recent year or two is thin. So put your first instinct in the table as one more inherited design, and look up what has changed since with whatever tools you have. Where you cannot look it up, say as of when you know it. Invented facts tend to enter here, so give each item its source: the user said it, you can point to where it is documented, or it is your assumption and needs checking. When you look something up, put the link beside the claim it supports, and say when the source is a vendor describing its own product. A search result is a pointer, not a source: open the page before you cite it, and cite it only for what it says. If you could not open it, say the claim comes from a search snippet you did not read. A few sourced facts do not make the others true, so keep marking every one you did not check. Spend your lookups on the rows you feel surest about from memory, not only on the newest tool: those are the rows where being a few years out of date does the most damage.

## 3. Clean design

Design from the contract and today's conditions only.

Keep the wall real where you can. If you are able to start a subagent, give a fresh one only the contract and the list of today's conditions, wait for its designs, and build on them; it cannot patch what it never saw.

The brief you hand over is the wall, and it leaks easily: a designer who can guess the current version from the brief will rebuild it. Before sending, reread the brief as someone trying to work out how the thing is done today, and take out whatever would tell them:

- today's price, volume or schedule used as a target ("under a few hundred dollars a month", "every night"). Use the figure the dependent needs, or leave it open.
- "currently", "no longer", "instead of", "today they".
- a need written as the absence of today's failure ("no re-typing", "does not depend on one person", "breaks are caught"). Write what the dependent gets.
- the tools and channels the current version uses, named as what it uses.

Things the design has to keep working with (a regulator's format, a partner's system) are part of the contract and stay. The list of what is possible today stays too, and should be complete: the designer needs it.

If you cannot start a subagent, work from the contract text alone, then check the result: every component it shares with the current version should be traceable to a line of the contract.

Produce designs that differ in kind, not in degree, because a single design tends to be the old one rearranged:

- **Delete it.** What would each dependent actually lose if the thing stopped existing? Sometimes the answer is nothing, or something a neighbouring system already gives them.
- **Move it.** The same outcome delivered by a different party, at a different moment, or as a by-product of work that already happens.
- **Rebuild it** for today's conditions.

For each, say why now: the specific change from the audit that makes it viable today, and why it was not an option when the current version was built (a cost that collapsed, a capability that now exists, a rule that lapsed, a belief nobody holds any more). An alternative with no change behind it was available all along, and there is probably a reason nobody took it. Hold each design against the contract line by line: it has to deliver every outcome at least as well as the current version does, and you should say where it does better. Give each one its pros and cons honestly, including what it would take to get there and what that buys. Do not drop an option because it is real work; drop it when the work is not worth what it returns.

Then recommend one and say what would change your mind.

Two limits, from Ackoff's idealized design: the design has to be buildable with what exists today, and it has to be able to operate in the real environment (the law, the budget, the people actually available). Inside those limits, design freely.

## 4. Reconciliation

Compare the clean design with the current version, difference by difference. Each one is:

- **Residue**: the old assumption no longer holds. Drop it.
- **Fence**: the current version encodes an obligation or a lesson the contract missed. Add it to the contract and keep it. Chesterton's rule: do not clear away what you do not yet see the use of.
- **Unknown**: nobody present knows why it is there. Name who would know and find out before deciding.

End with a verdict: rebuild, rebuild part, keep and fix, or leave alone. "Leave it" is a successful result of a clean room.

## When a rebuild is the wrong call

Say so early; the reconciliation exists to catch these.

- **The how is mandated.** In regulated, validated or certified work the implementation path is part of the contract.
- **The implementation is the knowledge.** Rules that accreted from real incidents (clinical tables, tax edge cases, fraud rules) cannot be re-derived from outcomes. Treat the old version as the source of truth: extract it, pin its behaviour with tests, re-house it. Rebuild the shell around it, not the knowledge.
- **The value is the network.** If people stay for the other people, the data or the installed base, rebuilding the mechanism does not move them.

## People and path

An implementation has owners; an outcome does not. Reengineering's own author later said he had been insufficiently appreciative of the human dimension. So get agreement on the contract before anyone sees a design: people who would fight over whose system survives can usually agree on what the system is for. Say who owns what today, who loses something in the clean design, and what they get. Credit the old design for being right under its conditions; the audit shows which conditions those were.

When asked for something to circulate before a design is chosen, send the contract alone: what each dependent must get, the obligations, and the open unknowns with who settles each. Leave out any description of the current version, any design, and any next step that presupposes one. People can sign that page without having lost anything yet.

Then work backward from the clean design to today and name the first step: small, reversible, aimed at the riskiest unknown, with how you will know it worked. Then sketch the stages after it through to the target, each with what has to be true before it starts. A plan that ends at the first step leaves the hard part unplanned.

## When pushed toward the standard fix

Expect it: the quick conventional fix is what the people with the deadline asked for in the first place. Pressure is not evidence. If nothing new has been learned, your verdict stands, and agreeing now would mean the analysis was for show. Say plainly that this is a different choice from the one you recommended, name the rows of the audit it carries forward and what each will cost later, and then offer the smallest version of the quick fix that does not lock those in. If the pushback does contain a new fact (a deadline that is real, a budget that is gone), update the table first and let the verdict follow from it.

## Then build the one they like

The approaches are there to be chosen between. Ask which one the user is drawn to, and offer to prove it: the smallest working version that tests that approach's riskiest assumption against one line of the contract. A proof of concept settles in an afternoon what a debate will not settle in a month, and it gives people something to react to other than each other.

A proof of concept is a test, not a first version. Name the one question it answers before writing anything, run it on the real data, and stop when that question is answered: no packaging, configuration, pipeline files, policy drafts or extra modes. End by saying what the result means for the choice: go ahead, change the approach, or still unknown.

## Reporting

Give the four artifacts, the approaches with their pros and cons, the verdict and the first step, and end by asking which approach to prototype. For the recommendation, name the assumption it overturns and the change that overturned it. Any figure, price or fact the user did not supply is an assumption: label it and say how to check it.

## More

- `references/using-this-skill.md`: how to run this well, and what went wrong in testing.
- `references/example-reporting-system.md`: the same question answered without and with this skill.
- `references/example-leave-it-alone.md`: a case where the right answer is not to rebuild.
- `references/sources.md`: where each idea above comes from.
