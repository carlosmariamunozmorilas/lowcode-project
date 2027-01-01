# Design pack — Scaling against the project brief

The *Low-Code/No-Code Project Brief* (Dr Matt Lemon, 24 October 2026) sets six
minimum requirements for every project. This folder holds the evidence for each
one, in the form the brief asks for. The technical detail behind every page is
in [`../specification-v2.md`](../specification-v2.md).

## The project, in the brief's own format

| Project | Users | Core app | Scheduled automation | Triggered automation | Approval step |
|---|---|---|---|---|---|
| **Scaling v2** — a growth consultancy tool for online stores | A marketing agency's team — consultants, leads and an admin — advising several online stores; the client stores are fictional, with contrasting profiles ([user group](user-group.md)) ⚠️ | Each client's growth system — every running marketing, growth, automation and AI component — with its ROI against the client's target; new initiatives enter as actions with a prediction and a cost, are approved by an independent lead, and are measured from the store's own data ([product definition v2](../product-definition-v2.md)) | Daily intake of each client's new orders, sessions and ad spend | A store owner emails the agency asking for help: they get an instant reply with a booking link for the onboarding call, and the team is told to follow up | A named lead approves each action before the work starts, and separately certifies its result |

⚠️ **The users are real roles; the clients are fictional.** The brief asks for
"a real problem for a named group of users", and the Week 4 sheet warns that
contrived scenarios mark badly. The users are an agency team managing several
online stores — a real structure of work — while the stores and their data are
invented, as [user-group.md](user-group.md) explains. That is enough to design,
seed and demonstrate a prototype; it is not evidence from real users or real
stores. Real-user evidence is still outstanding, and whether this scenario is
acceptable is a question for the lecturer.

The application is generated with an AI assistant from a written specification
(the Session 3 method) and the automations are built in **Make**, the course's
low-code platform. It is an own idea rather than one of the twenty listed. The
brief asks for an own idea to be agreed with the lecturer; the lecturer offers
ideas in sessions but does not approve or reject projects, so the v2 direction
was put to him in the Week 4 forum post (4 November). The closest listed idea is project 2, IT helpdesk ticketing — the brief's own
worked example — which shares its shape: requests, an owner, a manager's
approval and an audit trail.

## The six minimum requirements

For product v2. The pages for requirements 1 and 3 describe v2 (revised
2 December 2026), and so do the pages for 4 and 5 (9 December) and 6
(27 December). The v2 answer for every requirement is summarised here.

| # | Requirement | Minimum | Evidence | Page |
|---|---|---|---|---|
| 1 | Data model | ≥ 3 related tables, PKs and FKs | v2 MVP: 18 tables — clients, plan templates and their tags, client assignments, actions, history, holdout assignments, growth-system components and their monthly records, users and roles, report drafts, automation events, and the fictional shop data | [`erd.md`](erd.md) (keys) · [`../data-model.md`](../data-model.md) (every field and the delete rule) |
| 2 | Automations | ≥ 3: one scheduled, one event-triggered, one with a human approval step | 5: reply to a new inquiry (event) · shop-data intake (scheduled) · below-target alert (event) · approval routing (approval) · monthly client report (scheduled, read-only AI) | [`../portfolio/automation-strategy.md`](../portfolio/automation-strategy.md) |
| 3 | Role-based access | ≥ 2 roles, enforced on the data | Consultant, lead, admin and service; a person may hold several; each person sees only their assigned clients (404 otherwise); only the named, independent lead signs off; automations limited to their own scope; record tables protected by database triggers | [`roles.md`](roles.md) |
| 4 | Data flow diagram | Level 1, trust boundaries | 8 processes, 4 data stores, 4 external entities, 18 numbered flows, 14 crossing a boundary | [`dfd.md`](dfd.md) |
| 5 | Threat analysis | STRIDE on every boundary-crossing flow | 32 threats, each with a mitigation and where it stands | [`stride.md`](stride.md) |
| 6 | Data protection | Lawful basis, minimisation, retention, access | Three groups of people: the team, the stores' customers (a code on each order) and prospects. Erasure without breaking the audit trail. Main retention periods approved (item 134); nothing applies them yet (item 172) | [`gdpr.md`](gdpr.md) |

## The submission checklist, mapped

| The brief asks for | Where it will be |
|---|---|
| Working app shared with the lecturer, test accounts for each role | Live URL in the root README (Session 10, 6 January; not online yet); one seeded account per role, credentials sent privately, never committed |
| ERD | [`erd.md`](erd.md) |
| Role table with where each rule is enforced | [`roles.md`](roles.md) |
| Three or more automations, each with a successful test run | [`../portfolio/automation-strategy.md`](../portfolio/automation-strategy.md); a page each for A1 to A3 in `../portfolio/`; all five are in the technical draft of the CA1 document; test runs in the [evidence pack](../evidence/ca1/README.md) |
| Level-1 DFD | [`dfd.md`](dfd.md) |
| STRIDE table with the mitigations actually built | [`stride.md`](stride.md) — the *Status* column is updated as each one is built and tested |
| GDPR write-up | [`gdpr.md`](gdpr.md) |
| Short demo video of the main user journey | Week 12: a consultant proposes an action for one client, its named lead approves it, the result is measured from the store's data, and the client's growth-system dashboard shows its ROI |

## Honest status, 1 January 2027

Built. The v2 application runs: 18 tables (`schema/002_v2.sql` to
`007_action_costs.sql`), sign-in with roles, client dashboards, the action
lifecycle in `lifecycle.py`, the ROI and measurement code in `roi.py` and
`measure.py`, a signed API for the Make automations, and 758 passing tests. The
five automations are built and tested in Make: A1, A3 and A4 are switched on;
A2, A5 and the approval reminders (A4c) wait until the app has a fixed public
address. Every page of this pack describes v2. The app runs in Docker on the
laptop and the deployment has been rehearsed there, but it is not online yet.
Still open: real-user evidence, and applying the approved retention periods or
declaring that as a limit (item 172).
