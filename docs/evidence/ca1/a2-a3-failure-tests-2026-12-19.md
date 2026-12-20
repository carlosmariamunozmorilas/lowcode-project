# A2 and A3: failure tests on copies, 19 December 2026

To-do item 147. Round 1: what A2 (daily shop-data intake) and A3 (below-target alert) did when something went wrong.
Round 2: the fixes, tested on the copies. Then the same fixes went into **the real A2 and A3**, which ran once each.

**How it was done.** Claude Code ran the tests at Carlos's request, on **separate copies of A2 and A3** in Make. They talked
to a local copy of the app, through a temporary address, with a copy of the database. They read a copy of the feed Sheet tab and wrote to
their own log tab. Emails carried `[TEST 147]` and went only between Carlos's own mailboxes; addresses are left out. The stores
and their data are fictional. Times are UTC.

**The failures were provoked.** They show how the steps react to an error, not how often one happens.

Carlos decided to keep both copies after the tests. They are switched off in Make, with their two Sheet tabs.

Starting point: the three stores had data up to 15 December, so each needed 16, 17 and 18 December, nine batches in all.
`L` is Luna Home, `B` Brote Cosmetics, `R` Roble Muebles.

## Round 1: as the automations are today

| # | Case | How it was provoked | Expected | Actual | Run |
|---|---|---|---|---|---|
| 1 | Missing row | `L-2026-12-17` cleared from the Sheet | Team told that the row is missing | Refused, 400. The log and the email say only `: 400 body is not JSON`, **with no store and no day** | `bed83bd64f0c41088e617d841168d882` |
| 2 | Empty row | `B-2026-12-16` keeps its id, the rest is blank | Refused, team told | As expected, 400 "body is not JSON" | Same run |
| 3 | Malformed data | `B-2026-12-17` with its orders cut off halfway | Refused, team told | As expected, 400 "body is not JSON" | Same run |
| 4 | Wrong event id | The row of `R-2026-12-16` carries the id `L-2026-12-16`, already accepted | Refused, team told | **Answered "duplicate", as if all was well.** Roble's day was not loaded and nobody was told | Same run |
| 5 | Repeated batch | The three batches of 18 December sent again | 200 "duplicate", nothing written twice | As expected | `0efa7a3eb7ac486696be035d4ea14d94` |
| 6 | Feed Sheet unreadable | A tab that does not exist | Team told | Error 400. **No log row and no email to the team** | `c0c04de2d3d34c978b522ae8de6ff109` |
| 7 | A3, unknown store | An announcement for store 999 | Error row, warning | As expected, the app answered 404 | `e2a4219bbbaa4172846176f2c952a4b6` |
| 8 | A3, alert email cannot be sent | An invalid recipient | Team told | Error 400. **No log row and no email to the team** | `401ba31391804ea9866db574bd7bbfd3` |

**Recovery failed in both automations.**

- **A2.** The four rows of tests 1 to 4 were corrected and A2 was run again (`dc6ccea3876b484e946de4d46f3e18f5`). It asked for nothing.
  The app counted from the last day it held, 18 December, so it never asked for the days missing before it. The refusal
  email says that "the next run resends them". That was only true when the refused day was the store's last one.
- **A3.** The announcement of test 8 was sent again (`c254a4e30c58424dbe5a98cd310e8f0b`). The alert was already recorded, so it was
  logged `KNOWN` and no email went out. The alert was lost for the month.

## The fixes

| Gap | Change | Where |
|---|---|---|
| A refused day is never asked for again | The app asks from the first missing day, up to 30 days back. The days already loaded after it are sent again and answered "duplicate" | App |
| An id that belongs to another store | Refused, 422 "external_id already belongs to another client" | App |
| A missing row is not named | The log and the email give the store, the day and "NO ROW in the export Sheet" | A2 |
| Feed Sheet unreadable | Log row, email from the fallback mailbox, and the run stops as failed | A2 |
| Alert email fails | Log row, and the alert itself goes to the team from the fallback mailbox. The run carries on with the next alert | A3 |

The app change has three new automatic tests. Two of them failed without the change and pass with it; the third checks that a
very old gap does not block the new days. All 268 tests pass.

## Round 2: after the fixes

The test database went back to 15 December and the same rows were broken again.

| # | Case | Actual after the fix | Run |
|---|---|---|---|
| 6 | Feed Sheet unreadable | Log row "Luna Home 2026-12-16: the export Sheet could not be read", email sent | `9c2e418bc28a478092068e2b8936740f` |
| 1 | Missing row | "Luna Home 2026-12-17, NO ROW in the export Sheet" | `eea368755f204271b48a92dc43640210` |
| 2, 3 | Empty row, malformed data | Refused, with the store and the day | Same run |
| 4 | Wrong event id | Refused, 422. Nothing hidden | Same run |
| | One email for the four refusals | One, at the end of the run | Same run |
| | **Recovery, rows corrected** | The four missing days accepted, 201. The four days sent again, "duplicate" | `7b829f27436c4cef9bfc9af6ffe6c5ce` |
| 8 | A3, alert email cannot be sent | Log row, and the team gets the alert from the fallback mailbox | `535e2208c6264cfe91833598c9467719` |

After the recovery, the orders, revenue and sessions of the three stores for the three days were equal to those in the
project's database.

## The real A2 and A3, after the fixes

The same changes went into the real scenarios on 19 December at 18:44, without the test texts. Then A2 ran once, with the
three stores one day behind. For that run the app's temporary address was written in the steps that call it; afterwards the
team variable was put back. The database was the same test copy, with the earlier record of the alert removed.

| Automation | Input | Actual | Run | Log row |
|---|---|---|---|---|
| A2 | 18 December for three stores | 3 accepted, 201. No error, 21 operations | `be2df488672b42879960c53a934b8857` | 3 `accepted` |
| A3, Luna Home | The app's own announcement | No alert due, no email | `a1271d02350f4b7eac4769f00d09dbd5` | None, by design |
| A3, Brote Cosmetics | The app's own announcement | No alert due, no email | `6dcdad81c06140fe8d8ed0df2c087699` | None, by design |
| A3, Roble Muebles | The app's own announcement | One alert, emailed to the test mailbox | `c9ba9b0c096347f0a612edb0ed026a6b` | `ALERT SENT` |

**The new error routes were not provoked on the real A2 and A3.** Their evidence is round 2, on the copies. The link in the alert
email did not work, because the team variable still held an older temporary address.

## Limits

- A missing day is asked for again only while it is at most 30 days old. After that it must be loaded by hand.
- Until a wrong row is corrected, every run refuses it again and sends one summary email.
- After test 8's fix, Make shows the run as "success". The team's email and the log row are the only signal.
- If the fallback mailbox fails too, the team is not told. This was not tested.
- **Received emails.** The refusal summaries are in the team's inbox, as Gmail's own answer in Make shows. The three warnings
  from the fallback mailbox are there too, not in spam (checked on 20 December):
  [`a2-a3-team-warnings-received.jpg`](img/a2-a3-team-warnings-received.jpg).

## Not tested

A real outage of Google Sheets or Gmail, and the new error routes on the real A2 and A3.
