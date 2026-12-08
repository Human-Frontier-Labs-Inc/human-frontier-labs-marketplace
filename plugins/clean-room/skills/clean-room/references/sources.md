# Sources

Where each idea in the skill comes from. Each linked page was opened on 2026-12-08. The books named here (Christensen and Raynor, Brooks, Ackoff) were not opened; they are cited through the linked pages.

## The name and the wall

- **Clean-room design.** One team examines a system and writes a specification of what it does, the specification is reviewed for protected material, and a second team with no exposure to the original builds from it. <https://en.wikipedia.org/wiki/Clean-room_design>
- **IBM PC BIOS.** Compaq shipped a BIOS written from scratch as a clean-room workalike; Phoenix Technologies released its own in May 1984 and licensed it to other manufacturers. <https://en.wikipedia.org/wiki/Compaq_Portable>, <https://en.wikipedia.org/wiki/Phoenix_Technologies>
- **Why it is lawful.** Baker v. Selden, 101 U.S. 99 (decided 1880): copyright in a book does not extend to the system it describes. <https://en.wikipedia.org/wiki/Baker_v._Selden>. Sega v. Accolade (9th Cir. 1992) and Sony v. Connectix (9th Cir. 2000): reverse engineering to reach unprotected functional elements can be fair use. <https://en.wikipedia.org/wiki/Sega_v._Accolade>, <https://en.wikipedia.org/wiki/Sony_Computer_Entertainment,_Inc._v._Connectix_Corp.>
- **Not the same thing:** "Cleanroom software engineering" (Mills, Dyer, Linger, IEEE Software, 1987) is a defect-prevention method named after semiconductor cleanrooms. <https://en.wikipedia.org/wiki/Cleanroom_software_engineering>

## Why the specification has to be audited

- AWS, "From spec to rewrite": a builder agent walled off from the source reproduced its inputs and did not challenge them. <https://builder.aws.com/content/3FzioZjMSmiU7hqSOC5cmzysRv1/from-spec-to-rewrite-can-an-agent-rebuild-a-monolith-from-its-documentation>
- Thoughtworks, AI-assisted migration lessons: a specification can carry a legacy bug or an outdated rule forward. <https://thoughtworks.com/insights/articles/ai-assisted-migration-lessons>

## Behaviour before implementation

- **Aristotle.** Demonstration has to rest on premises that are primary and not themselves demonstrated (Posterior Analytics I.2-3); knowledge of a subject comes from grasping its principles (Physics I.1). <https://plato.stanford.edu/entries/aristotle-logic/>, <http://classics.mit.edu/Aristotle/physics.1.i.html>
- **Outcome-driven innovation** (Anthony Ulwick): capture what the customer is trying to get done in terms that name no solution. <https://en.wikipedia.org/wiki/Outcome-Driven_Innovation>. Popularised as "jobs to be done" by Christensen and Raynor, The Innovator's Solution (2003).
- **Marketing Myopia** (Theodore Levitt, Harvard Business Review, 1960): firms define themselves by their product when they should define themselves by the customer need. <https://en.wikipedia.org/wiki/Marketing_Myopia>. The line about buying a quarter-inch hole, not a quarter-inch drill, is often credited to Levitt; he credited Leo McGivena, and it appears in a 1942 advertisement. <https://quoteinvestigator.com/2019/03/23/drill/>

## Dated assumptions

- **Michael Hammer**, "Reengineering Work: Don't Automate, Obliterate", Harvard Business Review, July-August 1990: processes carry designs from an earlier environment; redesign them for what technology now permits. <https://hbr.org/1990/07/reengineering-work-dont-automate-obliterate> (summary read: <https://zimmer.csufresno.edu/~sasanr/Teaching-Material/MIS/SD-Mgt-Issues/summary-don%27t-automate-obliterate.htm>)
- **Descartes**, Discourse on the Method (1637), rule 1: accept nothing as true without evident knowledge of it; rule 4: enumerate so completely that nothing is left out. <https://plato.stanford.edu/entries/descartes-method/>

## Designing as if the old version were gone

- **Russell Ackoff, idealized design.** At Bell Labs in 1951 the staff were told the telephone system had been destroyed and were asked to design its replacement, limited only by what was technologically feasible and operationally viable. Book: Ackoff, Magidson and Addison, Idealized Design (Wharton School Publishing, 2006). <https://knowledge.wharton.upenn.edu/podcast/knowledge-at-wharton-podcast/idealized-design-how-bell-labs-imagined-and-created-the-telephone-system-of-the-future/>
- **Zero-based redesign.** Peter Pyhrr, "Zero-base Budgeting", Harvard Business Review, 1970 <https://en.wikipedia.org/wiki/Peter_Pyhrr>; Bain on zero-based redesign <https://www.bain.com/insights/radical-change-through-zero-based-redesign/>

## What not to throw away

- **G. K. Chesterton**, The Thing (1929), "The Drift from Domesticity": "If you don't see the use of it, I certainly won't let you clear it away." <https://www.chesterton.org/taking-a-fence-down/>
- **Joel Spolsky**, "Things You Should Never Do, Part I" (2000): old code encodes fixes for real problems; rewriting from scratch throws them away. <https://www.joelonsoftware.com/2000/04/06/things-you-should-never-do-part-i/>
- **Fred Brooks**, The Mythical Man-Month (1975), the second-system effect. <https://en.wikipedia.org/wiki/Second-system_effect>

## People

- Hammer later said of the human side of reengineering, "I wasn't smart enough about that", in a 1996 Wall Street Journal interview quoted by Davenport and Prusak, "Reengineering Revisited", Computerworld, 23 June 2003. The same piece adds that reengineering also underestimated how slow and expensive it is. <https://www.computerworld.com/article/1726087/reengineering-revisited.html>

## What this skill adds

A search on 2026-12-08 found each ingredient above taught separately, and did not find them combined: the wall used to keep inherited assumptions out (not copied expression) in work that is not software, an audit of the specification itself, and failure conditions stated as part of the method. A search cannot prove absence.
