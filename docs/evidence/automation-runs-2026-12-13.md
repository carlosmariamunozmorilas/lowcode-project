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

## Caveats and open points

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
