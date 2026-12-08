# Example: when the answer is "do not rebuild this"

The user asks for exactly what this skill seems to promise: rebuild an old module from what it is supposed to do, without looking at the old code. Here that is the wrong call, because the old tables are the knowledge. This is unedited output from Claude Opus 5.5 with the skill loaded, the middle-scoring of three (35 out of 40). Facts and figures inside it were not checked.

Things to notice: the wall goes around the architecture and not the rules; rules nobody can explain are kept, marked and investigated; and the user's own request appears in the assumption table as one that does not hold.

This example was produced with version 1.0 of the skill, with tools off.

Contents: the question, the answer with the skill.

## The question

> Our hospital pharmacy runs a 20-year-old drug-interaction checking module. It's a pile of tables and special cases that pharmacists have added to over the years, written in an old language only one contractor still knows. It's ugly and slow to change. I want to rebuild it from scratch as a clean modern service, working only from what it's supposed to do, not from the old code. How should I go about it?

## With the skill

### Clean Room: Hospital Drug-Interaction Checking Module

**Short answer:** Rebuild the shell, but don't rebuild the knowledge from scratch. Those tables and special cases are probably the most valuable thing your hospital owns in this area. A pharmacist added each one because something happened or nearly happened. A spec written from "what it's supposed to do" will miss them, and a missed one means a patient harmed by a drug interaction nobody flagged.

So the wall goes around the **architecture**, not the **rules**. Design the new service freely. Extract the rules from the old system, pin them with tests, and move them into the new one.

#### 1. Behaviour contract (draft for pharmacy and P&T to correct)

| Dependent | Outcome they could check |
|---|---|
| Patients | No order reaches them with a known clinically significant interaction that nobody saw and nobody consciously overrode. |
| Verifying pharmacists | Every new or changed order is checked against the patient's active meds before verification. The alert says severity, mechanism and what to do. Alerts are rare enough to be read rather than clicked through. |
| Prescribers and nurses | Checks finish within the order workflow's tolerance (needs measuring) and are available 24/7. If checking is down, everyone knows it is down; it never silently passes orders. |
| Pharmacy / P&T committee | A new local rule can be proposed, reviewed, tested and live within days. Every rule has an owner, a reason and a date. |
| Patient safety / risk | Every alert, override and override reason can be reconstructed for any order, for as long as records must be kept. The same inputs always give the same outputs. |
| Regulators / accreditors | Unknown: see the audit below. |
| IT | Nobody is a single point of failure. |

**Scope unknown:** does the module also check allergies, duplicate therapy, renal or hepatic dosing, pregnancy, or drug–food interactions? Find out by observing the module, not from its documentation.

#### 2. Assumption audit

| Assumption | Why it made sense ~2006 | What has changed | Today |
|---|---|---|---|
| Build interaction checking in-house | Commercial knowledge bases (First Databank, Medi-Span, Lexicomp, Micromedex) were costly and hard to integrate | Most major EHRs now embed one of these *(my assumption; check what your EHR licenses)* | **Unknown.** You may already pay for a base you aren't using. |
| The local tables are the knowledge | No alternative existed | Some of them may now duplicate a commercial base. Others encode local formulary choices, protocols or incidents no vendor knows about. | **Fence until proven otherwise.** Classify each rule. |
| Rules are written as code in a niche language | Normal practice then | Rules can be stored as data, versioned and reviewed | **Gone.** This is genuine residue. |
| One contractor maintains it | Cheap at the time | Now a severe bus-factor risk | **Gone.** This is the urgent risk. |
| Changes are slow | Partly the language, partly deliberate safety change control | Tooling can be fast; the review should stay | **Half holds.** Keep the review, lose the friction. |
| Integration is bespoke | No standards existed | HL7 FHIR and CDS Hooks exist *(as of my knowledge; check whether your EHR supports CDS Hooks)* | **Likely gone.** |
| No device regulation applies | Not considered then | FDA CDS guidance (2022), EU MDR in-house rules (Art. 5(5)) and similar may apply depending on jurisdiction and function | **Unknown.** Ask compliance or regulatory affairs before design. |
| *Your request:* "the spec can capture what it does" | n/a | n/a | **Doesn't hold** for accreted clinical rules. |

#### 3. Approaches

**A. Delete it: absorb into the EHR's native checking.** Turn on the EHR's licensed knowledge base and port the truly local rules as EHR customizations.
- *Why now:* EHR-embedded knowledge bases are mature.
- *Pros:* no service for you to own, and vendor updates come for free.
- *Cons:* licence cost, the vendor's change cycle, and customization limits that may not express your special cases. There is also a risk of more alert fatigue, because generic bases are noisy and your tables may exist partly to suppress noise.

**B. Move it: commercial base plus a thin local layer.** A licensed knowledge base handles standard interactions. Your service holds only the local additions and suppressions.
- *Why now:* knowledge-base APIs and CDS Hooks.
- *Pros:* a small surface to own.
- *Cons:* licence cost. You must work out which rules are local, but that job is useful anyway.

**C. Rebuild the shell, extract the knowledge.**
1. Record real inputs and outputs from production to build a golden test corpus.
2. Extract every rule into versioned data. Give each rule a provenance field (who, when, why), and ask pharmacists for the reasons.
3. Build a new engine behind a CDS Hooks or FHIR interface. It must reproduce the corpus exactly.
4. Run it in shadow mode alongside the old module. A pharmacist adjudicates every divergence.
- *Pros:* no knowledge lost, fast and safe changes afterwards, and the contractor dependency ends.
- *Cons:* the most work, and you own a safety-critical service indefinitely.

**Recommendation:** start with C's extraction, then decide between B and C. Once each rule is classified as *duplicates a commercial base*, *local suppression*, *local addition* or *unknown*, the choice usually makes itself. If most rules duplicate a vendor base you already license, go with B.

**What would change my mind:**
- Compliance says a new in-house engine is a regulated device. That pushes you hard toward A or B.
- Your EHR can't express the local rules. That pushes you toward C.

#### 4. Reconciliation (how to treat each difference found)

- **Residue (drop):** the niche language, the bespoke interfaces, the single maintainer.
- **Fence (keep and write into the contract):** every rule a pharmacist can explain, the human review step for rule changes, and any alert suppression that exists to fight alert fatigue.
- **Unknown (investigate):** any rule nobody can explain. Do not delete it. Mark it, keep its behaviour, and send it to P&T. Most of the value of this exercise sits in this bucket.

**Verdict:** rebuild part. Replace the shell. Extract and re-house the knowledge. Never re-derive it.

#### People and path

- **The contractor** is your most important person right now. Offer a paid, time-boxed engagement to document and help extract the rules. Don't frame it as being replaced.
- **Pharmacists** gain direct, reviewable ownership of their rules. They should sign off the contract before any design is shown.
- **Other people to involve:** P&T, patient safety, pharmacy informatics, compliance.

**First step (small, reversible, aimed at the riskiest unknown):**
- Have the contractor export or document the full rule inventory.
- Have pharmacists classify a random sample of about 50 rules into the four categories above.
- Find out from IT which interaction knowledge base your EHR already licenses.

You'll know it worked when you can estimate how much of the module is genuinely local, and how many rules nobody can explain.

**Later stages:**
1. Golden corpus captured (needs enough production volume to cover the rare rules).
2. Rules extracted with provenance, reviewed by P&T.
3. B-versus-C decision, with the regulatory answer in hand.
4. Engine passes 100% of the corpus.
5. Weeks of shadow mode with zero unadjudicated divergences.
6. Cutover with the old module on standby for rollback.
7. Decommission.

**Which approach should we prototype?** The cheapest proof is probably C's extraction on a single drug class: take its rules, rebuild them as data, and replay a week of real orders against both systems.
