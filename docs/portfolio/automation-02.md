# Automation 2 — Daily shop-data intake · *scheduled*

**Weeks 5–7 · built 16 November 2026** · Make, team *CCT APP*, folder *Scaling · course
automations* · **status: built, inactive, not yet run.** The scenario and the app side exist; the
first run waits for the app to be reachable from Make (a tunnel or the Week 10 deployment) and for
Carlos to resume the automations.

Every morning, each client store's sales data for the previous day (orders, refunds, sessions and
ad spend) is loaded into the app, so that the growth-system dashboard, the action results and the
alerts in automation 3 always work on yesterday's numbers. The stores and their data are fictional:
the "export" is a Google Sheet produced by `scripts/export_shop_feed.py` from the same generator as
the demo database.

> **Who wrote what.** The scenario, the app side and this description were produced with Claude
> Code. The ✍️ parts are Carlos's.

---

## 1 · The business problem

**What is done by hand today:** someone downloads each store's daily export, checks it looks
complete, and copies it into the reporting tool, store by store; on a busy day it is skipped and
the numbers fall behind.

| | |
|---|---|
| Who does it | ✍️ |
| How often | ✍️ *daily, per store* |
| How long it takes | ✍️ |
| What goes wrong today | ✍️ *e.g. days missed, a half-copied file* |

**Why a schedule.** The data arrives in daily batches at a known time; nothing is gained by reacting
faster. A fixed run at 06:00 loads yesterday before anyone opens the dashboard.

## 2 · Architecture

```mermaid
flowchart LR
    T([Every day 06:00]) --> A1[1 · App: which day does<br/>each store need next?<br/>signed GET /api/clients]
    A1 --> A2[2 · One store at a time]
    A2 --> F{Store is behind?}
    F -->|no| X([next store])
    F -->|yes| A3[3 · One missing day at a time,<br/>oldest first, max 31]
    A3 --> A5[5 · That day's export row<br/>Google Sheet]
    A5 --> A6[6 · Batch body, exactly<br/>as exported + control totals]
    A6 --> A7[7 · Send the batch<br/>signed POST /api/events]
    A7 --> R{8 · App's answer}
    R -->|201 accepted / 200 duplicate| L1[9 · Run log]
    R -->|refused 4xx| L2[10 · Run log: refused] --> M[11 · Email the team<br/>with the app's reason]
    A1 -.->|error| E1[Log + email the team,<br/>stop the run as failed]
    A7 -.->|error| E2[Log + email the team,<br/>skip this day, go on]
    A7 --> APP[(App: whole batch<br/>accepted or refused)]
    APP -->|accepted| OUT[outbox: data.loaded] --> A3x([Automation 3])
```

**The app decides, Make only carries.** The app says which day each store needs next
(`days_behind`, at most 31 per run, oldest first), checks every batch against the export's own
control totals (number of order rows and revenue) and accepts or refuses the **whole** batch. A
refused batch frees its `external_id`, so the corrected row is resent under the same id the next
day (decided 4 November). An accepted batch puts a `data.loaded` announcement in the app's outbox,
which starts automation 3.

## 3 · The build

| # | Module | What it does |
|---|---|---|
| 1 | HTTP GET `/api/clients` | Signed request (header `X-Automation: shop_intake`, HMAC-SHA256 of the path) |
| 2 | Iterator | One store at a time |
| 3 | Repeater, filter "store is behind" | One missing day at a time, oldest first |
| 4 | Set variable | The day to load |
| 5 | Google Sheets, search rows | That store's row for that day in the feed Sheet |
| 6 | Set variable | The batch body, copied unchanged from the export, with its control totals |
| 7 | HTTP POST `/api/events` | Signed with the shop-intake secret; does not stop on an HTTP error, so the router can read the app's answer |
| 8 | Router | Accepted or duplicate → log; refused → log and email |
| 9–11 | Google Sheets add row, Gmail | Run log and the team email |
| E | Error routes on 1 and 7 | Log the failure, email the team; at 1 the run stops as failed, at 7 that day is skipped and the next run retries it |

Systems: Make, Google Sheets (feed and run log), Gmail, the app's signed API.

## 4 · Three failure answers

**What if it fires twice?** The app keeps one accepted batch per `external_id`; a second copy of an
accepted batch is answered 200 "duplicate" and logged, and nothing is written twice. Two copies
arriving at the same moment are also answered "duplicate" (review fix B, 2 November).

**What if a step fails halfway?** A batch is one transaction in the app: either all its rows are
written or none. If sending fails (network, timeout), that day is logged and emailed, and the next
run asks the app again, which still reports the day as missing. If the app refuses the batch
(control totals do not match, malformed rows), nothing is written and the team gets the app's
reason by email.

**What data crosses a third party, and is any of it personal?** The batch holds fictional orders
with **pseudonymous customer references**, no names or emails. It passes through Google Sheets and
Make (EU zone; Make keeps run data for the plan's log retention, 30 days on Pro). Pseudonymous data
is still personal data under GDPR if it can be linked back to a person by someone who holds the
key, which is why the generator never creates that key (spec v2 §3).

**Credentials.** One secret for this automation only (`shop_intake`), which can send shop data and
read the client list, nothing else. It is stored in a Make team variable, which Make does not
encrypt (decision of 16–17 November; the reasoning is in `automation-strategy.md`).

## 5 · Known weak points (facts)

- The error emails (E, step 11) go through the same Gmail connection as the rest of Make. If that
  connection loses its permissions, the email fails too; the run-log row, written first through
  the Google Sheets connection, would still record it. Automation 1 showed this pattern on
  14 November.
- If the Sheet has no row for a day, step 6 builds an incomplete body and the app refuses it with
  "body is not JSON" (400), not "row missing", so the team email does not say what is actually
  wrong.
- Untested until the first run: that Make's `sha256(…; "hex"; key)` produces the same signature as
  the app, that the Sheet search finds each day, and whether the key shows in Make's execution log.

## 6 · Runs

Not run yet. ✍️ *Evidence to add after the first run: screenshot of the scenario, one successful
run, one refused batch (for example a control total changed by hand in a copy of the row), and the
run-log rows.*
