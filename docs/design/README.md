# Design pack — MarketingOps against the project brief

The *Low-Code/No-Code Project Brief* (Dr Matt Lemon, 24 October 2026) sets six
minimum requirements for every project. This folder holds the evidence for each
one, in the form the brief asks for. The technical detail behind every page is
in [`../specification.md`](../specification.md).

## The project, in the brief's own format

| Project | Users | Core app | Scheduled automation | Triggered automation | Approval step |
|---|---|---|---|---|---|
| **MarketingOps v2** — a growth consultancy tool for online stores | A marketing agency's team — consultants, leads and an admin — advising several online stores; the client stores are fictional, with contrasting profiles ([user group](user-group.md)) ⚠️ | Each client's growth system — every running marketing, growth, automation and AI component — with its ROI against the client's target; new initiatives enter as actions with a prediction and a cost, are approved by an independent lead, and are measured from the store's own data ([product definition v2](../product-definition-v2.md)) | Daily intake of each client's new orders, sessions and ad spend | A store owner emails the agency asking for help: they get an instant reply with a booking link for the onboarding call, and the team is told to follow up | A named lead approves each action before the work starts, and separately certifies its result |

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
2 December 2026); the pages for 4, 5 and 6 still describe v1 and are revised in
the weeks shown. The v2 answer for every requirement is summarised here.

| # | Requirement | Minimum | Evidence | Page |
|---|---|---|---|---|
| 1 | Data model | ≥ 3 related tables, PKs and FKs | v2 MVP: 18 tables — clients, plan templates and their tags, client assignments, actions, history, holdout assignments, growth-system components and their monthly records, users and roles, report drafts, automation events, and the fictional shop data | [`erd.md`](erd.md) (keys) · [`../data-model.md`](../data-model.md) (every field and the delete rule) |
| 2 | Automations | ≥ 3: one scheduled, one event-triggered, one with a human approval step | 4: reply to a new inquiry (event) · shop-data intake (scheduled) · approval routing (approval) · monthly client report (scheduled, read-only AI); a below-target alert is optional | [`../portfolio/portfolio-plan.md`](../portfolio/portfolio-plan.md) |
| 3 | Role-based access | ≥ 2 roles, enforced on the data | Consultant, lead, admin and service; a person may hold several; each person sees only their assigned clients (404 otherwise); only the named, independent lead signs off; automations limited to their own scope; record tables protected by database triggers | [`roles.md`](roles.md) |
| 4 | Data flow diagram | Level 1, trust boundaries | 7 processes, 2 data stores, 4 external entities, 15 numbered flows, 11 crossing a boundary | [`dfd.md`](dfd.md) *v1, revised for Week 8* |
| 5 | Threat analysis | STRIDE on every boundary-crossing flow | 18 threats, each with a mitigation and the test or week that proves it | [`stride.md`](stride.md) *v1, revised for Week 8* |
| 6 | Data protection | Lawful basis, minimisation, retention, access | Erasure without breaking the audit trail. *The v1 page says "no customer data by design"; in v2 that is no longer true (pseudonymous `customer_ref` on orders; prospects' names and emails in automation 1)* | [`gdpr.md`](gdpr.md) *v1, revised for Week 11* |

## The submission checklist, mapped

| The brief asks for | Where it will be |
|---|---|
| Working app shared with the lecturer, test accounts for each role | Live URL in the root README (Week 10); one seeded account per role, credentials sent privately, never committed |
| ERD | [`erd.md`](erd.md) |
| Role table with where each rule is enforced | [`roles.md`](roles.md) |
| Three or more automations, each with a successful test run | `../portfolio/automation-01.md` … `-04.md`, screenshots in `../portfolio/img/` |
| Level-1 DFD | [`dfd.md`](dfd.md) |
| STRIDE table with the mitigations actually built | [`stride.md`](stride.md) — the *Status* column is updated as each one is built and tested |
| GDPR write-up | [`gdpr.md`](gdpr.md) |
| Short demo video of the main user journey | Week 12: a consultant proposes an action for one client, its named lead approves it, the result is measured from the store's data, and the client's growth-system dashboard shows its ROI |

## Honest status, 2 December

Built. The v2 application runs: 18 tables (`schema/002_v2.sql`), sign-in with
four roles, client dashboards, the action lifecycle in `lifecycle.py`, the ROI
and measurement code in `roi.py` and `measure.py`, a signed API for the Make
automations, and 158 passing tests on `main`. Automation 1 runs in Make;
automations 2 to 5 are built in Make but not active. The ERD and roles pages
describe v2; the DFD, STRIDE and GDPR pages still describe v1 and are revised
in the weeks shown above. Not deployed yet (Weeks 9 and 10).
