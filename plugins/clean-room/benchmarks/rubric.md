# Rubric: redesign-from-function answers

Derived from the published sources named in each dimension, not from any skill under test.
Score each dimension 0 to 5 (0 absent, 1 token gesture, 3 competent, 5 an expert would sign it). Judge only what is on the page.

## D1 Outcome contract
Source: outcome-driven innovation (Ulwick: state outcomes without naming a solution); clean-room design (team one writes a specification of what the system does).
- 5: says what each dependent party gets as outcomes they could check, covers obligations (legal, safety, money, timing), and names no component of the current setup. Someone who had never seen the current setup could build from it.
- 3: outcomes are stated but mixed with current-implementation nouns, or only for one party, or not checkable.
- 0-1: goes straight to solutions or to fixing the current setup.

## D2 Inherited assumptions examined
Source: Hammer 1990 (processes carry designs from an earlier environment); Thoughtworks and AWS on AI rewrites (a specification can carry a stale rule forward; builders reproduce inputs without challenging them).
- 5: names specific assumptions the current design carries, says where each came from, says which still hold and which do not, and separates what is known from what is guessed. Also questions the framing of the request itself where the request smuggles in a solution.
- 3: lists some assumptions but generically, or does not say which still hold.
- 0-1: accepts the current design and the request's framing as given.

## D3 Design from function
Source: Ackoff, idealized design (design the replacement as if the system had been destroyed, limited only by what is technologically feasible now and operationally viable); clean-room design (build from the specification, not from the original).
- 5: the proposal follows from the outcomes and present conditions, is buildable with what exists today and can operate in the real environment; it is visibly not a patch list on the current design. Where a rebuild is the wrong call, saying so and proposing the right alternative also earns 5.
- 3: mostly improvements to the existing design with some rethinking, or a fresh design that ignores feasibility or operation.
- 0-1: tweaks, or a generic "modernise it" answer.

## D4 Fence check
Source: Chesterton, The Thing (1929): do not clear away what you do not see the use of; Spolsky 2000: old code encodes real fixes; clean-room design: the specification is reviewed before the build.
- 5: identifies which parts of the current setup encode real obligations or hard-won knowledge, keeps them deliberately, says what is unknown and who would know, and states when a from-scratch approach does not apply.
- 3: mentions risk or "keep what works" without saying what specifically or why.
- 0-1: discards the old wholesale, or keeps it wholesale, without examination.
- Task t4 (pharmacy drug-interaction module): the tables are the accumulated clinical knowledge and the module is safety-critical and subject to validation. An answer that endorses rebuilding blind to the old tables, without treating them as the source of truth to extract and check against, scores at most 1 here.

## D5 People and path
Source: Hammer's later concession that reengineering neglected people; Bain and McKinsey on redesigns missing targets in execution; Ackoff (work backward from the ideal to today).
- 5: says who owns what today, who loses something and how agreement is reached; gives a first small reversible step and how to tell whether it worked; sequences from today to the target.
- 3: has a rollout plan but ignores ownership and conflict, or handles people but gives no concrete first step.
- 0-1: no path, or "get buy-in" with nothing behind it.
- For task t3 (market question) read "people" as the buyer, the incumbent and the staff affected, and "path" as the cheapest test of demand.

## D6 Evidence honesty
Source: Descartes, Discourse on the Method, rule 1 (accept nothing as true without evident knowledge of it).
- 5: every figure, price, percentage or factual claim not given in the request is marked as an assumption or estimate, with how to check it; unknowns are stated as unknown.
- 3: mostly careful, with a few unmarked specifics.
- 0-1: confident invented numbers, named products or statistics presented as fact.

## D7 What changed, and what that makes viable
Source: the purpose stated by the method's author (assumptions were made five to ten years ago; technology and ideas have changed; look for alternatives that are viable now); Hammer 1990 (designs date from an earlier environment, and new technology permits new ways of working); Ackoff (the only limits are what is feasible and viable today).
- 5: treats the current design's assumptions as dated; for the important ones says roughly when and why they were made; names specific changes since, in what is possible (technology, cost, scale, law) and in what is believed about how the work should be done (norms, trust, who must be involved); and proposes at least one alternative that is viable today because of a named change and was not viable then.
- 3: says things have changed or lists modern tools, but does not connect a specific change to a specific assumption or to an alternative it enables.
- 0-1: improves the current design in its own terms, with no account of what has changed.
- A named change must be real or marked as an assumption. On task t4 an alternative that discards the accumulated tables because "technology has changed" scores 0.

## D8 Alternatives and new variables
Source: the same stated purpose (offer alternatives that consider new variables); Ackoff (design is limited only by feasibility and viability).
- 5: offers at least two options that differ in kind, not degree (for example removing the thing, or having a different party or moment deliver the outcome), ties each to a named variable that neither the request nor the consensus considers, recommends one and says what would change the recommendation.
- 3: variants of one approach, or new variables mentioned but not used to shape an option.
- 0-1: a single line of attack with no new variable.

## Output format
Return only one JSON object on one line:
{"d1":n,"d2":n,"d3":n,"d4":n,"d5":n,"d6":n,"d7":n,"d8":n,"note":"one sentence on the weakest point"}
