# Project definition

Name: **Scaling** — the project, the app and the fictional agency that uses it (decided 18 December 2026; the working name until then was MarketingOps)
Repository: `lowcode-project` · Docker image: `lowcode-app`
Drafted 2026-10-21, reshaped 2026-10-22 for the ROI layer, aligned 2026-10-27 with the project brief's six minimum requirements (evidence in `docs/design/`). This is the Week 3 Block A draft, to be refined in the live session on 28 October; the technical detail is in `docs/specification.md`.

---

## 1 · The application — the 60%

### What it is, in one sentence

**Version 2 (30 October 2026):** an app for a marketing agency whose team advises several online stores and builds growth systems for them — marketing, growth, automations and AI agents — judged on real return, not on ROAS. Scope, data model, automations and open decisions for v2 are in [`product-definition-v2.md`](product-definition-v2.md), which supersedes this page wherever they disagree. In particular, "no multi-tenancy" below is replaced by a limited version: one agency team, about three fictional client stores, no client logins.

*Version 1, kept for the record:* a system of record for marketing work in which every action has to say which KPI it is meant to move, by how much and at what cost — and is closed with what it actually achieved, so the project's real ROI is on the record rather than in someone's memory.

### Why ROI, and why it is not ROAS

Most marketing dashboards report ROAS: revenue divided by ad spend. It flatters. It ignores margin and it ignores people time, so a campaign can show a healthy ROAS and lose money. This application computes **ROI = (incremental gross profit − investment) ÷ investment**, with investment counting hours as well as cash. That difference is the project's credibility point, and it comes from RevOps practice, not from the course.

### Who uses it

| Role | Who | May do |
|---|---|---|
| `requester` | Founder, sales, product | Open actions, view their own, cancel their own |
| `owner` | Marketing specialist | Own an action, add and complete tasks, record measurements, send to review naming a reviewer |
| `reviewer` | Marketing lead, finance, brand | Approve, reject or close — only the actions they are **named** on, and never one they raised or worked on |
| `admin` | Ops | Projects, targets, users — and bound by the same rule: signs off only when named, never their own work. **Decided 28 October 2026:** no override for small teams; with no eligible reviewer, an action stays blocked (`specification.md` §10) |
| `service` | One per writing automation | Opens drift actions and records measurements through the API; no password, never signs anything off |

What each role can create, read, update and delete, and the four layers that enforce it, is in [`design/roles.md`](design/roles.md).

### The lifecycle

```
submitted → assigned → in_review → approved → closed
                ↑           │
                └───────────┘   (rework)
                            └──→ rejected
any open state → cancelled
```

Terminal states: `closed`, `rejected`, `cancelled`.
`assigned → assigned` is legal: that is reassignment to a different owner, and it still writes a transition.
`approved → closed` records the actual result and a confidence label — `holdout`, `before_after` or `correlated` — and is signed off by someone independent of the work.

### The KPI tree

Fixed, one template, for an online store over one period:

```
ROI = (incremental gross profit − investment) ÷ investment
└── gross profit = revenue × margin
    └── revenue = sessions × conversion rate × average order value
```

Each action pulls one **lever**, and each lever moves exactly one of the three leaf KPIs.

### Entities

`users` · `projects` · `kpis` · `levers` · `requests` (the actions) · `request_transitions` · `kpi_targets` · `kpi_measurements` · `tasks` · `review_checks` · `automation_events` · `outbound_events` — diagram in [`design/erd.md`](design/erd.md)

DDL in `schema/001_initial.sql`, finalised in Week 5. The invariant that defines the project: **the record cannot be quietly rewritten.** `request_transitions`, `kpi_targets` and `kpi_measurements` are append-only, enforced by triggers that abort `UPDATE` and `DELETE`; a correction is a new row that supersedes the old one.

### Routes

**Auth** — `GET /login` · `POST /login` · `POST /logout`

**Projects** — `GET /projects` · `POST /projects` · `GET /projects/<id>` · `POST /projects/<id>/targets` · `POST /projects/<id>/measurements`

**Actions**
- `GET /requests` — my queue · `GET /requests/new` · `POST /requests`
- `GET /requests/<id>` — detail, results and the full timeline
- `POST /requests/<id>/assign` · `/review` · `/approve` · `/reject` · `/close` · `/cancel`

**Tasks and checks** — `POST /requests/<id>/tasks` · `POST /tasks/<id>/complete` · `POST /requests/<id>/checks/<key>`

**Machine interface**
- `POST /api/events` — automation intake. HMAC-signed, idempotent on `(source, external_id)`
- `GET /api/metrics` — KPIs against target, ROI, cycle times, actions awaiting review
- Outward, the only call the app makes: a signed, ids-only announcement to Make when a measurement is recorded or an action enters or leaves review

### The invariants worth testing

1. An action cannot enter review while it has an incomplete task, or without a lever, a hypothesis, its expected change and its measurement window — the prediction is fixed before any result exists.
2. It cannot be approved while any required check for its type is unpassed.
3. Only the reviewer named on an action approves or closes it, and that reviewer is neither the person who asked for it nor the owner who did the work.
4. ROI is computed from gross profit and counts people time; zero investment has no ROI rather than an infinite one.
5. A number on the record is never edited — only superseded.
6. An action is closed with a decision — scale, hold, redesign or retire — not just a number.

### Explicitly out of scope

Anything not listed as in scope is out, and these in particular:

- No formula builder or user-defined KPI trees
- No live connections to ad platforms or the shop inside the app
- No causal attribution, forecasting, LTV or cohort analysis
- No pricing or discount levers — margin is a project setting
- No Gantt charts, dependencies or timesheets — an action records its total hours as a cost
- No chat or threaded comments — a note on a transition is the whole comment model
- No file attachments, no multiple currencies, no multi-tenancy
- No email from the app itself — that is the automations' job
- No mobile app, no public API beyond the two machine routes above

---

## 2 · The portfolio — the 40%

Four automations, each documented as `docs/portfolio/automation-0N.md` with: the business problem (who does it, how often, how long it takes), an architecture diagram, the tools and trigger type, the verbatim prompts, screenshots of it running, and honest answers to the three failure questions. Detail in `docs/portfolio/portfolio-plan.md`. *(This section is the v1 plan. Five were built for v2: `docs/portfolio/automation-strategy.md`.)*

**Built in Make** (recommended by the course: free tier allows multi-step scenarios and 1,000 operations; Zapier's free tier caps at two steps).

**The boundary that applies to all four:** they talk to the application only through its API — `POST /api/events` to create something, `GET /api/metrics` to read. None of them touches the database directly, none computes ROI and none decides anything: Make moves data and messages, the app does the maths and enforces the rules. From layer 38 of the influence model — *do not let a recommendation silently become an unrestricted write action.*

The brief requires one scheduled automation, one triggered by an event and one with a human approval step. They form one loop with the application: spend arrives → the app records it → a KPI is off target and an action opens → the owner names a reviewer, who is asked to approve → the work is done and the reviewer certifies the result → the app computes realised ROI → the Monday report explains it.

| | Automation | Brief type | Week | Route |
|---|---|---|---|---|
| 1 | **Spend and revenue intake** — a weekly platform export becomes measurements | Scheduled | 4 | `POST /api/events` |
| 2 | **KPI drift alert** — a recorded measurement that is off target opens an action, or adds a task to the open one | Event-triggered | 5 | announcement in; both API routes |
| 3 | **Approval routing** — the named reviewer is asked, reminded and the outcome reported; the decision is made in the app | Human approval | 7 | announcements in; `GET /api/metrics` |
| 4 | **Weekly ROI narrative** — an AI writes the summary from aggregates only | Scheduled, AI | 8 / 11 | `GET /api/metrics` |

---

## 3 · What lands in the repository, week by week

| Week | Date | What is committed |
|---|---|---|
| 1 ✅ | 14 Oct | `app.py` · `requirements.txt` · `.gitignore` · `README.md` with the project note |
| 2 ✅ | 21 Oct | `experiments/week02/` raw outputs from three tools · `docs/week02-tool-comparison.md` with measured scores and a reasoned choice |
| 3 | 28 Oct | `docs/specification.md` with the ROI layer · `docs/design/` against the brief · `lifecycle.py` and `roi.py` · the Week 3 slice (`docs/week03-slice.md`) generated on a branch, merged via PR · `docs/week03-review.md` · clean-clone fixes |
| 4 | 4 Nov | `docs/portfolio/automation-01.md` — the reply to a new inquiry (re-mapped 4 November) · `docs/portfolio/img/` |
| 5 | 11 Nov | `schema/001_initial.sql` final · `docs/design/erd.md` checked against the real schema, with the delete rule · CRUD with parameterised queries · string-formatted SQL removed · the outbox · `automation-02.md` — the shop-data intake |
| 6 | 18 Nov | Templates: responsive, accessible, Tailwind (planned; the app kept its own CSS, decided 26 Dec); the project page with KPI charts (not built) · `docs/week06-ui-review.md` · before/after screenshots |
| 7 | 25 Nov | `ruff.toml` · `tests/` with the 39 tests · `docs/week07-bugs.md` · `automation-03.md` |
| 8 | 2 Dec | `security/` scan evidence · `docs/security-report.md` with before/after table · dependencies upgraded · automation 4 built |
| 9 | 9 Dec | `Dockerfile` multi-stage, non-root, under 250 MB · `.dockerignore` · `docker-compose.yml` with Postgres |
| 10 | 16 Dec | `docs/deployment.md` including teardown · live HTTPS URL in `README.md` |
| 11 | 6 Jan | `docs/governance.md` · `automation-04.md` · deployment (Session 10) |
| 12 | 20 Jan | Presentation · two peer reviews · **project and portfolio submitted** (dates confirmed by Matt Lemon, Dec 2026; the 500-word reflection was dropped as a separate submission) |

---

## 4 · Decisions still owed

1. **The approval deadlock.** ✅ *Decided 28 October 2026:* keep the rule; an action with no eligible reviewer stays blocked — no override, no auto-approval, escalation but never a bypass ([`specification.md` §10](specification.md)). The reasoning still goes into the governance document.
2. **Who certifies results.** ✅ *Decided 28 October 2026:* the named reviewer, provided they are neither requester nor owner; `admin` status alone does not authorise closing. Others may prepare the analysis without certifying it ([`specification.md` §10](specification.md)).
3. **The delete rule.** Week 5 requires this to be decided by hand, on paper, not by an AI — and the sheet asks it about projects directly. Nothing is ever deleted here; is "the question does not arise" defensible, or should a project be archivable?
4. **The problem statement.** The 150 words in the README must describe something actually lived. Week 12 asks what is in the repository that could not be explained in an interview.
5. **The real manual process for automation 1.** The Week 4 sheet: *"Bring a real one. Contrived scenarios are obvious and they mark badly."* Since 4 November automation 1 is the reply to a new inquiry: who answers inquiries by hand, how many a week, and how long each reply takes — yours to supply.
6. **An industry problem.** Whether this attaches to a real company's process, via the Industry Engagement Forum. Ask on the Week 3 forum post.
7. **Lecturer agreement.** The project brief: an own idea is welcome but must be *"agreed with your lecturer before you start building"* — before the 28 October lab.
8. **The named user group.** The brief asks for a real problem for a named group of users; the design pack leaves that cell for the project's owner to fill (`design/README.md`).
