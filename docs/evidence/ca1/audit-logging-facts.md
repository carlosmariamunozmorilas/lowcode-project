# What the automations record

**To-do item 91** (CA1 return, Session 11). Compiled by Claude Code on 27 December 2026. Facts only: what to change, and
why the present state is acceptable or not, is Carlos's to decide and write.

**Updated on 1 January 2027.** Carlos decided to close points 2, 5 and 6 of section 3 and to accept points 3 and 4 as
known limits. The new steps are in the real A1, A2, A3, A4c and A5 since that day; they were tested on copies, and then
A2, A3 and A4c ran once for real (section 8).

**How it was checked on 27 December.** Read only; nothing was changed or run in Make. Sources: the six
[exported scenarios](scenario-exports/README.md), Make's list of runs, and the two log Sheets, all read on 27 December.
"By design" below means read from the configuration, not provoked. Tests already done are in the [evidence pack](README.md).

## 1 · Where a run leaves a trace

| Place | What it holds | Kept for |
|---|---|---|
| Run log Sheet (A2 to A5) | Time (UTC), scenario, step, outcome, detail, Make run id. 269 rows from 13 to 19 December | 90 days, deleted by hand |
| Inquiry log Sheet (A1) | Time received, label, **planned** action, Make run id. 8 rows on 27 December. Since 1 January, a second row when the reply is sent. No personal data | 90 days, deleted by hand |
| Make's own history | Every run, step by step | 30 days |
| The app, table `automation_events` | Each event an automation sends: accepted, rejected or duplicate, with the reason. Early refusals are not stored here (section 3, point 6) | The content, 90 days, emptied by hand; the row and its key stay |
| The app, table `outbound_events` | Each announcement to Make and when it was delivered | 90 days after delivery, deleted by hand |
| The app's server log | Since 1 January, every refused API call: method, path, the automation it says it is, code and reason. No IP address | As long as the server keeps its log |

The run id joins a Sheet row to its run in Make, but only while Make still keeps that run.
The periods were approved on 27 December and 1 January (items 134 and 172); the steps are in [`gdpr.md`](../../design/gdpr.md).

## 2 · What each automation writes

| | Worked | Refused or skipped | A step failed |
|---|---|---|---|
| **A1** reply to an inquiry | One row with the label and the planned action, written **before** the action. A second row, `reply sent`, after an automatic reply | Automatic email or Scaling's own: no row | No row says so; the team is emailed. If the AI fails, the row says `other`, like any other email with that label |
| **A2** shop data | `accepted` or `duplicate`, one row per store and day | `REFUSED` with the app's reason, plus one email per run | `ERROR` row and email |
| **A3** alert | `ALERT SENT` | `KNOWN` for a repeat, no email. `REFUSED`: row only, **no email** | `ERROR` row and email |
| **A4** approvals | `ASKED`, `ANSWERED` | `SKIPPED` when the event and the action's state do not match, no email | `ERROR` row and email |
| **A4c** reminders | `REMINDED`, one row per action | Not applicable | `ERROR` row and email |
| **A5** report draft | `DRAFT SAVED`, one row per client | `ALREADY THERE` and `SKIPPED` (month not complete), no email. `REFUSED`: row and email | `ERROR` row and email |

Since 1 January, A2, A3, A4c and A5 also write one `CHECKED` row per run, as soon as the app has answered: how many stores,
flags, actions or clients it returned.

Failure in this table means a step that has an error route. Section 3 lists what falls outside.

## 3 · What leaves no row

As found on 27 December. The bold line at the end of each point is its state on 1 January 2027.

1. **A run that cannot start.** On 24 December, 11:32 to 11:33 UTC, a Gmail permission had expired and four runs stopped
   before their first step: A2 twice, A4c and A5. They are in Make's history as errors, with 0 operations. The run log has no
   row for them, and the scenarios could not send their warning. **Solved the same day:** Carlos renewed the permission and runs worked again from
   11:34. On 1 January the connection passed Make's own check, and Make's email notices for errors were on.
2. **A run with nothing to do.** On 19 and 24 December six successful runs left no row: A2, A3, A4c and A5 on the 24th, and
   two of A3 on the 19th. It also happened on 13 December, in A3 and once in A5, when every client was already drafted. So
   from the Sheet alone, "ran and found nothing" looks the same as "did not run". **Closed:** each run that reaches the app leaves a `CHECKED` row. In A5, a client that
   was already drafted still adds no row of its own.
3. **The log itself failing, in A2 to A5.** By design, no step that writes a log row has an error route. In the error routes
   the row is written first and the email second, so if Google Sheets is down the email is not reached either. A1 is
   different: if its row fails, it emails the team and carries on (tested on a copy, 19 December). **Accepted as a known limit.** The new `CHECKED` and `reply sent` steps do have an
   error route: the run carries on, but nobody is told that the row is missing.
4. **Steps with no error route at all.** By design: A5's data store (steps 3, 10 and 16), the steps that build the record in
   A3 (5) and A5 (7), A2's refusal summary email (11) and A5's "report not saved" email (94). **Accepted as a known limit:** Make emails the owner of the account when a run fails.
5. **What A1 actually did.** The row says what was planned. Whether the reply was sent, or held back because that person had
   an answer in the last 30 days, is only in Make's history and in the mailbox. **Closed:** an inquiry with no `reply sent` row was held back or failed.
6. **In the app, early refusals and reads.** From the code (`routes/api.py`): a request refused for a missing or wrong
   signature, a body that is not JSON, a missing or invalid id, an event that automation may not send, or an id that belongs to another client is answered with
   the reason but not stored. Reads are not stored either. So the 93 refusals of 13 December ("body is not JSON") are in the run
   log only, and someone trying false signatures would leave no row in the app's database. **Closed for refusals:** each one is now written to the app's server log. Reads that are answered are still not recorded.

## 4 · How far the logs can be trusted

- **They can be edited.** Both are ordinary Google Sheets, open only to their owner, Carlos. Nothing stops a row from being changed or
  deleted there. The app's own tables are separate from them.
- **Make's "success" does not mean the data was accepted.** The first A2 run, on 13 December, shows "success" with 93 of 93
  batches refused. The run log shows the 93 refusals.
- **Three old rows are misleading.** On 13 December, 01:24 to 01:25, A5 wrote `DRAFT SAVED` with code 200, which means nothing new
  was saved. The label was corrected the same day (item 139); the rows were left as they were.
- **The logs contain tests.** Three A5 rows of 19 December start with `TEST 149`. The Sheets also have test tabs.
- **Who changed a scenario is not in these logs.** They record runs only.

## 5 · Checked run by run

Every run Make lists for the real A2, A4, A4c and A5, and for A3 from 14 December, was compared with the run log. Each one
either has rows or is in section 3, with one exception: Make lists an A3 run of 14 December, 17:37 UTC, as "pending" with no
run id. It was not investigated. A1's 8 runs match its 8 rows.

## 6 · Against the project's own promises

| Promise | Where | What was found |
|---|---|---|
| "Every scenario has an error route that writes to the run log and emails the team. Nothing stops silently." | Rule 5, [`automation-strategy.md`](../../portfolio/automation-strategy.md) | Not fully true: A1 emails but writes no error row, and points 3 and 4 of section 3. Reworded on 1 January |
| "Every run and every failure is logged in one place, and a silent stop is noticed" | Goal G4, same file | Not fully true: there are two logs, and a run that cannot start leaves no row; Make's email is the notice. Reworded on 1 January |
| C5: every failed or refused run leaves a log row and, where a person must act, one email | [`success-criteria.md`](../../submission/success-criteria.md) | The four runs of 24 December left no row, and points 3 and 4 remain. The "Met?" column is still empty, for Carlos |

## 7 · Decided by Carlos on 1 January 2027

- Points 2, 5 and 6 closed; points 3 and 4 accepted as known limits (item 91).
- Log rows are kept for 90 days and deleted by hand (item 172).

## 8 · Tests of the changes, 1 January 2027

Run on the test copies, against a copy of the local database through a temporary public address, closed afterwards. The app's
date was set to 15 December and no reminder was due. Rows are in the test tabs of the two Sheets. Times are UTC.

| Copy | Case | Result | Run |
|---|---|---|---|
| A2 | Nothing to load, 20:44 | `CHECKED`, "3 stores, 0 days to load" | `19b97de920e843a696f8092d7bc00405` |
| A3 | No alert due, 20:44 | `CHECKED`, "client 1: 0 flags" | `20c360855ecc4095a968f9fcbbca2bfa` |
| A4c | No reminder due, 20:44 | `CHECKED`, "0 actions waiting" | `4add0915754540eaa1860c0c1592aba3` |
| A5 | All clients already drafted, 20:44 | `CHECKED`, "3 clients for 2026-11; one already drafted adds no row" | `845856d103d54f1db07468d06653ed9f` |
| A2 | The new row cannot be written (a tab that does not exist) | Error 400 in that step; the run carried on and ended as a success. No row, no warning | `3448c4e015b1487090e817a4738c4342` |
| A1 | Inquiry already answered in the last 30 days, 20:47 | No reply; only the usual row | `9c512f9581954102b363a281b47bd0db` |
| A1 | Inquiry not answered before, 20:47 | Reply and team notice sent; the usual row and `reply sent` | `e1d8279a7ebd42a69867fdff698b8a26` |
| App | An unsigned call to `/api/clients` | 401, and a line in the server log | `test_item91_an_early_refusal_is_written_to_the_server_log` checks it too |

- The two A1 runs repeat a fictional inquiry of 19 December with Make's *replay*. For the second, the search phrase was changed
  so that it found no earlier reply, and then put back.
- **Not tested:** the error route of the new step in A1, A3, A4c and A5 (same design as A2's), and whether the two A1 emails
  reached an inbox.

**The real A2, A3 and A4c, 21:57 UTC the same day (item 165).** Run once against a copy of the local database with 31 December
removed. All runs ended as a success, and the run log got exactly the ten rows below. The real A1 and A5 have not run since the
change.

| Automation | Rows in the run log | Run |
|---|---|---|
| A2 | `CHECKED`, "3 stores, 3 days to load"; three `accepted` | `3599fbf4f1be4943b82a2fff436002fb` |
| A3, Luna Home | `CHECKED`, "client 1: 0 flags" | `c9165e1ed3c44ff9a071571468c5dd09` |
| A3, Brote Cosmetics | `CHECKED`, "client 2: 0 flags" | `7bcb3ce0f6e14a80bfdbf1a9637abf00` |
| A3, Roble Muebles | `CHECKED`, "client 3: 1 flags"; `KNOWN`, no email | `21645109765f4aa3bbea383bc4c16016` |
| A4c | `CHECKED`, "1 actions waiting"; `REMINDED`, action 7 | `54111f46f65e4e07813e6093bfc1561e` |
