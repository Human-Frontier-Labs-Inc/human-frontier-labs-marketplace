# Example: a nine-year-old reporting system

The same question, answered by Claude Opus 5.5 without this skill and with it. Both answers are unedited model output from the benchmark in `benchmarks/RESULTS.md`, and each is the middle-scoring answer of its group (17 and 34 out of 40). Facts and figures inside them were not checked; the with-skill answer marks its own.

Things to notice in the second answer: it states what each party must get before proposing anything; it dates each assumption and says what changed; it puts its own first instinct in the table and calls it a dated default; it offers approaches that differ in kind; and it ends by offering to build one.

This example was produced with version 1.0 of the skill, with tools off.

Contents: the question, the answer without the skill, the answer with the skill.

## The question

> We have an internal reporting setup that's about nine years old. Nightly cron jobs on one server run SQL against the production database, write CSV files, and email them to about 40 managers. Some managers paste them into their own spreadsheets. There are 130 report scripts, nobody knows which are still read, the person who wrote most of them left, and it breaks every time the schema changes. Leadership wants "a modern dashboard". What should we do?

## Without the skill

### Fix the foundation before choosing a dashboard

"A modern dashboard" names the visible part of the fix. Your actual problems are:

1. **Nobody knows what's used.** 130 reports with no owners.
2. **Reports are tightly coupled to the production schema**, so every change breaks them.
3. **There's no shared definition of metrics.** Managers' spreadsheets probably disagree with each other.
4. **Reporting runs against production**, which is a performance and risk issue.

If you put a BI tool on top of this as it is, you'll end up with 130 broken dashboards instead of 130 broken CSVs. Here's a phased approach.

#### Phase 0: Stabilize and get visibility (2–4 weeks)

- **Put every script in version control** today, along with the cron config. This costs little and helps a lot.
- **Catalog the reports.** For each one, record the name, schedule, recipients, tables touched, and last modified date. Much of this can be extracted with a script that parses the SQL for table names.
- **Measure actual usage.** Email gives you almost no signal, so try these:
  - Replace the attachment with a link to the file on an internal share, S3, or similar that has access logs. After a month you'll know what's opened.
  - Ask the 40 managers directly: "Which of these do you use, and what decision does it inform?"
  - For reports with no evidence of use, run a scream test: stop sending them and see who complains. Keep the script so you can restore it.
- **Point the jobs at a read replica** instead of the primary, if you don't already.

Expect 40–70% of the reports to be dead or duplicates. That's normal, and it's your biggest win.

#### Phase 1: Build a reporting layer between production and reports

This is what ends the breakage on schema changes.

- **Replicate production into a reporting store.** Options include a Postgres replica, a warehouse like BigQuery, Snowflake, Redshift or ClickHouse, or even DuckDB on Parquet if your volumes are modest. Pick based on your data size and existing cloud setup, not hype.
- **Build modeled tables with a transformation tool** like dbt or SQLMesh. Examples are `orders`, `customers`, and `daily_revenue`, with clear, documented definitions.
  - Reports query the models, never the raw production tables.
  - When the app schema changes, you fix one model and all downstream reports keep working.
  - Add tests (not-null, uniqueness, row-count sanity) and run them in CI. Ideally, also run them when app developers change the schema, so they find out *before* deploying.
- **Write down metric definitions** as you go, such as what "active customer" or "revenue" means. Resolving the disagreements between managers' spreadsheets is often the most valuable output of the whole project.

#### Phase 2: Pick a BI tool and migrate by value

- **Tool choice** depends on budget and ecosystem:
  - **Metabase** or **Apache Superset**: cheap or open source, fast to adopt, good for this scale.
  - **Power BI**: often the default if you're a Microsoft shop.
  - **Looker** or **Tableau**: more governance and polish, at higher cost.

  For 40 internal users, start with something simple. The modeling layer matters more than the tool.
- **Migrate the surviving reports in priority order.** Rebuild each one against the models, validate its numbers against the old CSV for a few cycles, then retire the old script.
- **Consolidate instead of porting one-to-one.** Five reports showing sales by region at different cuts become one filterable dashboard.
- **Don't take exports away.** Managers who paste into spreadsheets have workflows built on that. Keep scheduled emailed exports (most BI tools do this) or offer a live connection from Excel or Google Sheets to the models. Over time, find out what they compute in their spreadsheets and build it in.

#### Phase 3: Governance so this doesn't happen again

- **Every dashboard has a named owner and a stated purpose.**
- **Clean up regularly.** Each quarter, review usage stats from the BI tool and archive anything unviewed for 90 days.
- **All SQL and models live in git** with review, not on one person's server.
- **Make sure at least two people** understand the pipeline.

#### What to tell leadership

> "We'll deliver a dashboard platform, but first we'll spend roughly a month finding out which of the 130 reports matter, and a couple of months building a reporting layer so changes to the app stop breaking reports. The first dashboards will cover the top 5–10 most-used reports, and the rest will follow in priority order. The old system keeps running until each piece is replaced."

Show something visible early to keep support. Once the first couple of models exist, pick the single most-used report and ship it as a dashboard, even while the rest of Phase 1 continues.

#### Pitfalls to avoid

- **Big-bang replacement.** Run old and new side by side and retire scripts one at a time.
- **Porting all 130 reports faithfully.** You'd be rebuilding years of accumulated cruft.
- **Pointing the BI tool directly at production tables.** You'd recreate the schema-fragility problem in a new tool.
- **Building dashboards nobody asked for.** Start from "what decision does this support?"

If you share rough details (database type, data volume, cloud or on-prem, budget, and team size), I can make the tool recommendations concrete. I can also help write a script that inventories the 130 reports and extracts the tables each one depends on.


## With the skill

### Clean Room: the nightly reporting setup

**Short answer:** Don't build "a modern dashboard" yet. That request names a tool, not an outcome. If you build it on the same 130 queries, it inherits every problem you have today. First find out which reports anyone actually uses, then rebuild only those on a layer that doesn't break when the schema changes. Deliver the results where managers already work, which is evidently spreadsheets and email, with dashboards for those who want them.

Everything below comes from your description. Your working directory is empty, so I haven't seen the scripts, the schema or the recipient list. Tool and market claims are my assumptions as of mid-2026 and are labelled.

---

#### 1. Behaviour contract

These are outcomes each party could check, written without reference to cron, CSV or SQL.

| Party | What they must get |
|---|---|
| **Managers (~40)** | The figures they act on, at the cadence their decisions need, correct and consistent with what colleagues see. In a form they can filter, combine and reuse without retyping. Delivered without having to remember to go and look, where that matters to them. |
| **Leadership** | One agreed set of headline numbers that nobody argues about the definition of, available at a glance. |
| **Engineering / production DB** | Reporting never slows production. Schema changes are never blocked by reporting and never silently break it. Breakage shows up before release, not at 2 a.m. |
| **Whoever maintains it** | Any report can be understood, changed or retired by someone other than its author. There is a record of what exists, who receives it, and whether it is used. |
| **Security / legal** | Each person sees only data they're entitled to. Sensitive data isn't scattered in mailboxes and local files. Access can be revoked. |
| **Downstream systems (unknown)** | Any process that ingests these files keeps receiving them in the format it expects, or is deliberately migrated. |
| **Finance / regulatory (unknown)** | Any figure that must be reproducible "as of" a point in time stays reproducible. |

**Gap:** I can't yet write the managers' line concretely, because nobody knows which reports matter. That gap is the main thing to close first.

#### 2. Assumption audit

| Assumption | Decided when, and why it made sense then | What has changed since | Today |
|---|---|---|---|
| Run SQL directly against production | ~2017. No warehouse, no budget, small data, one developer. | Read replicas and managed analytic databases are cheap at small scale *(my assumption, check pricing for your DB engine)*. | **Gone**, unless DB load is truly trivial |
| Nightly batch | Queries were expensive, so they ran in the overnight quiet window. | Compute is cheap and replicas remove the load concern. | **Mostly gone.** Possible fence: end-of-day snapshot semantics |
| One SQL script per report, written by hand | One person, fastest path, each request handled bespoke. | Shared, tested metric definitions are now standard practice. | **Gone** as structure. The *business rules inside* the SQL are knowledge, so keep them |
| Reports reference raw tables directly | No modelling layer existed. This is why every schema change breaks things. | Schema tests in CI and a modelled layer decouple the two. | **Gone** |
| CSV attachment | Universal, opens in Excel, no portal needed. | Live spreadsheet connections and links exist. Attachments are a data-leak surface. | **Unknown.** Fence if machines consume the files |
| Email push | Managers live in their inbox and won't visit a portal. | The *belief* still largely holds: dashboards nobody is pushed to go unread. | **Holds.** Keep push, change the payload |
| A report once requested is needed forever | No cost to keep, no owner to review. | Maintenance cost is now visible (it breaks constantly) and usage can be measured. | **Gone** |
| One person owns reporting as a side job | Typical for 2017-era small teams. | That person left, and the bus factor proved real. | **Gone** |
| Emailing business data around is acceptable | Pre-GDPR-era norms *(jurisdiction unknown)*. | Privacy expectations are stricter everywhere. | **Unknown.** Depends on what's in the files |
| Managers paste CSVs into their own spreadsheets | A workaround, because reports didn't give them what they needed. | Not a change but a *signal*: their spreadsheets are the real requirements document. | **Holds as a need.** The paste is residue |
| **The request itself:** "a modern dashboard" | Current belief that dashboards equal modern reporting. | Dashboard sprawl reproduces the 130-report problem in a new tool. | **Unknown.** Ask what decisions it should support |
| **My first instinct:** ingestion tool + cloud warehouse + dbt + BI tool | The "modern data stack" default, ~2021–23, the version I've seen most. | Trend toward smaller setups (Postgres replica or DuckDB plus a transformation layer), semantic layers, and LLM query assistants on top *(my knowledge, unverified, as of mid-2026)*. | **Dated default.** Size to your data, which may need far less |

**Biggest unknowns, and who settles them:**
- Which of the 130 reports are read: the recipient list, mail logs and the managers themselves.
- Whether any CSVs feed other systems: whoever runs finance and ops integrations.
- Whether any reports are regulatory or audit artefacts: finance or compliance.
- Database engine and size: your DBA.

#### 3. Clean designs

I can't spawn an isolated subagent here, so I designed from the contract and the "today" column. Then I checked that each component kept from the old setup traces to a contract line.

**A. Delete most of it.** Inventory all 130 scripts, measure use, and retire what nobody reads after warning recipients that anything can be restored within a day.
- **Why now:** the author has left, so nobody can defend a report from memory. Usage is cheap to measure.
- **Pros:** Fastest and cheapest. Shrinks everything that follows. Some unmeasured but likely large share of the 130 probably goes *(assumption)*.
- **Cons:** Doesn't fix schema breakage or production load for the survivors. Alone it is a cleanup, not a fix.

**B. Move it into the spreadsheets.** Managers already rebuild these numbers in spreadsheets, so meet them there. Give them governed, live-connected sheets fed from a curated dataset, refreshed automatically, with no pasting.
- **Why now:** live database and warehouse connectors for Excel and Google Sheets are mature *(assumption, verify against your tooling)*.
- **Pros:** Matches existing behaviour, so adoption is likely. Removes the paste step and the stale copies.
- **Cons:** Still needs the curated layer from C underneath. Spreadsheet logic can drift again unless the definitions live upstream.

**C. Rebuild the shell.**
- A read replica or small analytic database, so production is never touched.
- One modelling layer that defines the ~20–40 metrics that actually survive A *(a guess, A will tell you the real count)*.
- Tests in CI so a schema change fails in development, not overnight.
- Delivery three ways: dashboards for leadership, scheduled email digests with links for push, and spreadsheet connections for the power users.
- **Why now:** managed replicas, cheap analytic compute and schema-testing tooling make this a small-team job, which it wasn't in 2017.
- **Pros:** Meets every contract line. Ends the 2 a.m. breakage. Removes the dependency on the departed author.
- **Cons:** Real work, likely weeks to a few months for one or two people *(assumption)*. Needs an ongoing owner.

**D. The standard fix: a dashboard tool pointed at the same 130 queries.**
- **Pros:** Quick visible win, and it gives leadership exactly what they asked for.
- **Cons:** It keeps every "gone" row in the audit. It still hits production, still breaks on schema changes, still has nobody who knows which reports matter, and now adds a tool licence. **Not recommended.**

An LLM "ask your data" layer is plausible later, on top of C. Without agreed metric definitions it will confidently produce inconsistent numbers, so it comes after C, not instead of it.

**Recommendation: A, then C, delivered partly as B.**
- **What it overturns:** the assumption that every requested report is a permanent, hand-written query against production.
- **What overturned it:** usage is measurable, and a tested modelling layer is now cheap enough for a small team.

**What would change my mind:**
- If measurement shows nearly all 130 reports are actively used, lead with B and a heavier C.
- If very few survive, A plus a read replica may be enough, and you can skip most of C.
- If regulated reports turn up, ring-fence them unchanged (see below).

#### 4. Reconciliation

| Difference | Verdict |
|---|---|
| Production queries → replica | **Residue.** Drop |
| Nightly → fresher data | **Residue**, but **fence** any report that needs an end-of-day snapshot (finance balances, for example). Keep "as of" semantics for those |
| 130 scripts → shared models | **Residue** as structure. The **business rules** in the SQL (what counts as "active", which orders are excluded) are knowledge. Extract them, pin them with old-vs-new comparison tests, and run both in parallel until the numbers match |
| CSV attachments | **Unknown.** Keep exactly as-is for any machine consumer until migrated |
| Email push | **Fence.** Keep push and change the payload to links or digests |
| Per-manager bespoke reports | **Unknown** until usage data arrives |

**Verdict: rebuild part.** Delete the unused, rebuild the delivery and data layer, and preserve the business logic and any regulated outputs exactly.

#### People and path

- **Agree on the contract first.** Ask leadership what decisions the dashboard should support before anyone demos a tool. That turns "a modern dashboard" into a list of outcomes everyone can sign.
- **Managers** lose their bespoke CSVs. In return they get live numbers and no pasting.
- **Engineering** loses nothing and gains freedom to change the schema.
- **Credit the old system.** It ran for nine years on one server with one author. Under 2017 conditions, that was the right call.

**First step (one to two weeks, fully reversible):**
1. Build an inventory from the cron table: each script, its recipients, its last modification date, and the tables it touches.
2. Pull mail logs where available.
3. Send managers a short survey listing *their* reports, asking "used weekly / sometimes / never / what do you do with it?" and asking for a copy of any spreadsheet they paste into.

**How you'll know it worked:** every one of the 130 reports is marked used, unused or unknown, and each has a named human answer.

**Next stages:**
1. **Scream test.** Pause the "unused" reports in batches, with restore promised within 24 hours. Start only once the inventory is complete and recipients have been warned.
2. **Stand up the replica and model the top metrics.** Start once the surviving list is stable. Run in parallel with the old CSVs until the diffs are zero.
3. **Switch delivery** to dashboards, digests and live sheets per audience. Start once the parallel run has been clean for a few weeks.
4. **Decommission the cron server.** Start once no report has been restored or complained about for a full reporting cycle (monthly or quarterly).

---

**Which approach would you like to prototype?** My suggestion is the inventory: I can write a script that parses the crontab and the 130 SQL files into a table of report, recipients, tables touched and last modified date. It's the cheapest way to settle the biggest unknown. Alternatively, I could take one heavily pasted report and rebuild it as a tested model, to check that the numbers match the old CSV exactly.
