# Automation 3 — Below-target alert · *triggered by an app event*

**Week 7 · built 16 November 2026** · Make, team *CCT APP*, folder *Scaling · course
automations* · **status: built, active; first run 13 December 2026, passed** (see §6). It starts
when automation 2 loads a day of shop data, so it waits while automation 2 is off.

When new data arrives for a client store, the app recalculates its numbers. If the store's growth
system, or one of its running components, is now **below the client's ROI target**, or a test has
**finished measuring with no result recorded**, the client's consultants get one email about it,
once per item per month, with a link to the page in the app.

> **Who wrote what.** The scenario, the app side and this description were produced with Claude
> Code. The ✍️ parts are Carlos's.

---

## 1 · The business problem

**What is done by hand today:** a consultant opens each client's dashboard to see whether anything
slipped below target, or remembers to chase a test whose measuring period ended. With several
clients, a problem can sit unnoticed until the monthly report.

| | |
|---|---|
| Who does it | ✍️ |
| How often | ✍️ |
| How long it takes | ✍️ |
| What it costs when missed | ✍️ *e.g. a month of a component running below target* |

**Why an event, not a schedule.** The only moment a flag can change is when new data is loaded, so
the app announces `data.loaded` and the check runs then, not on a timer that would mostly find
nothing new.

## 2 · Architecture

```mermaid
flowchart LR
    APP1[(App: batch accepted)] -->|outbox, ids only:<br/>data.loaded, client_id| W[1 · Make webhook]
    W --> P[2 · Path to read]
    P --> G[3 · App: what deserves an alert?<br/>signed GET /api/alerts]
    G --> G2[3b · Run log: checked]
    G2 --> I[4 · One flag at a time]
    I --> J[5 · Alert record, JSON built by Make]
    J --> S[6 · Record it in the app<br/>signed POST /api/events]
    S --> R{7 · App's answer}
    R -->|201 new| M[8 · Email the client's<br/>consultants, link to the page] --> L1[9 · Run log: sent]
    R -->|200 already recorded| X[11 · Run log: known,<br/>no email]
    M -.->|error| E3[Log + send the alert<br/>to the team, go on]
    R -->|refused| L2[10 · Run log: refused]
    G -.->|error| E1[Log + email the team,<br/>stop the run as failed]
    S -.->|error| E2[Log + email the team,<br/>skip this flag, go on]
```

**The app decides, Make only follows.** The rules live in the app (`GET /api/alerts`):

| Flag | When | Once per |
|---|---|---|
| `system_below_target` | the growth system's ROI for the month is under the client's target | client and month |
| `component_below_target` | a running component's continuation ROI for the month is under target | component and month |
| `window_ended` | an approved action's measuring period is over and no result is recorded | action |

Each flag carries its own `external_id`. Recording it in the app is what prevents a repeat: the
second time the same flag is sent, the app answers 200 instead of 201 and no email goes out.

## 3 · The build

| # | Module | What it does |
|---|---|---|
| 1 | Custom webhook | Receives the app's announcement: the event name and `client_id`, nothing else |
| 2 | Set variable | The path `/api/alerts?client_id=…` (the signature covers path and query) |
| 3 | HTTP GET `/api/alerts` | Signed with the alert automation's own secret |
| 3b | Google Sheets add row | One `CHECKED` row per run: how many flags the client has (since 1 January 2027). If it fails, the run carries on |
| 4 | Iterator | One flag at a time |
| 5 | Create JSON | The alert record; Make escapes the text, so a store or component name cannot break the JSON |
| 6 | HTTP POST `/api/events` | Signed; does not stop on an HTTP error, so the router can read the answer |
| 7 | Router | New (201) → email and log; already recorded (200) → log `KNOWN`, no email; refused → log |
| 8 | Gmail | To the client's consultants, as listed by the app (or to the demo inbox while testing) |
| 9–11 | Google Sheets | Run log |
| E | Error routes on 3, 6 and 8 | Log, email the team; at 3 the run stops as failed, at 6 that flag is skipped, at 8 the team gets the alert itself |

Systems: the app (event source and rules), Make, Gmail, Google Sheets.

## 4 · Three failure answers

**What if it fires twice?** The same `data.loaded` delivered twice, or two loads on the same day:
every flag is recorded in the app before anyone is emailed, and a flag already recorded comes back
as 200, so nobody is told twice in a month.

**What if a step fails halfway?** If reading the flags fails, nothing is sent, the team is told,
and the flags remain visible on the client's page in the app. If recording one flag fails, that
flag is skipped and the next `data.loaded` tries again; the others go on. If the email fails after
the flag was recorded, the flag is not resent automatically: the team gets the alert from the
fallback mailbox and passes it on (since 19 December; see weak points).

**What data crosses a third party, and is any of it personal?** The webhook carries only an event
name and a client id. The flags hold fictional store, component and action names and ROI figures.
The **recipients are staff email addresses** (the client's consultants), which pass through Make
and Gmail: personal data of the team, used for their work.

**Credentials.** One secret for this automation (`below_target_alert`): it may read the metrics and
flags and record alerts, nothing else. Stored in a Make team variable (same decision as
automation 2). The app signs the announcement it sends to the webhook, but this scenario does not
check that signature (read in Make on 20 December 2026). A forged call can only make Make ask the
app, with its own signed request, for real flags: at worst it sends a real alert for another client
or an older month. Accepted while the data is fictional (item 127; T15 in
[`stride.md`](../design/stride.md)).

## 5 · Known weak points (facts)

- ~~**An email that fails after its flag is recorded is lost for that month.**~~ The flag is already
  "known", so the next run does not resend it, and the failure left no row in the run log (tested
  19 December). **Changed the same day (to-do item 147):** log row, and the alert goes to the team
  from the fallback mailbox. The new route was provoked on a copy, not on the real A3.
- ~~The error emails use the same Gmail connection as the alert emails.~~ **Changed 14 December
  (to-do item 41):** the two error emails (E, modules 81 and 91) now send through the second,
  fallback Gmail connection, as automation 1's do; the alert email (step 8) stays on the main
  mailbox. The run-log row, through Google Sheets, is still written first. **Tested 14 December,
  17:37 UTC** (Carlos: "Yes, test both"): with the app off, one test `data.loaded` for client 1
  (execution `18bcde70…`) failed at step 3 as expected — run-log ERROR row, the warning sent from
  the fallback mailbox to the team inbox.
- **After an error, Make can switch A3 off and hold the announcement in the webhook queue**
  ("Scenario has encountered an error while being processed"; seen in the same test). Further
  `data.loaded` announcements wait there until someone fixes the cause and switches A3 back on.
  The test announcement was deleted from the queue afterwards.
- ~~**A flag the app already knows leaves no trace in the run log.**~~ The app answers `200` and
  the router had no route for it (seen 30 times on 13 December; see §6). **Changed the same day
  (decision 137):** a third route at step 7 (step 11, `200` → log `KNOWN`, no email). Tested the
  same night (§6).
- Confirmed on 13 December: the signature matches (the app accepted the alert). On 19 December
  the key was not in the request records read in Make; the signature is ([facts](ca1-data-handling-facts.md)).

## 6 · Runs

Full record, with every Make execution id: `docs/evidence/automation-runs-2026-12-13.md`.

**13 December 2026: passed.** Execution `f9fdadbb78ba4598a9fe1f8bdddb7c6f`. Started by the app's
`data.loaded` announcements after automation 2 loaded 1 November for the three stores. A3 read
`/api/alerts` for each store and found one new item: Roble Muebles, action 6, measuring window
ended with no result. The app accepted it as `alert:3:action:6:window_ended`, the email went out,
and the run log recorded `ALERT SENT`. Luna Home and Brote Cosmetics had nothing new.

**13 December 2026, the same flag again: no email, but nothing logged either.** Automation 2's
second run loaded 30 more days for Roble Muebles, and each `data.loaded` started A3 (for example
execution `209b570232464ebb857ee7f236ba3159`; every run ended "Success"). Each time A3 found the
same flag and sent it to the app, and each time the app answered `200` ("redelivered; nothing
changed"; 30 such answers in its `automation_events`). No email went out, as designed.

*What did not happen as planned:* the router at step 7 has a route for `201` (new) and one for
"neither 200 nor 201" (refused), but none for `200`. So a known flag is dropped silently: **no
run-log row says "known"**. The app's own record shows the 30 repeats; the run log does not. A
third route (`200` → log `KNOWN`) would close this. *Added later that night (decision 137); see
below.*

**13 December 2026, after the change: known flags are logged.** Automation 2's third run (01:25
UTC) loaded 29 more days and each `data.loaded` started A3. For Roble Muebles A3 found the same
flag again; the app answered `200`, and the new route wrote a `KNOWN` row each time (11 rows, for
example execution `80fbe612f3c34fb3bd64dfc2dc4a125c`): `alert:3:action:6:window_ended: 200 already
recorded, no email`. No email went out. Luna Home and Brote Cosmetics had no flags.

**19 December 2026, failure tests and fixes.** Tested on a copy, then changed in the real A3, which
ran three times from automation 2's batches: two stores with nothing to tell, and one alert sent
(execution `c9ba9b0c096347f0a612edb0ed026a6b`). On the copy, one error did not switch A3 off. All cases:
[`a2-a3-failure-tests-2026-12-19.md`](../evidence/ca1/a2-a3-failure-tests-2026-12-19.md).

**Run-log rows** (Sheet "runs"):

| logged_at_utc | step | outcome | detail | execution |
|---|---|---|---|---|
| 2026-12-13 00:26 | 8 · notify | ALERT SENT | `alert:3:action:6:window_ended` | `f9fdadbb…` |

| 2026-12-13 01:26 | 7 · new, known, or refused? | KNOWN | `alert:3:action:6:window_ended: 200 already recorded, no email` (×11) | `80fbe612…` and 10 more |

(The 30 repeats before the change left no row, as explained above.)

**Screenshot:** the scenario after the runs, with its history:
[`img/automation-03-scenario-2026-12-13.jpg`](img/automation-03-scenario-2026-12-13.jpg)

The alert email as received (captured 19 December):
[`e4-alert-received.jpg`](../evidence/ca1/img/e4-alert-received.jpg).
