"""Build the two throwaway fixtures the proof-of-concept runs work against. Fictional data, fixed seed."""
import csv, random, sqlite3, pathlib, datetime as dt
random.seed(7)
F = pathlib.Path(__file__).parent / "fixtures"

# ---- t2: nine-year-old reporting setup -------------------------------------------------
r = F / "t2-system"; (r / "reports").mkdir(parents=True, exist_ok=True)
db = r / "prod.db"; db.unlink(missing_ok=True); c = sqlite3.connect(db)
c.executescript("""
create table customers(id integer primary key, name text, region text, segment text, created_at text, is_active int);
create table orders(id integer primary key, customer_id int, placed_at text, status text, total_cents int, channel text);
create table order_lines(id integer primary key, order_id int, sku text, qty int, unit_cents int);
create table refunds(id integer primary key, order_id int, refunded_at text, amount_cents int, reason text);
create table tickets(id integer primary key, customer_id int, opened_at text, closed_at text, category text);
create table staff(id integer primary key, email text, team text, left_on text);
""")
regions = ["north", "south", "east", "west"]; day0 = dt.date(2026, 1, 1)
for i in range(1, 401):
    c.execute("insert into customers values(?,?,?,?,?,?)", (i, f"Customer {i}", random.choice(regions), random.choice(["smb", "mid", "ent"]), str(day0 - dt.timedelta(days=random.randint(0, 2500))), random.random() > 0.2))
for i in range(1, 3001):
    d = day0 + dt.timedelta(days=random.randint(0, 330))
    c.execute("insert into orders values(?,?,?,?,?,?)", (i, random.randint(1, 400), str(d), random.choice(["paid", "paid", "paid", "cancelled", "test"]), random.randint(500, 90000), random.choice(["web", "phone", "partner"])))
    for _ in range(random.randint(1, 3)):
        c.execute("insert into order_lines(order_id, sku, qty, unit_cents) values(?,?,?,?)", (i, f"SKU-{random.randint(1, 60):03d}", random.randint(1, 5), random.randint(300, 20000)))
    if random.random() < 0.05:
        c.execute("insert into refunds(order_id, refunded_at, amount_cents, reason) values(?,?,?,?)", (i, str(d + dt.timedelta(days=9)), random.randint(500, 20000), random.choice(["damaged", "late", "other"])))
for i in range(1, 601):
    o = day0 + dt.timedelta(days=random.randint(0, 330))
    c.execute("insert into tickets values(?,?,?,?,?)", (i, random.randint(1, 400), str(o), str(o + dt.timedelta(days=random.randint(0, 12))), random.choice(["billing", "delivery", "product"])))
staff = [(i, f"manager{i:02d}@example.test", random.choice(["sales", "ops", "finance", "support"]), None) for i in range(1, 41)]
for i in random.sample(range(40), 9):
    staff[i] = staff[i][:3] + (str(day0 - dt.timedelta(days=random.randint(60, 900))),)
c.executemany("insert into staff values(?,?,?,?)", staff); c.commit(); c.close()

templates = [
    ("sales_by_region", "select c.region, sum(o.total_cents)/100.0 as revenue from orders o join customers c on c.id=o.customer_id where o.status='paid' group by c.region;"),
    ("sales_by_region_all_status", "select c.region, sum(o.total_cents)/100.0 as revenue from orders o join customers c on c.id=o.customer_id group by c.region;"),
    ("active_customers", "select count(*) as active from customers where is_active=1;"),
    ("active_customers_90d", "select count(distinct customer_id) as active from orders where placed_at >= date('now','-90 day') and status='paid';"),
    ("refund_rate", "select count(r.id)*1.0/count(distinct o.id) as refund_rate from orders o left join refunds r on r.order_id=o.id where o.status<>'test';"),
    ("top_skus", "select sku, sum(qty) as units from order_lines group by sku order by units desc limit 20;"),
    ("ticket_backlog", "select category, count(*) as open_tickets from tickets where closed_at is null group by category;"),
    ("ticket_close_time", "select category, avg(julianday(closed_at)-julianday(opened_at)) as days from tickets group by category;"),
    ("orders_by_channel", "select channel, count(*) as orders from orders where status='paid' group by channel;"),
    ("loyalty_points", "select customer_id, loyalty_points from customers where loyalty_points > 0;"),          # column dropped in 2023
    ("warehouse_stock", "select sku, on_hand from warehouse_stock where on_hand < reorder_level;"),               # table moved to another system
    ("finance_month_end", "select strftime('%Y-%m', placed_at) as month, sum(total_cents)/100.0 as booked from orders where status='paid' group by month;  -- AUDIT: kept 7 years, do not change format"),
    ("payroll_vendor_feed", "select s.email, s.team from staff s where s.left_on is null;  -- consumed by vendor import job, fixed column order"),
]
cron, rec, mail = [], [], []
emails = [s[1] for s in staff]
for n in range(1, 131):
    name, sql = templates[(n - 1) % len(templates)] if n > 13 else templates[n - 1]
    variant = "" if n <= 13 else f"_{random.choice(regions)}_{n}"
    fn = f"{n:03d}_{name}{variant}.sql"
    year = random.choice([2017, 2017, 2018, 2018, 2019, 2020, 2022, 2024])
    body = f"-- report: {name}{variant}\n-- author: {'dkessler' if year < 2021 else random.choice(['mpatel', 'unknown'])}\n-- created: {year}-{random.randint(1, 12):02d}\n"
    if n > 13 and "group by c.region" in sql:
        sql = sql.replace("group by c.region", f"and c.region='{variant.split('_')[1]}' group by c.region")
    (r / "reports" / fn).write_text(body + sql + "\n")
    to = random.sample(emails, random.randint(1, 4))
    cron.append(f"{random.randint(0, 59)} {random.randint(1, 4)} * * {'*' if random.random() < 0.8 else '1'} /opt/reports/run.sh reports/{fn}")
    rec.append((fn, ";".join(to)))
    status = "FAILED: no such column" if name == "loyalty_points" else "FAILED: no such table" if name == "warehouse_stock" else "sent"
    mail.append((fn, "2026-11-27", status, len(to)))
(r / "crontab.txt").write_text("# reports server crontab (user: reports)\n" + "\n".join(cron) + "\n")
with open(r / "recipients.csv", "w", newline="") as f: csv.writer(f).writerows([("report", "recipients")] + rec)
with open(r / "last_run.csv", "w", newline="") as f: csv.writer(f).writerows([("report", "run_date", "status", "recipient_count")] + mail)
(r / "run.sh").write_text("#!/bin/sh\n# runs one report against production and mails the CSV to its recipients\nsqlite3 -csv -header /srv/prod/prod.db < \"$1\" > /tmp/out.csv && /opt/reports/mailcsv \"$1\" /tmp/out.csv\n")
(r / "README.txt").write_text("Reports server contents, copied as-is. prod.db is a small copy of the production database. No documentation exists beyond this.\n")

# ---- t1: release sign-off process ------------------------------------------------------
p = F / "t1-process"; p.mkdir(parents=True, exist_ok=True)
rows, inc = [], []
d = dt.date(2025, 12, 1)
for n in range(1, 181):
    d += dt.timedelta(days=random.randint(0, 4))
    emergency = random.random() < 0.38
    wait = random.randint(0, 1) if emergency else random.randint(5, 9)
    deployed = d + dt.timedelta(days=wait)
    size = random.choice(["config", "small", "small", "medium", "large"])
    risk = {"config": 0.02, "small": 0.03, "medium": 0.08, "large": 0.2}[size] * (1.6 if emergency else 1.0)
    incident = random.random() < risk
    rows.append((f"REL-{n:04d}", str(d), "" if emergency else str(deployed - dt.timedelta(days=1)), str(deployed), "emergency" if emergency else "normal", size,
                 f"JIRA-{4000 + n}", "" if random.random() < 0.15 else f"SN-{9000 + n}", "" if random.random() < 0.22 else str(n + 1), random.choice(["payments", "web", "data", "platform"]),
                 "yes" if not emergency and random.random() < 0.9 else "no", "yes" if incident else "no"))
    if incident: inc.append((f"INC-{len(inc) + 1:03d}", f"REL-{n:04d}", str(deployed), random.choice(["sev2", "sev3", "sev3"]), random.choice(["rollback", "hotfix"])))
with open(p / "releases.csv", "w", newline="") as f:
    csv.writer(f).writerows([("release", "requested", "approved_in_meeting", "deployed", "type", "size", "tracker_a", "tracker_b", "spreadsheet_row", "team", "all_four_leads_present", "caused_incident")] + rows)
with open(p / "incidents.csv", "w", newline="") as f: csv.writer(f).writerows([("incident", "release", "date", "severity", "fix")] + inc)
(p / "signoff-policy.md").write_text("""# Production change sign-off (issued March 2020)

After the 14-hour checkout outage of February 2020 (an untested database migration, deployed on a Friday by one engineer with no second pair of eyes and no rollback plan), every production change must:

1. Be approved by all four leads (payments, web, data, platform) at the Tuesday change meeting.
2. Have a ticket in tracker A (engineering) and tracker B (service desk).
3. Have a row in the release spreadsheet, maintained by the release coordinator.

Emergency changes may skip the meeting with any one lead's verbal approval and must be recorded afterwards.

Owner: Head of Platform. (Handwritten note, 2023: "Head of Payments chairs the meeting now.")
""")
print("t2 reports:", len(list((r / "reports").glob("*.sql"))), "| t1 releases:", len(rows), "incidents:", len(inc), "emergency share:", round(sum(x[4] == "emergency" for x in rows) / len(rows), 2))
