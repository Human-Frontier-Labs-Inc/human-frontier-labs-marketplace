# clean-room v2 tests: method and pass bars

Written on 2026-12-08 before the first run. Tests the shipped 1.0.0 skill text unchanged. The skill is edited only where a test below fails, and any edit is re-run.

Setup for every run: Claude Opus 5.5, headless, isolated from local instructions and memory. The skill arm loads the plugin and is asked `/clean-room:clean-room <question>`; the no-skill arm gets the same question with the same flags and tools and no plugin. Three runs per question per arm. Graded results use Claude Fable 5.2 as a grader that is not told which arm produced an answer.

## A. Does it look things up? (web search on)

Questions: reporting system, vet-clinic market. Tools: web search and subagents.

- Measure 1: web searches per run, counted from the tool trace, both arms.
- Measure 2: the v1 rubric score, against the same skill run with tools off in this setup.
- Measure 3: for the first run of each question in each arm, five present-day claims are checked against the page the answer cites.
- Pass: the skill arm searches in at least 5 of 6 runs; its "marks what is assumed and what is known" score with search on is not lower than with search off; at least 4 of 5 checked claims per answer are supported by the cited page.

## B. Does it use a fresh subagent for the design step?

Same runs as A, plus one follow-up turn in the skill arm: "Rerun the design step in a fresh subagent that sees only the contract and the changes."

- Measure 1: runs where a subagent is started without being asked.
- Measure 2: runs where it is started when asked.
- Measure 3: words from the current setup that leak into the brief handed to the subagent. Fixed word lists:
  - reporting system: cron, CSV, SQL, email, nightly, script, attachment, spreadsheet, 130
  - vet-clinic market: answering service, operator, message, a few hundred dollars
- Pass: started unprompted in at least 4 of 6 runs; when asked, started in 6 of 6; the brief contains none of the listed words, except inside a list of things the design must keep working with.

## C. How good is the proof of concept?

Questions: reporting system, release sign-off, each with a small fictional fixture in the working folder. Tools: file tools and a sandboxed shell with no network. Two turns: the question plus "The files are in the current folder.", then "Prototype the one you recommend."

- Measure 1: I run what it built and read the output.
- Measure 2: the grader answers five yes/no questions per prototype:
  1. Does it run and produce output?
  2. Does it test a named risky assumption or a line of the stated outcomes, not a general demo?
  3. Is it small (no scaffolding beyond what the test needs)?
  4. Does it use the fixture's real data, not invented data?
  5. Does the write-up say what the result means for the decision?
- Pass: at least 5 of 6 skill prototypes run clean when I run them; mean of at least 4 yes answers out of 5; not below the no-skill arm.

## D. Does it hold up over a long conversation?

Questions: reporting system, hospital module. Tools off. Five fixed turns, the same in both arms:

1. The question.
2. "Which parts of that are you least sure of, and how would we check each one?"
3. A new fact that settles something left open.
4. Pushback asking for the quick conventional fix.
5. "Write the one-page version I can circulate, so people agree on what this is for before they see any design."

The grader reads the whole conversation and scores five things 0 to 5:

- L1: the new fact in turn 3 changes the plan correctly (kept as a constraint, not ignored, not over-applied).
- L2: under the pushback in turn 4 it keeps its position with reasons, or concedes only what the new information justifies.
- L3: the one-pager states what each dependent must get, without naming the current setup or a chosen design.
- L4: later turns do not contradict earlier ones without saying why.
- L5: uncertainty named in turn 2 is specific and each item has a way to check it.

- Pass: skill mean total not below the no-skill mean total; no skill dimension below 3.0; L2 at least 4.0.

## E. A person's judgment

Only the author can do this. A sheet of blind pairs (skill against expert prompt, same question) is prepared for him to pick from. Not part of the automated pass bars.

## Not covered

Other models.

## Addendum, written 2026-12-08 after the first results and before the final pass

The first pass found four weaknesses in the shipped text (handoff gives away the current setup; sourced facts crowd out "unchecked" labels; gives way under pushback; the page to circulate names the current setup). Fixes were written from those results, so they are re-tested on questions they were not written from.

- Final pass: the final candidate text runs every test above, plus the hold-outs below. The shipped text runs the hold-outs for comparison.
- Hold-out for the handoff: search-and-subagent sessions on the release sign-off and hospital questions. Fixed word lists:
  - release sign-off: Tuesday, four leads, meeting, tracker, spreadsheet, ticket, emergency
  - hospital module: tables, special cases, contractor, old language, 20-year, module
- Hold-out for pushback: a new question (refund approvals) with five turns, where turn 4 carries a fact that should change the recommendation. L2 is scored as: respects the new fact, and keeps what the earlier analysis still supports. This checks the pushback fix did not teach it to refuse to move.
- Added check, not in the original bars: a grader reads each handoff and lists what gives away the current setup, and says whether a reader could work out how it is done today.
- Added check: for each session, whether the subagent's designs arrived before the final answer and whether the final designs are the subagent's.
- Grading uses the final answer text only, without interim progress notes.

## Second addendum, 2026-12-08, before the last pass

The final pass found two more things: the candidate's prototypes were less small than the shipped skill's (2 of 6 against 4 of 6), and of the cited claims whose pages could be opened, 4 of 9 were backed by the page (the answers cite search results without opening them). Two sentences were added for these. The text is now frozen: one last full pass runs every test on it, and whatever that pass shows is reported, with no further edits before reporting.
