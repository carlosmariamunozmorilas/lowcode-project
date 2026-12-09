# Level-1 data flow diagram (v2)

*Brought up to v2 by Claude Code on 9 December 2026 (Session 8), from the code
(`routes/api.py`, `outbox.py`, `config.py`) and the automation pages in
`docs/portfolio/`. The v1 version (one Google Sheet export, a KPI drift alert,
a weekly ROI narrative) is in git history.*

Brief requirement 4: *every external entity, process, data store and trust
boundary.* Three trust boundaries:

- **A — the application.** Flask and its SQLite database. It runs on the
  laptop for now and is hosted from Week 10.
- **B — Scaling's Make account** (EU zone). It runs the five automations,
  A1 to A5, and holds their secrets in team variables.
- **C — Scaling's Google account.** The Gmail mailbox, the shop-data feed
  Sheet and the run-log Sheet.

Everything outside the three is run by someone else.

```mermaid
flowchart LR
    E1["E1 · Team member<br/>(browser)"]
    E2["E2 · Prospect<br/>(store owner)"]
    E3["E3 · Staff mailboxes"]
    E4["E4 · AI model provider<br/>(through Make)"]

    subgraph A["Trust boundary A — the application"]
        P1("P1 · Web app<br/>actions, lifecycle, components,<br/>reports, admin")
        P2("P2 · Signed API<br/>/api/events · clients · alerts<br/>reviews · actions · metrics")
        P3("P3 · Outbox sender<br/>announcements → Make")
        D1[("D1 · App database")]
    end

    subgraph B["Trust boundary B — Make account"]
        P4("P4 · A1 inquiry reply<br/>mailhook, AI label")
        P5("P5 · A2 shop-data intake<br/>daily 06:00")
        P6("P6 · A3 below-target alert<br/>on data.loaded")
        P7("P7 · A4 / A4c approval routing<br/>on action.* · weekdays 09:00")
        P8("P8 · A5 monthly report draft<br/>day 1, 07:00, AI")
        D4[("D4 · Team variables<br/>API secrets")]
    end

    subgraph C["Trust boundary C — Scaling's Google account"]
        G1("Gmail mailbox")
        D2[("D2 · Shop-data feed Sheet")]
        D3[("D3 · Run-log Sheet")]
    end

    E1 <-->|"F1 sign-in, forms, decisions, pages"| P1
    P1 <-->|"F2"| D1
    P2 <-->|"F3"| D1
    D1 -->|"F4 undelivered announcements"| P3
    E2 -->|"F5 inquiry email, forwarded"| G1
    G1 -->|"F5"| P4
    P4 <-->|"F6 inquiry out, label back"| E4
    P4 <-->|"F7 Sent search, reply, team notice"| G1
    G1 -->|"F7 reply with form link"| E2
    D2 -->|"F8 one store's day, with control totals"| P5
    P5 <-->|"F9 next day needed · signed shop_data batch"| P2
    P3 -->|"F10 data.loaded, ids only"| P6
    P6 <-->|"F11 read flags and recipients · post alerts"| P2
    P3 -->|"F12 action.*, ids only"| P7
    P7 <-->|"F13 read action, reviewer, waiting list"| P2
    P8 <-->|"F14 read month's figures · post report_draft"| P2
    P8 <-->|"F15 figures out, draft back"| E4
    P5 -->|"F16 emails"| G1
    P6 --> G1
    P7 --> G1
    P8 --> G1
    G1 -->|"F16"| E3
    P4 -->|"F17 run outcomes and errors"| D3
    P5 --> D3
    P6 --> D3
    P7 --> D3
    P8 --> D3
    D4 -->|"F18 one secret per automation"| P5
    D4 --> P6
    D4 --> P7
    D4 --> P8

    style A stroke-dasharray: 6 4
    style B stroke-dasharray: 6 4
    style C stroke-dasharray: 6 4
```

Every decision is made through **F1**. An approval, a rejection, a closed
action and a report sign-off all happen signed in to the application. The
emails on F16 carry a link to the page, and no decision travels through Make.

## The flows

| Flow | From | To | Data | Crosses a boundary |
|---|---|---|---|---|
| F1 | E1 Team member | P1 Web app (both ways) | Email and password, action and component forms, lifecycle decisions, report sign-off, pages | **Yes**: internet ↔ A |
| F2 | P1 Web app | D1 (both ways) | Clients, actions, history, components and their months, reports, users | No |
| F3 | P2 Signed API | D1 (both ways) | Shop data and automation events in; aggregates, flags and routing facts out | No |
| F4 | D1 | P3 Outbox sender | `outbound_events` rows not yet delivered | No |
| F5 | E2 Prospect | P4 A1, through the Gmail inbox and a forwarding rule to Make's mailhook | Sender address and name, subject, headers, the email | **Yes**: internet → C → B |
| F6 | P4 A1 | E4 AI provider (both ways) | The inquiry out; one of five labels back | **Yes**: B ↔ AI provider |
| F7 | P4 A1 | Gmail, then E2 (both ways) | A search of Sent for an earlier reply; the templated reply with the intake-form link; a notice to the team | **Yes**: B ↔ C, C → internet |
| F8 | D2 Feed Sheet | P5 A2 | One store's day: orders, refunds, sessions, ad spend, with the export's control totals | **Yes**: C → B |
| F9 | P5 A2 | P2 Signed API (both ways) | `GET /api/clients` (next day each store needs); `POST /api/events` `shop_data`, signed | **Yes**: B ↔ A |
| F10 | P3 Outbox sender | P6 A3 | `data.loaded`: event id, client id, entity id, signed with `OUTBOX_SECRET` | **Yes**: A → B |
| F11 | P6 A3 | P2 Signed API (both ways) | `GET /api/alerts` (flags with message, consultants' emails); `POST /api/events` `alerts` | **Yes**: B ↔ A |
| F12 | P3 Outbox sender | P7 A4 | `action.review_requested`, `action.approved`, `action.rejected`: ids only, signed | **Yes**: A → B |
| F13 | P7 A4 / A4c | P2 Signed API (both ways) | `GET /api/actions/<id>` (title, status, requester and reviewer name and email); `GET /api/reviews` (actions waiting, days waiting) | **Yes**: B ↔ A |
| F14 | P8 A5 | P2 Signed API (both ways) | `GET /api/clients`, `GET /api/metrics` (the month's aggregates, closed actions with titles, alert messages; no emails, no order rows); `POST /api/events` `report_draft` | **Yes**: B ↔ A |
| F15 | P8 A5 | E4 AI provider (both ways) | The `/api/metrics` JSON inside the prompt; the draft report back | **Yes**: B ↔ AI provider |
| F16 | P5–P8 | Gmail, then E3 Staff mailboxes | Refused-batch reasons, alerts, review requests and outcomes, reminders, "draft ready" notices | **Yes**: B → C → staff |
| F17 | P4–P8 | D3 Run-log Sheet | Each run's outcome, refusals and errors | **Yes**: B → C |
| F18 | D4 Team variables | P5–P8 | The four API secrets, one per automation | No |

Fourteen flows cross a trust boundary. Each one has at least one threat and a
mitigation in [`stride.md`](stride.md).

Outside this diagram: the Google Form the prospect fills in after the reply.
Google Forms emails the answers to the team directly; they pass through neither
the application nor Make.

## Three design choices the diagram makes visible

**No automation touches D1.** Every flow from Make reaches the database only
through P2, the signed API. P2 checks the signature, the automation's scope,
the fields and their limits, and refuses duplicates.

**The application announces; it does not push data.** F10 and F12 carry ids
only. Make then reads what it needs over a signed call (F11, F13), so a forged
announcement makes Make read the true state and nothing else.

**The AI provider sees aggregates, but not only numbers.** `/api/metrics`
sends no email addresses, order rows or customer references. In v2 it does
send the client's name, the titles of the actions closed that month and the
alert messages, which quote action titles. Those titles are text that people
typed. In v1 that text was kept out of the prompt; in v2 it is fenced off as
data and the output is only a draft (T20 in [`stride.md`](stride.md)). A1
sends the prospect's email to the AI provider as well (F6).

## To check

- What exactly A1 passes to the AI step on F6 (subject only, or subject and
  text). `automation-01.md` does not describe the AI step yet (Sheet item 23).
- Whether the Make scenarios behind F10 and F12 check the `X-Signature` the
  outbox sends.
- What A2–A5 write to the run log (F17), field by field.
