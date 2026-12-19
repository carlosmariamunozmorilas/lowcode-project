# Automation test run, 13 December 2026 (A2, A3, A4, A4c, A5)

Run by Claude Code at Carlos's request ("hazlo, tienes mi permiso"), on the
Legion, against the local app (`marketingops_v2.db`) through a Cloudflare quick
tunnel. Each scenario was switched on only for its run and switched off again;
A1 was left as it was (on). The schedules stay off until deployment.

Sources for every line below: the Make run log (Sheet `runs`, rows 2–103), the
app's request log, and the `automation_events` and `outbound_events` tables.

## Set-up

- Make team variables: `scaling_app_url` set to the tunnel address; the four
  `secret_*` variables set by Carlos from `.env` (they were still `CHANGE_ME`,
  so no run before this one could have passed the signature check).
- Local database only: the five demo staff emails were changed to `+alias`
  addresses of Carlos's Gmail, so test emails reach a real inbox. A copy of the
  database from before the run was kept outside the repo.

## Results

| Scenario | Make execution | What happened | Result |
|---|---|---|---|
| A2 (1st run) | `212b2bf4fa634e01860c4eed23b2b407` | 93 batches sent (31 days × 3 stores); the app refused all 93: `400 body is not JSON`. Signature accepted (no 401). | **Failed: bug in A2** |
| A2 (fixed, 1 day per store) | `d4805977a21a4c13b70ed45980985492` | `L-2026-11-01` (48 rows), `B-2026-11-01` (10), `R-2026-11-01` (4): all `201 accepted`, parsed rows = expected rows | Passed |
| A3 (triggered by the app's `data.loaded`) | `f9fdadbb78ba4598a9fe1f8bdddb7c6f` | Read `/api/alerts` for each store; one alert, `alert:3:action:6:window_ended`, accepted and emailed (`ALERT SENT`) | Passed |
| A4, ask | `b1916dc5c5fc4c2d8c359fc429737e20` | Action 8 sent to review by its owner; app announced `action.review_requested`; A4 read `/api/actions/8` and asked the named reviewer (`ASKED`) | Passed |
| A4, answer | `1fe23702d6dd419080cac656622ad6d8` | Reviewer approved action 8; app announced `action.approved`; A4 told the owner (`ANSWERED · approved`) | Passed |
| A4c | `fda4a87ddcb04e6bb7b2daddef51399a` | Read `/api/reviews?min_business_days=2`; reminded the reviewer of action 7 (30 days in review) | Passed |
| A5 | `eb25a1dce62c4abf992f3d54908187b4` | Read `/api/metrics` for November for each store; AI drafts saved as `report:1/2/3:2026-11` (`DRAFT SAVED`, 201) | Passed, with a caveat |
| A2 (2nd run, one batch refused on purpose) | `33ea7af38e7149f399954a3dfabef271` | 93 batches (2 Nov – 2 Dec × 3 stores). 92 `201 accepted`; `R-2026-12-02` refused, `422 11 order rows against a control total of 12`, after its control total was changed by hand in the feed Sheet (11 → 12, put back after the run). One `REFUSED` row in the run log, one team email. | Passed |
| A3 (30 repeats of the same flag) | e.g. `209b570232464ebb857ee7f236ba3159` | Each Roble Muebles `data.loaded` re-sent `alert:3:action:6:window_ended`; the app answered `200` ("redelivered; nothing changed") 30 times; no email | Passed, with a gap: no run-log row (see caveats) |

## The A2 bug and its fix

The log's detail column showed `: 400 body is not JSON` with an empty batch id.
Make's record of step 6 showed the body as
`{"event_type":"shop_data","client_id":,"external_id":"",...}`: every value
from the Sheet was empty.

Cause: step 5 (Google Sheets, Search rows) filtered on columns `"1"` and `"3"`.
That module's filter names columns by letter (`B`, `D`), as Make's own column
list for the feed Sheet shows. The step therefore never matched that day's row,
and step 6 built an empty body. (Steps 6–11 read the row by index, `` 5.`1` ``,
`` 5.`3` ``, which is correct.)

Fix, made in Make on 13 Dec: the filter is now `B` text-equal to the store id and
`D` ends with the day. Nothing else in A2 changed. The fixed version was tested
with one day per store, then put back to load every missing day.

The app behaved as designed throughout: it refused the empty bodies before
writing anything, so no batch id was used up and the next run can load them.

## Rules the app enforced during the run

- Sending action 8 to review as a lead was refused: "only the owner sends an
  action to review".
- Sending it as the owner was then refused: "an action cannot enter review
  without a hypothesis". The fields were filled with values marked
  `TEST 13 Dec (Make A4 run, placeholder values)` so that A4 could be run.

## Second session, 01:15–01:30 UTC: decisions 135, 136, 137 and item 22

Changes made first: the app (decision 135, branch `fix/automation-decisions-135-137`) and three
Make scenarios. The app ran from that branch on port 5000 behind a new temporary tunnel, and
`scaling_app_url` was set to it by hand.

- **App (135):** `/api/metrics` now also returns `days_in_month`, `days_loaded` and
  `month_complete` (the month is over and every day has shop data). The app refuses a
  `report_draft` for an incomplete month with `422 month not complete: N of M days loaded`.
  Three new tests, written first and seen failing; 164 tests pass.
- **A5 (135):** a router after step 5. Month complete → the AI step and the rest, as before.
  Not complete → a `SKIPPED` row with the day count, no AI call.
- **A2 (136):** one summary email per run instead of one per refused batch (see
  `automation-02.md` §5).
- **A3 (137):** a third route, `200` → `KNOWN` row, no email.
- **The three November drafts** were rejected through the app's own review route (reviewer: Marta
  Gil, a lead on all three stores), with the reason "drafted before the rest of November's shop
  data was loaded". A5's memory (data store 210442, keys `1/2/3-2026-11`) was cleared.

| Scenario | Make execution | What happened | Result |
|---|---|---|---|
| A5 on a **test copy** of the database with 30 November removed | `a0b144d7c369450e8e35d413c3f7ef19` | Three `SKIPPED` rows: "Luna Home 2026-11: month not complete (29 of 30 days loaded), no AI call", and the same for Brote Cosmetics and Roble Muebles. No draft in the copy. | Passed |
| A5 on the real database (November complete) | `8947119658fa45e88617f5661d372ff9` | Three AI drafts made, but the app answered `200 duplicate` to each: **no new draft was saved**. A5 still logged `DRAFT SAVED`, marked the months done in its memory and sent "draft waiting" emails. | **Failed: a bug, see below** |
| A2, two refusals | `a3ce5a2d5da64403b7b478503b7b744f` | 29 accepted, 2 refused (`L-` and `B-2026-12-12`, control totals raised by one on purpose); two `REFUSED` rows, **one** summary email | Passed |
| A3, from A2's batches | e.g. `80fbe612f3c34fb3bd64dfc2dc4a125c` | 11 `KNOWN` rows for Roble Muebles's flag, no email | Passed |
| A2, totals put back | `e4f31a0c5f1346638915c550cb8d6438` | `L-` and `B-2026-12-12` accepted | Passed |
| A1, five test emails (item 22) | five runs, listed in `automation-01.md` §7 | `inquiry`, `job_seeker`, `supplier`, `spam`, and `other` for the prompt-injection email | Passed |

**The A5 bug.** A5 always sends a draft with the id `report:{client}:{month}`. The app keeps the
first accepted event with that id, so after a draft is rejected, a new draft for the same month
is a "redelivery" (`200`, nothing changed), not a new draft. The app's own message after a
rejection ("a new draft can be stored for this month") is therefore not true for drafts coming
from A5. And A5 treats `200` as "saved". This was already there before tonight's changes; the
test above is the first time a month was drafted again after a rejection. After the run, A5's
memory keys for November were cleared again, so it does not wrongly think November is done.
**Not fixed yet: a decision for Carlos.** *Fixed at 01:41, see "Third session".*

## Third session, 01:40–01:52 UTC: item 139 and the AI step test

**Item 139, fixed in A5.** Each run now sends its draft as
`report:{client}:{month}:{run id}`, so a run after a rejection is a new draft,
while the same id sent twice in one run is still a redelivery. The answers are
logged apart: `201` = `DRAFT SAVED` (email to the team); `200` (redelivery) and
`409` (a draft already waiting or sent) = `ALREADY THERE`, no email; anything
else = `REFUSED`. The app needed no change; a new test proves its side
(`test_a_rejected_month_can_be_drafted_again_under_a_new_id`, 165 tests pass).

**A second bug found on the way: A5's "already drafted?" check never worked.**
Step 3's data-store module returns `exist`, but step 4's filter read
`{{3.exists}}`, which is always empty, so every run reached the AI even for a
month already drafted. Fixed to `{{3.exist}}`.

| Run | Make execution | Result | Verdict |
|---|---|---|---|
| A5, November after the rejections | `b77b2d4b90f848348c6b33ca212f948a` | 3 new drafts saved (`201`), report ids 4–6, waiting for review; 3 `DRAFT SAVED` rows, 3 emails | Passed |
| A5 again, Luna's memory key removed | `d2f8da42dd414c16ab5878efb8466e06` | All three clients reached the AI (the `exists` bug); app answered `409` ×3; 3 `ALREADY THERE` rows, **no email** | Passed for 139; showed the check bug |
| A5 with the check fixed | `06476e7acaab41b5870722e38f27b66a` | 5 operations, one call to the app, no AI call | Passed |

Cost of the A5 runs: 6 AI calls with the large model, 3 of them only because of
the check bug. The `ALREADY THERE` text was tidied after the second run (it
read "sentrejected"); the new wording has not run yet.

**Automation 1's AI step, 20-email test.** Results and limits in
`docs/portfolio/automation-01.md` §4 ("Testing the prompt on 20 emails").
Temporary scenario 10335290, deleted after the runs.

## Caveats and open points

- *Update, 01:22:* the three drafts below were rejected, and the app and A5 now both check that a
  month is complete before a draft (see "Second session").
- **A5 drafted November reports from one day of data.** Only 1 November had
  been loaded, yet the drafts say "in November 2026" (for example "Luna Home
  recorded net revenue of 2812.41 and 48 orders"). Neither the app nor A5
  checks that a month is complete before drafting. The drafts are waiting for
  review in the app; reject them or load the month first.
- **93 refusal emails** from the first A2 run went to `team_inbox`
  (Carlos's student mailbox), one per batch. A2 sends one email per refused
  batch, with no cap.
- After the second A2 run the stores hold data up to 2 December (Luna Home,
  Brote Cosmetics) and 1 December (Roble Muebles, whose 2 December batch was
  refused on purpose). The next run retries it.
- **A3 does not log a flag it already knew.** The app answers `200` for a
  repeat; A3's router only has routes for `201` and for refusals, so the 30
  repeats left no row in the run log. No email was sent, which is correct.
- The emails themselves (the alert, the refusal) went to Carlos's student
  mailbox, which Claude cannot open; they are known from Make's record of the
  email step, not seen as received.
- To run, the Make team variable `scaling_app_url` was set by hand to a new
  temporary tunnel address; that tunnel is closed again.
- Action 8 now holds placeholder test values and is approved; action 7 got a
  reminder; three report drafts exist. All of this is in the local database only.
