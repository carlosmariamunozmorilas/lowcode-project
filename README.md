# Scaling — ROI for marketing work

A workflow application for marketing teams in which every piece of work has to
justify itself. Each action names the KPI it is meant to move, by how much and
at what cost; it is reviewed and approved; and it is closed with what it
actually achieved. The application then computes its real return — on gross
profit, with people's time counted as a cost — and keeps a record that cannot
be quietly rewritten.

> Every piece of marketing work has to justify itself, and the record shows
> whether it did.

**Version 2 (30 October 2026):** the application is becoming a growth
consultancy tool for a marketing agency that advises several online stores and
builds growth systems for them — marketing, growth, automations and AI agents —
judged on real return. Growth is the method; ROI is the scoreboard. The client
stores and their data are fictional. See
[`docs/product-definition-v2.md`](docs/product-definition-v2.md); nothing of v2
is built yet.

**New here?** [`docs/overview.md`](docs/overview.md) explains the whole
application in plain English, around one example.

Built for the CCT College Dublin *Certificate in Low-Code, No-Code & AI-Assisted
Application Development* (QQI Level 7, Oct 2026 – Jan 2027). All data is
invented: no real store, no real customers, no real figures.

## Why ROI, not ROAS

Most marketing dashboards report ROAS — revenue divided by ad spend. It ignores
margin and it ignores people's time. Three actions in one store, at 40% margin:

| Action | ROAS | ROI |
|---|---|---|
| Remove forced sign-up at checkout — 24 hours of work, no cash | n/a | **3.29** |
| Meta prospecting campaign — €5,000 and 10 hours | 1.92 | **−0.28** |
| Two product bundles — €800 and 8 hours | 3.75 | **0.11** |

The campaign that looks healthy on ROAS loses money. The fix that never appears
on a ROAS report returns the most. And the application can say so before a
euro is spent: the campaign needs €13,375 of extra revenue to break even, while
its own hypothesis only claims €9,600. These figures come from
[`roi.py`](roi.py), not from a spreadsheet.

## What it never counts

- **Saved hours as money.** People's time is a cost. Hours an action "frees up"
  become a saving only when spending actually falls.
- **ROAS or platform-attributed revenue as a result.** Only the measured change
  in the store's own figures is.
- **ROI percentages added together.** A project's return is total profit change
  against total investment.
- **A result as more certain than it is.** Every realised figure says whether it
  rests on a holdout test, a before-and-after comparison or a correlation.

The rules around the return — fix the prediction before the result, close every
action with a decision, show the break-even point, never count saved hours as
money — follow my own *ROI AI Influence Model* series.

## Against the project brief

The course's project brief sets six minimum requirements. Where each one is
answered, for product v2. Pages marked *v1* are being revised for v2 in the
week shown.

| Requirement | Here |
|---|---|
| Data model, ≥ 3 related tables | 18 tables in the v2 MVP — [specification v2](docs/specification-v2.md); [ERD](docs/design/erd.md) *v1, revised for Week 5* |
| Automations: scheduled, event-triggered, human approval | Instant reply to a new inquiry, with a booking link for the onboarding call · daily shop-data intake · approval routing to a named lead, plus a monthly client report drafted by a read-only AI — [portfolio plan](docs/portfolio/portfolio-plan.md) |
| ≥ 2 roles, enforced on the data | Consultant, lead and admin; each consultant sees only their assigned clients, and nobody approves their own work — [roles](docs/design/roles.md) *v1, revised for Week 5* |
| Level-1 data flow diagram | [DFD](docs/design/dfd.md) *v1, revised for Week 8* |
| STRIDE threat analysis | [STRIDE](docs/design/stride.md) *v1, revised for Week 8 — adds one consultant reaching another's clients* |
| Data protection | Team accounts, customer codes on the fictional orders (no names or contact details) and prospects' emails in automation 1 — [GDPR](docs/design/gdpr.md) |

## Run it

In Git Bash on Windows (on macOS or Linux the activate script is
`.venv/bin/activate`):

```bash
python3 -m venv .venv
source .venv/Scripts/activate
pip install -r requirements-dev.txt
python scripts/generate_shop_data.py     # the fictional demo database
python scripts/load_shop_feed.py         # November and December: shop data and results
flask --app app run
```

Then open <http://127.0.0.1:5000> and sign in with one of the fictional
team's test accounts listed in
[`scripts/generate_shop_data.py`](scripts/generate_shop_data.py) (`PEOPLE`; the
password is `DEMO_PASSWORD` in the same file, or set it in the environment
before generating). To try another store, create it in *Admin: clients*, tick its team
and load one pair of files from `data/example-stores/` in its *Load data* tab; the
*Action plan* tab then shows its ratings, a check of its paid ads if it has any, plan and estimate, with a link to the client
report (save it as PDF from Chrome or Edge). `flask --app app init-db` creates an empty database with
only the plan templates instead; `flask --app app upgrade-db` brings a database made
before 27 December 2026 up to date (item 163). Run the tests with `pytest` and the linter
with `ruff check .`.

`SECRET_KEY`, `DATABASE_PATH` and one `API_SECRET_<AUTOMATION>` per
automation are read from the environment; without a `SECRET_KEY` the app
makes a random one for each run and says so. For the Make automations the app
also reads `MAKE_WEBHOOK_DATA_LOADED` and `MAKE_WEBHOOK_ACTIONS` (where its
announcements go) and `OUTBOX_SECRET` (which signs them); without the webhook
URLs the announcements simply wait in the outbox, and
`flask --app app send-announcements` sends any that are waiting. Locally these
values go in a `.env` file next to `app.py`, which the `flask` command loads
(python-dotenv); [`.env.example`](.env.example) lists every name with no values.
`.env` is never committed. What was built, and how it
differs from the specification, is in
[`docs/v2-build-notes.md`](docs/v2-build-notes.md).

## What is where

| | |
|---|---|
| [`docs/overview.md`](docs/overview.md) | the application in plain English |
| [`docs/influence-models.md`](docs/influence-models.md) | where the ideas come from: my influence models, and what the application takes from them |
| [`docs/design/`](docs/design/README.md) | the design pack against the brief: ERD, roles, DFD, STRIDE, GDPR |
| [`docs/specification-v2.md`](docs/specification-v2.md) | **the v2 technical specification (31 October 2026):** tables, measurement and ROI formulas, roles and client isolation, routes, fictional data, tests, security |
| [`docs/specification.md`](docs/specification.md) | the v1 technical design, kept as the record |
| [`docs/week03-slice.md`](docs/week03-slice.md) | the first small slice the Week 3 lab generates |
| [`docs/product-definition-v2.md`](docs/product-definition-v2.md) | **the current direction (30 October 2026):** a growth consultancy tool for an agency serving several online stores |
| [`docs/week03-review.md`](docs/week03-review.md) | that slice reviewed by a second assistant: findings, fixes, what was left and what the reviewer got wrong |
| [`docs/v2-build-notes.md`](docs/v2-build-notes.md) | **the v2 build (2 November 2026):** what was built, how it differs from the spec, bugs found while building, what is not built |
| [`app.py`](app.py), [`auth.py`](auth.py), [`routes/`](routes/), [`templates/`](templates/) | the v2 application: Flask factory, sign-in and access, blueprints, screens |
| [`measure.py`](measure.py), [`schema/002_v2.sql`](schema/002_v2.sql) | figures from the shop data; the 18-table v2 schema |
| [`scripts/generate_shop_data.py`](scripts/generate_shop_data.py), [`data/plan_templates.json`](data/plan_templates.json) | the fictional demo data; the 72 plan templates |
| [`tests/`](tests/) | the pytest suite |
| [`schema.sql`](schema.sql) | the Week 3 one-table slice's schema, kept as the record |
| [`docs/project-definition.md`](docs/project-definition.md) | scope, invariants and the week-by-week plan |
| [`docs/portfolio/portfolio-plan.md`](docs/portfolio/portfolio-plan.md) | the four automations — the 40% portfolio |
| [`lifecycle.py`](lifecycle.py) | who may move an action to which stage, and what each stage requires |
| [`roi.py`](roi.py) | investment, incremental revenue and profit, ROI |
| [`schema/001_initial.sql`](schema/001_initial.sql) | the database, with its append-only record |
| [`docs/week02-tool-comparison.md`](docs/week02-tool-comparison.md) | Claude, Gemini and ChatGPT on the same prompt, measured |
| [`experiments/week02/`](experiments/week02/) | the raw output of all three tools behind that comparison |

## Project idea

My project is an application called Scaling, designed to support a fictional
consultancy that helps e-commerce businesses improve their return on investment
(ROI).

The idea is that an online store submits a standard template containing its key
performance indicators. The application uses this information to assess the
store's current situation and identify areas that need improvement. This gives
the consultancy a starting point for deciding what to focus on.

The next step is to turn that assessment into an action plan. The project draws
on a catalogue of 72 actions aimed at optimising ROI. Rather than giving every
store the same recommendations, the aim is to select relevant actions based on
the information it provides.

I want the application to connect performance data with practical decisions,
helping the consultancy explain its recommendations and giving each store a
clear plan for what to improve and where to start.

### How the idea evolved

*22 October 2026.* My first note, from Week 1, described a request tracker with
an auditable approval trail. Before any of it was built, the idea grew one
layer: an approval record shows who signed the work off, but not whether the
work was worth doing. So every request became an action that states its
expected return and is closed with its real one. The tracker, the approval rule
and the append-only record all remain; the ROI layer sits on top.

## Status

Week 3, as of 28 October 2026.

- **Week 1** — repository, a minimal Flask application, and the project idea above.
- **Week 2** — Claude, Gemini and ChatGPT compared on the same prompt, with the
  raw output kept in `experiments/week02/`. Claude chosen for the main build:
  [`docs/week02-tool-comparison.md`](docs/week02-tool-comparison.md).
- **Week 3** — the specification is rewritten for the ROI layer and aligned
  with the project brief, and its core rules already run: `lifecycle.py`,
  `roi.py` and the schema. On 28 October the first slice of the application
  was generated from the specification by Claude, reviewed by Gemini, and
  fixed in six separate commits: [`docs/week03-review.md`](docs/week03-review.md).

**Dependencies.** `requirements.txt` pins every package, transitive ones
included. The Week 3 lab moved Flask 3.1.0 → 3.1.3 and Werkzeug 3.1.3 → 3.1.9,
clearing the six advisories `pip-audit` reported on 21 October; on 28 October
it reports none.
