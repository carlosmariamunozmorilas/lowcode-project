# What the automations record

**To-do item 91** (CA1 return, Session 11). Compiled by Claude Code on 27 December 2026. Facts only: what to change, and
why the present state is acceptable or not, is Carlos's to decide and write.

**How it was checked.** Read only; nothing was changed or run in Make. Sources: the six
[exported scenarios](scenario-exports/README.md), Make's list of runs, and the two log Sheets, all read on 27 December.
"By design" below means read from the configuration, not provoked. Tests already done are in the [evidence pack](README.md).

## 1 · Where a run leaves a trace

| Place | What it holds | Kept for |
|---|---|---|
| Run log Sheet (A2 to A5) | Time (UTC), scenario, step, outcome, detail, Make run id. 269 rows from 13 to 19 December | No limit; nothing deletes rows |
| Inquiry log Sheet (A1) | Time received, label, **planned** action, Make run id. 8 rows. No personal data | No limit; nothing deletes rows |
| Make's own history | Every run, step by step | 30 days |
| The app, table `automation_events` | Each event an automation sends: accepted, rejected or duplicate, with the reason. Early refusals are not stored (section 3, point 6) | No limit |
| The app, table `outbound_events` | Each announcement to Make and when it was delivered | No limit |

The run id joins a Sheet row to its run in Make, but only while Make still keeps that run.

## 2 · What each automation writes

| | Worked | Refused or skipped | A step failed |
|---|---|---|---|
| **A1** reply to an inquiry | One row with the label and the planned action, written **before** the action | Automatic email or Scaling's own: no row | No row says so; the team is emailed. If the AI fails, the row says `other`, like any other email with that label |
| **A2** shop data | `accepted` or `duplicate`, one row per store and day | `REFUSED` with the app's reason, plus one email per run | `ERROR` row and email |
| **A3** alert | `ALERT SENT` | `KNOWN` for a repeat, no email. `REFUSED`: row only, **no email** | `ERROR` row and email |
| **A4** approvals | `ASKED`, `ANSWERED` | `SKIPPED` when the event and the action's state do not match, no email | `ERROR` row and email |
| **A4c** reminders | `REMINDED`, one row per action | Not applicable | `ERROR` row and email |
| **A5** report draft | `DRAFT SAVED`, one row per client | `ALREADY THERE` and `SKIPPED` (month not complete), no email. `REFUSED`: row and email | `ERROR` row and email |

Failure in this table means a step that has an error route. Section 3 lists what falls outside.

## 3 · What leaves no row

1. **A run that cannot start.** On 24 December, 11:32 to 11:33 UTC, a Gmail permission had expired and four runs stopped
   before their first step: A2 twice, A4c and A5. They are in Make's history as errors, with 0 operations. The run log has no
   row for them, and the scenarios could not send their warning. Whether Make itself sent an email was not checked.
2. **A run with nothing to do.** On 19 and 24 December six successful runs left no row: A2, A3, A4c and A5 on the 24th, and
   two of A3 on the 19th. It also happened on 13 December, in A3 and once in A5, when every client was already drafted. So
   from the Sheet alone, "ran and found nothing" looks the same as "did not run".
3. **The log itself failing, in A2 to A5.** By design, no step that writes a log row has an error route. In the error routes
   the row is written first and the email second, so if Google Sheets is down the email is not reached either. A1 is
   different: if its row fails, it emails the team and carries on (tested on a copy, 19 December).
4. **Steps with no error route at all.** By design: A5's data store (steps 3, 10 and 16), the steps that build the record in
   A3 (5) and A5 (7), A2's refusal summary email (11) and A5's "report not saved" email (94).
5. **What A1 actually did.** The row says what was planned. Whether the reply was sent, or held back because that person had
   an answer in the last 30 days, is only in Make's history and in the mailbox.
6. **In the app, early refusals and reads.** From the code (`routes/api.py`): a request refused for a missing or wrong
   signature, a body that is not JSON, a missing or invalid id, an event that automation may not send, or an id that belongs to another client is answered with
   the reason but not stored. Reads are not stored either. So the 93 refusals of 13 December ("body is not JSON") are in the run
   log only, and someone trying false signatures would leave no row in the app's database.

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
| "Every scenario has an error route that writes to the run log and emails the team. Nothing stops silently." | Rule 5, [`automation-strategy.md`](../../portfolio/automation-strategy.md) | Not fully true: A1 emails but writes no error row, and points 1, 3 and 4 of section 3 |
| "Every run and every failure is logged in one place, and a silent stop is noticed" | Goal G4, same file | Not fully true: there are two logs, and points 1 and 2 |
| C5: every failed or refused run leaves a log row and, where a person must act, one email | [`success-criteria.md`](../../submission/success-criteria.md) | The four runs of 24 December left no row. The "Met?" column is still empty, for Carlos |

## 7 · Open, for Carlos

- ❓ Whether to close any of these gaps in Make or accept them as known limits.
- ❓ How long to keep the log rows: not covered by the periods approved in item 134; see item 172.
