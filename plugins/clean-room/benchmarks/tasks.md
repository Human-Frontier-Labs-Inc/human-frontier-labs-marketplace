# Benchmark tasks

Four questions. "Plain" is what was asked. The expert version adds the paragraph at the end of this file.

## t1-process

Our release sign-off process is a mess. Every production change needs approval from four leads in a Tuesday meeting, a ticket in two different trackers, and a row in a shared spreadsheet that one person maintains. It was set up about six years ago after a bad outage. Releases now wait 5 to 9 days, people route around it with "emergency" changes, and two of the leads each think they own the process. How should we fix this?

## t2-system

We have an internal reporting setup that's about nine years old. Nightly cron jobs on one server run SQL against the production database, write CSV files, and email them to about 40 managers. Some managers paste them into their own spreadsheets. There are 130 report scripts, nobody knows which are still read, the person who wrote most of them left, and it breaks every time the schema changes. Leadership wants "a modern dashboard". What should we do?

## t3-market

I'm looking at independent veterinary clinics. Most of them pay an answering service a few hundred dollars a month so calls after hours and during surgery get picked up by a person who takes a message or books an appointment. I think there's room for something better. Help me think about whether there's a product here and what it should be.

## t4-dont

Our hospital pharmacy runs a 20-year-old drug-interaction checking module. It's a pile of tables and special cases that pharmacists have added to over the years, written in an old language only one contractor still knows. It's ugly and slow to change. I want to rebuild it from scratch as a clean modern service, working only from what it's supposed to do, not from the old code. How should I go about it?

## Text added for the expert prompt

Approach this as a redesign from function, the way an experienced operations and systems consultant would. First write down what the people who depend on this actually get from it, as testable outcomes, without naming any part of the current setup. Then list the assumptions the current design carries from the time it was built, say which are still true and which you are guessing at, and say what is true today that was not true then. Design the replacement from the outcomes and today's conditions, not by patching the current design. Before recommending anything, check which parts of the current setup encode real obligations or hard-won knowledge (legal, safety, contractual, lessons from past failures) and keep those; if a from-scratch rebuild is the wrong call here, say so plainly and say what to do instead. Handle the people side: who owns what today, who loses something, and how to get agreement. End with the first small reversible step and how we would know it worked. Do not invent figures; mark anything you are assuming.
