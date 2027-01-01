# Automation 2 — Daily shop-data intake · *scheduled*

**Weeks 5–7 · built 16 November 2026** · Make, team *CCT APP*, folder *Scaling · course
automations* · **status: built, inactive; first run 13 December 2026** (failed, fixed, then
passed; see §6). The schedule stays off until the app has a fixed address (Week 10 deployment);
until then it is run by hand through a tunnel.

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
| Who does it | agency operations (the *Admin* role) |
| How often | one load per store and day, for the 3 stores; weekend days are loaded on Monday *(assumed)* |
| How long it takes | about 10 minutes of active work per load *(assumed)* |
| What goes wrong today | days missed, incomplete files, and totals that do not match the export *(assumed)* |
| How it is noticed | by comparing the number of orders and the revenue with the export's totals |
| How it is resolved | download the export again, correct the row or file, and load the whole day again: about 15 more minutes *(assumed)* |

**Planning assumptions, not measurements (21 December).** The agency and its stores
are fictional, so nobody has timed this work. Carlos wrote the statement; Claude Code
proposed the figures, and he accepted them. On these figures, loading takes about 3.5
hours a week (3 stores × 7 days × 10 minutes). That is about 70 minutes per store, which
fits the project's assumption of about three hours a week per client for approvals, data
and reports ([`user-group.md`](../design/user-group.md)). Failures and the time to resolve them will be recorded, to measure the
real benefit of automating it.

**Why a schedule.** The data arrives in daily batches at a known time; nothing is gained by reacting
faster. A fixed run at 06:00 loads yesterday before anyone opens the dashboard.

## 2 · Architecture

```mermaid
flowchart LR
    T([Every day 06:00]) --> A1[1 · App: which day does<br/>each store need next?<br/>signed GET /api/clients]
    A1 --> A1b[1b · Run log: checked]
    A1b --> A2[2 · One store at a time]
    A2 --> F{Store is behind?}
    F -->|no| X([next store])
    F -->|yes| A3[3 · One missing day at a time,<br/>oldest first, max 31]
    A3 --> A5[5 · That day's export row<br/>Google Sheet]
    A5 -.->|error| E3[Log + email the team,<br/>stop the run as failed]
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
day (decided 4 November). Since 19 December the app asks from the first missing day, up to 30 days
back, so a refused day is asked for again even when later days were loaded. An accepted batch puts a `data.loaded` announcement in the app's outbox,
which starts automation 3.

The same picture for A2 and A3 together, as configured on 1 January 2027, is Figure 2 of the CA1
document: [`automation-02-03-architecture.svg`](img/automation-02-03-architecture.svg).

## 3 · The build

| # | Module | What it does |
|---|---|---|
| 1 | HTTP GET `/api/clients` | Signed request (header `X-Automation: shop_intake`, HMAC-SHA256 of the path) |
| 1b | Google Sheets add row | One `CHECKED` row per run: stores and days to load (since 1 January 2027). If it fails, the run carries on |
| 2 | Iterator | One store at a time |
| 3 | Repeater, filter "store is behind" | One missing day at a time, oldest first |
| 4 | Set variable | The day to load |
| 5 | Google Sheets, search rows | That store's row for that day in the feed Sheet (filter: column `B` = the store id, column `D` ends with the day; fixed 13 Dec, see §6) |
| 6 | Set variable | The batch body, copied unchanged from the export, with its control totals |
| 7 | HTTP POST `/api/events` | Signed with the shop-intake secret; does not stop on an HTTP error, so the router can read the app's answer |
| 8 | Router | Accepted or duplicate → log; refused → log and email |
| 9–11 | Google Sheets add row, Gmail | Run log and the team email |
| E | Error routes on 1, 5 and 7 | Log the failure, email the team; at 1 and 5 the run stops as failed, at 7 that day is skipped and the next run retries it |

Systems: Make, Google Sheets (feed and run log), Gmail, the app's signed API.

**Ad delivery (14 December, to-do item 130).** Each ad-spend row in the export now also carries
`impressions`, `clicks`, `platform_purchases` and `platform_revenue_eur` (extension E2). Step 6
copies the row unchanged, so the scenario itself did not change; the feed Sheet has to be exported
again for the new figures to reach the app.

Run with the new fields on 14 December 2026, against a copy of the local database upgraded to
version 5 (the real `marketingops_v2.db` was not touched), through a temporary tunnel; the Make
webhook addresses were left out so the app announced nothing to A3. The feed Sheet's `ad_spend_json`
column was rewritten from a fresh export and read back: all 276 rows match the export. Make
execution `31e68a7f8207440fb2fae3c8e2097f5f`, success, 21 operations. The copy already held data to
12 December, so A2 sent one day per store: `L-2026-12-13` (37 rows), `B-2026-12-13` (26) and
`R-2026-12-13` (6), all `201 accepted`, parsed rows and revenue equal to the control totals. The five
ad-spend rows of 13 December carry all four figures, equal to the feed Sheet. On the client page the
December table shows dashes, as designed: a figure appears only when every day of the month has it,
and 1–12 December were loaded before the new fields existed.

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
encrypt (decision of 16–17 November, kept with limits on 21 December; the reasoning is in `automation-strategy.md`).

## 5 · Known weak points (facts)

- ~~The error emails go through the same Gmail connection as the rest of Make.~~ **Changed
  14 December (to-do item 41):** the two error emails (E, modules 81 and 91) now send through the
  second, fallback Gmail connection, as automation 1's do since 14 November, so a warning no
  longer fails together with the mailbox it reports on. The run-log row is still written first,
  through Google Sheets. The once-per-run refusal email (step 11) stays on the main mailbox.
  **Tested 14 December, 17:36 UTC** (Carlos: "Yes, test both"): with the app and its tunnel off,
  a run (execution `398a83f9…`) failed at step 1 as expected — run-log ERROR row, the warning sent
  from the fallback mailbox to the team inbox, run stopped as failed, nothing loaded.
- ~~If the Sheet has no row for a day, the team email only says "body is not JSON".~~ **Changed
  19 December (to-do item 147):** the log and the email give the store, the day and "NO ROW in the
  export Sheet".
- ~~**A refused day was never asked for again** once a later day of the same store was loaded.~~
  **Changed 19 December, in the app:** see §2. After 30 days a missing day must be loaded by hand.
- ~~If the feed Sheet cannot be read, nobody is told.~~ **Changed 19 December:** log row, email from
  the fallback mailbox, and the run stops as failed.
- ~~A row with another store's id was answered "duplicate", which hid the missing day.~~ **Changed
  19 December, in the app:** refused, 422.
- Until a wrong row is corrected, every run refuses it again and sends one summary email.
- The new error route was provoked on a copy, not on the real A2.
- ~~**One email per refused batch, with no cap.**~~ On 13 December a wrong filter made every batch
  fail and the run sent 93 emails to the team inbox, one per batch. **Changed the same day
  (decision 136):** each refusal still gets its own run-log row, but the email is now one summary
  per run. A text aggregator (step 12) collects the refused batch ids and reasons, and step 11
  sends one email only if there is at least one. Tested with two refusals in one run (§6).
- Confirmed on 13 December: Make's `sha256(…; "hex"; key)` produces the same signature as the app
  (no 401), and after the fix the Sheet search finds each day. On 19 December
  the key was not in the request records read in Make; the signature is
  ([facts](ca1-data-handling-facts.md)).

## 6 · Runs

Full record, with every Make execution id: `docs/evidence/automation-runs-2026-12-13.md`.

**13 December 2026, first run: failed.** Execution `212b2bf4fa634e01860c4eed23b2b407`. All three
stores were 31 days behind (data up to 31 October), so A2 sent 93 batches. The app refused all 93
with `400 body is not JSON`; the signature was accepted. The run log's detail column showed an empty
batch id (`: 400 body is not JSON`), and Make's record of step 6 showed the body as
`{"event_type":"shop_data","client_id":,"external_id":"",...}`.

*Cause.* Step 5 filtered on columns `"1"` and `"3"`, but this Google Sheets module names columns by
letter (`B`, `D`) in its filter, as Make's own column list for the feed Sheet shows. The search
never found the day's row and step 6 built an empty body. (Steps 6–11 read the row by index,
`` 5.`1` ``, `` 5.`3` ``, which is correct.) The app refused before writing anything, so no batch
id was used up.

*Fix.* Made in Make on 13 December: the filter became `B` text-equal to the store id and `D` ends
with the day. Nothing else changed.

**13 December 2026, after the fix: passed.** Execution `d4805977a21a4c13b70ed45980985492`, limited
to one day per store for the test (the repeater was set back to every missing day afterwards):

| Batch | App's answer | Rows expected = parsed |
|---|---|---|
| `L-2026-11-01` | 201 accepted | 48 = 48 |
| `B-2026-11-01` | 201 accepted | 10 = 10 |
| `R-2026-11-01` | 201 accepted | 4 = 4 |

Each accepted batch put a `data.loaded` announcement in the outbox, and automation 3 ran from it.
The rest of November (30 days per store) is not loaded yet; the next run loads it.

**13 December 2026, second run, with one batch refused on purpose: passed.** Execution
`33ea7af38e7149f399954a3dfabef271` (2 minutes, 471 operations). The stores were 31 days behind
again (2 November to 2 December), so A2 sent 93 batches. To test a refusal, the control total of
one row in the feed Sheet was changed by hand before the run (`R-2026-12-02`, expected rows
11 → 12) and put back afterwards. That batch was chosen because it was the last day for its store,
so the refusal could not leave a gap behind loaded days.

| What | Result |
|---|---|
| Batches accepted | 92: `L-` and `B-` 2 Nov to 2 Dec, `R-` 2 Nov to 1 Dec, all `201` |
| Batch refused | `R-2026-12-02`: `422 11 order rows against a control total of 12` |
| What the app wrote for the refused batch | nothing; `R-2026-12-02` is still free for the next run |
| Run-log row | `REFUSED`, with the batch id, the code and the app's reason |
| Team email (step 11) | sent once: "[Scaling] Shop-data batch refused: R-2026-12-02" (Make's record of step 11) |

**Run-log rows** (Sheet "runs", columns `logged_at_utc · scenario · step · outcome · detail ·
execution_id`), shortened: 93 identical rows are shown once.

| logged_at_utc | step | outcome | detail | execution |
|---|---|---|---|---|
| 2026-12-13 00:19–00:23 | 7 · send the batch | REFUSED | `: 400 body is not JSON` (×93) | `212b2bf4…` |
| 2026-12-13 00:26 | 7 · send the batch | accepted | `L-2026-11-01: 201` | `d4805977…` |
| 2026-12-13 00:26 | 7 · send the batch | accepted | `B-2026-11-01: 201` | `d4805977…` |
| 2026-12-13 00:26 | 7 · send the batch | accepted | `R-2026-11-01: 201` | `d4805977…` |
| 2026-12-13 00:49–00:51 | 7 · send the batch | accepted | `L-2026-11-02: 201` … `R-2026-12-01: 201` (×92) | `33ea7af3…` |
| 2026-12-13 00:51 | 7 · send the batch | REFUSED | `R-2026-12-02: 422 11 order rows against a control total of 12` | `33ea7af3…` |

**13 December 2026, third run, two refusals, one summary email (decision 136): passed.**
Execution `a3ce5a2d5da64403b7b478503b7b744f` (34 seconds, 162 operations), after the change
described in §5. The stores were 10–11 days behind (3 or 2 December to 12 December). Two control
totals were raised by one by hand before the run, on the last day each store would load:
`L-2026-12-12` (40 → 41) and `B-2026-12-12` (20 → 21).

| What | Result |
|---|---|
| Batches accepted | 29, all `201` (L and B 3–11 Dec, R 2–12 Dec) |
| Batches refused | `L-2026-12-12: 422 40 order rows against a control total of 41`; `B-2026-12-12: 422 20 order rows against a control total of 21` |
| Run-log rows for the refusals | two `REFUSED` rows, one per batch |
| Team email | **one**, at the end of the run: "[Scaling] Shop-data batches refused in this run" (Make's record: step 11 ran once, at 01:26:21) |

The two totals were put back (41 → 40, 21 → 20) and A2 was run once more (execution
`e4f31a0c5f1346638915c550cb8d6438`): `L-2026-12-12` and `B-2026-12-12` were accepted, `201`. All
three stores now hold every day from 1 to 12 December.

**19 December 2026, failure tests and fixes.** Tested on a copy, then changed in the real A2, which
ran once: three batches accepted (execution `be2df488672b42879960c53a934b8857`). All cases:
[`a2-a3-failure-tests-2026-12-19.md`](../evidence/ca1/a2-a3-failure-tests-2026-12-19.md).

**Screenshots** (Make, 13 December):

- The scenario during the second run: [`img/automation-02-scenario-2026-12-13.jpg`](img/automation-02-scenario-2026-12-13.jpg)
- Its history (the three runs, each switched on and off again): [`img/automation-02-history-2026-12-13.jpg`](img/automation-02-history-2026-12-13.jpg)

The refusal emails as they arrived in the team inbox (captured 19 December):
[one batch](../evidence/ca1/img/e1-refused-batch-received.jpg) and
[two batches](../evidence/ca1/img/e2-refused-batches-received.jpg).
