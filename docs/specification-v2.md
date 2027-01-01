# Specification v2 — Scaling, a growth consultancy tool for online stores

**Status:** written on 31 October 2026, documentation only — nothing below is
built yet. This is the technical specification the Week 5 schema and later code
are generated from. The product it implements is described in plain terms in
[`product-definition-v2.md`](product-definition-v2.md); the v1 specification
([`specification.md`](specification.md)) is kept as the record of the earlier
design. Where they disagree, this document wins. Open points are marked ❓.

**Sources folded in:** the product definition v2; the 72 ROI Action Plans
(Google Drive, *ROI Unified System — 6 disciplines*, complete on 31 October
2026, generated with an AI assistant), of which plans 03, 26–31, 38, 50, 60, 65
and 72 were read in full and the rest by title; the *Integrated ROI Influence
Model for Ecommerce, Digital Marketing, Growth, Performance, AI Agents and
Automation* (31 October 2026 — my own AI-assisted research, English translation,
not independently verified), from which the six metric classes, the lifecycle
stages and the business-model field come; *The Integrated Ecommerce Growth
System* (31 October 2026 — my own AI-assisted research, 16 pages, English
edition) and a second AI assistant's review that narrowed it to this MVP, from
which the Growth P&L, the experiment controls, the intake control totals and the
report quality measures come — the report's citations are unresolved
placeholders and its investment figures illustrative, so neither is treated as
independently verified; and the rules already in `lifecycle.py` and `roi.py`.

> **Growth is the method, ROI is the scoreboard.** Every initiative goes through
> the same loop and is judged on contribution, or on paid cost genuinely
> avoided, after all its costs.

---

## 1 · Stack

| Layer | Choice | Version | Arrives |
|---|---|---|---|
| Language | Python | 3.11+ | Week 1 |
| Back end | Flask | 3.1.3, pinned (with Werkzeug 3.1.9) | Week 3 |
| Templating | Jinja2 | 3.1.6 | Week 3 |
| Data | SQLite, standard-library `sqlite3`, raw parameterised SQL, no ORM | file-based | Week 5 |
| Data (prod) | The same SQLite file, on a Docker volume that outlives the container (PostgreSQL was planned and not used) | | Week 9 |
| CSS | The project's own stylesheet, `static/style.css`, no framework and no build step (decided 26 December; Tailwind and Chart.js were planned and never added) | | Week 3 |
| Tests and lint | pytest, Ruff | | Week 7 |
| Security | Bandit · Semgrep · pip-audit | | Week 8 |
| Packaging and hosting | Gunicorn, Docker (multi-stage, non-root), AWS Lightsail | | Weeks 9–10 |
| Automations | Make, through the signed API only | | Weeks 4–11 |

Every database connection runs `PRAGMA foreign_keys = ON` — tested on 28 October:
without it, a new connection let a project be deleted and left its rows
orphaned.

## 2 · Components

```
app.py                  Flask factory, blueprints, error pages
config.py               settings from environment (SECRET_KEY, DATABASE_PATH, one API secret per automation, keyed by automation name)
db.py                   connection per request, PRAGMA foreign_keys, init-db command
auth.py                 login, logout, session, role and client-access checks, CSRF tokens
lifecycle.py            action stage rules and the identity rule for sign-off (exists)
roi.py                  investment, net gain, ROI, break-even (exists; extended)
measure.py              contribution from orders, the Growth P&L, an action's measured benefit, system and KPI figures
routes/                 clients, actions, components, reports, review, api
templates/              see §7
schema/002_v2.sql       the v2 schema
scripts/generate_shop_data.py   the fictional-data generator (§9)
data/plan_templates.json        the plan templates (§10)
tests/                  see §11
```

## 3 · Entities

Eighteen tables. Money is stored in euros as REAL, rounded only for display;
dates are ISO 8601 text, UTC.

**Nothing is deleted** (decided 2 November). Every foreign key is `ON DELETE
RESTRICT`; clients and users are deactivated (`is_active = 0`) and drop out of
lists and sign-in, actions are cancelled, and history and monthly records are
append-only. How long a deactivated user is kept is set in the Week 11 GDPR
page.

**Personal data.** In a real deployment, `customer_ref` would be pseudonymised
personal data under the GDPR (Article 4(5)): a code that tracks one shopper's
orders and test groups over time still relates to a person, even without a
name. In the MVP every customer is fictional, so the app holds no real
shopper's data — but the design treats shop data as personal data, and the
Week 11 GDPR page says so. The team's user records are personal data in any
case. (Corrected 2 November after the second-assistant review, finding 7.)

### People and access

**`users`** — `id` PK · `email` UNIQUE NOT NULL · `full_name` NOT NULL ·
`password_hash` TEXT · `is_service` INTEGER NOT NULL DEFAULT 0 ·
`automation_name` TEXT UNIQUE (e.g. `shop_intake`, `report_draft`) · `is_active`
INTEGER NOT NULL DEFAULT 1 · `created_at`.
`CHECK ((is_service = 1 AND password_hash IS NULL) OR (is_service = 0 AND password_hash IS NOT NULL))`
— a person always has a password hash (Werkzeug scrypt, decided 28 October); an
automation account never has one and cannot sign in. This settles the v1
contradiction between "NOT NULL" and password-less service accounts.
`CHECK ((is_service = 1) = (automation_name IS NOT NULL))` — **each automation
is one service user**, named by `automation_name`; that name is how an API
request says which automation it is (§8), and the service user is what the app
records as the actor of everything the automation writes.

**`user_roles`** — `user_id` FK → users · `role` CHECK in (`consultant`, `lead`,
`admin`, `service`) · PK (`user_id`, `role`). Several roles per person (decided
28 October). `service` is never combined with another role.

**`client_assignments`** — `user_id` FK → users · `client_id` FK → clients · PK
(`user_id`, `client_id`). Which consultants and leads work on which client.

### Clients and catalogue

**`clients`** — the store profile.

| Field | Type | Constraint |
|---|---|---|
| `id` | INTEGER | PK |
| `name` | TEXT | NOT NULL, UNIQUE |
| `sector`, `products`, `audience`, `main_channels` | TEXT | NOT NULL |
| `avg_order_value_eur` | REAL | > 0 |
| `contribution_margin` | REAL | > 0 and ≤ 1 — after product cost, discounts, payment fees and fulfilment |
| `purchase_frequency` | TEXT | CHECK in (`rare`, `occasional`, `monthly`) |
| `monthly_budget_eur` | REAL | ≥ 0 |
| `roi_target` | REAL | e.g. 0.20 |
| `hourly_rate_eur` | REAL | ≥ 0, default 35 — the agency's cost of an hour (decided 2 November); the action plans' €25 stays in their own examples and is never used in a calculation |
| `business_model` | TEXT | CHECK in (`dtc`, `b2c`, `b2b`, `marketplace`, `subscription`, `omnichannel`) — with `purchase_frequency`, the only basis for matching plans to a store |
| `is_fictional` | INTEGER | NOT NULL DEFAULT 1 — shown on screen |
| `is_active` | INTEGER | NOT NULL DEFAULT 1 — a client is deactivated, never deleted |
| `created_at` | TEXT | |

**`plan_templates`** — reference data loaded from `data/plan_templates.json`,
never edited in the app. `id` INTEGER PK (the plan number, 1–72) · `discipline`
CHECK in (`ecommerce`, `digital_marketing`, `performance_marketing`,
`digital_growth`, `agentic_ai`, `automations`) · `title` · `summary` ·
`benefit_type` · `lifecycle_stage` (from the plan map; the default for an
action started from the plan) · `default_window_days` · `default_post_period_days` (how long
after the window the plan's effect is still counted, e.g. 14, 30 or 90 days) ·
`default_hurdle_eur` · `setup_hours` · `data_fit` CHECK in (`yes`, `partial`,
`no`) — whether the app's data can show what the plan moves, from
[`plan-lever-map.md`](plan-lever-map.md) · `featured` 0/1 (only featured plans
can start an action in the MVP; the rest are read-only reference) ·
`source_file`. All 72 plans are loaded.

**`plan_template_tags`** — what each plan moves and which stores it suits, one
fact per row instead of lists in a column. `plan_template_id` FK →
plan_templates · `kind` CHECK in (`moves`, `business_model`,
`purchase_frequency`) · `value` — a metric from the vocabulary (§4) for
`moves`, or one of the client's own CHECK values for the other two, validated
when the file is loaded · PK (`plan_template_id`, `kind`, `value`). A plan
with no `business_model` or `purchase_frequency` row suits any store.

### The work

**`actions`** — a bounded pilot.

| Field | Type | Constraint |
|---|---|---|
| `id` | INTEGER | PK |
| `client_id` | INTEGER | FK → clients, NOT NULL |
| `plan_template_id` | INTEGER | FK → plan_templates, nullable |
| `discipline` | TEXT | same CHECK as templates — `digital_growth` labels growth initiatives such as retention or referral; growth is also the loop every action follows |
| `lifecycle_stage` | TEXT | CHECK in (`acquisition`, `activation`, `conversion`, `engagement`, `retention`, `repeat`, `expansion`, `referral`, `reactivation`, `operations`) — required before review; shows where in the customer lifecycle a client's growth system is strong or weak. `operations` is for work that serves the business rather than a customer step (27 of the 72 plans, including featured plan 50) and is shown as *"Operations (no customer stage)"* |
| `title`, `hypothesis` | TEXT | title NOT NULL; hypothesis required before review — written as *if [change], then [primary metric] will [move], because [mechanism], without worsening margin or refunds*; for an `enabler`, it states the acceptance criterion instead (e.g. *purchase capture ≥ 98%, duplicates ≤ 0.5%*) |
| `primary_metric` | TEXT | exactly one, required before review except for an `enabler` (NULL): CHECK in the metric vocabulary (§4) — what the action is expected to move; adoption is still decided on net benefit. Every action is also checked on the two fixed guardrails, margin % and refund rate (§4) |
| `benefit_type` | TEXT | CHECK in (`contribution`, `avoided_cost`, `enabler`) — see §4 |
| `expected_benefit_eur` | REAL | required before review, except for `enabler` |
| `setup_tools_eur`, `setup_ads_eur`, `setup_suppliers_eur`, `setup_other_eur`, `setup_hours` | REAL | ≥ 0 — one-off, by kind (27 December, item 163): tools and software (AI included), advertising, outside suppliers, other, and the team's hours. NULL means "not known", 0 means "no cost"; all required before review |
| `pilot_tools_eur`, `pilot_ads_eur`, `pilot_suppliers_eur`, `pilot_other_eur`, `operating_hours` | REAL | the same for the pilot period. With a `scope_channel`, neither advertising amount is required and neither may be above 0 (a `CHECK`): the result already has that channel's ad spend taken out |
| `setup_cost_eur`, `operating_cost_eur` | REAL | totals the database works out from the amounts above; NULL if one is missing |
| `hurdle_eur` | REAL | the minimum net benefit that justifies adoption; default from the template (often €500) |
| `comparison` | TEXT | CHECK in (`holdout`, `before_after`, `invoice`, `none`) — required before review, and must match the benefit type: `contribution` → `holdout` or `before_after`; `avoided_cost` → `invoice` (the paid cost before and after); `enabler` → `none` |
| `window_start`, `window_end` | TEXT | required before review; end after start |
| `post_period_days` | INTEGER | ≥ 0, required before review; copied from the template's default, set by the consultant when there is no template; cannot change once the action is in review. The **measurement period** is `window_start` to `window_end` + `post_period_days` |
| `requester_id`, `owner_id`, `reviewer_id` | INTEGER | FK → users; reviewer neither requester nor owner (`CHECK`) |
| `status` | TEXT | CHECK in (`submitted`, `assigned`, `in_review`, `approved`, `closed`, `rejected`, `cancelled`) |
| `measured_benefit_eur` | REAL | required to close, except for `enabler` |
| `confidence` | TEXT | CHECK in (`holdout`, `before_after`, `correlated`, `documented`) — required to close, except for an `enabler` (NULL); `documented` (decided 2 November) is the only label for an `invoice` comparison |
| `evidence_note` | TEXT | required to close an `avoided_cost` action: which invoices or contracts show the paid cost falling, and by how much |
| `decision` | TEXT | CHECK in (`adopt`, `revise`, `reject`, `inconclusive`) — required to close |
| `decision_note` | TEXT | required when adopting despite a breached guardrail |
| `early_stop_reason` | TEXT | CHECK in (`data_quality_failure`, `technical_failure`, `customer_harm`, `financial_risk`, `legal_risk`), nullable — required to close before the measurement period ends |
| `benefit_key` | TEXT | the benefit this action claims — see §4 |
| `created_at` | TEXT | |

**`action_history`** — append-only: `id`, `action_id` FK, `from_status`,
`to_status`, `actor_id` FK, `note`, `created_at`. Triggers abort `UPDATE` and
`DELETE`. Every status change and its history row are one transaction.

**`assignments`** — who is in a holdout's test or control group. `action_id` FK →
actions · `customer_ref` · `group` CHECK in (`test`, `control`) · `assigned_at` ·
UNIQUE (`action_id`, `customer_ref`). A customer is assigned whether or not
they ever buy, so the holdout can count non-buyers; a customer may be in
several actions' groups at once. The link to orders is the customer and the
measurement period, not a field on the order. When an adopted component keeps
a control group (§4), its assignments continue under the origin action.

**`components`** — a running part of a client's growth system. `id` PK ·
`client_id` FK · `origin_action_id` FK → actions (the adopted pilot), nullable
only for seeded history · `name` · `discipline` · `lifecycle_stage` ·
`benefit_type` · `measurement` CHECK in (`holdout_kept`, `pilot_estimate`,
`invoice`), NULL only for an enabler — set by the reviewer on adoption (§4) ·
`status` CHECK in (`running`, `review_due`, `retired`) · `started_on` ·
`retired_on` · `benefit_key`.

**`component_months`** — append-only monthly record. `id` PK · `component_id` FK
· `client_id` FK (stored on the row so the "each benefit once" index can work
per client; a trigger refuses a value that differs from the component's own
client) · `month` (`YYYY-MM`) · `operating_cost_eur` · `operating_hours` ·
`measured_benefit_eur` (NULL for an enabler, or when the benefit is recorded
under another component; computed by the app unless the component's
measurement is `invoice`) · `confidence` CHECK in (`holdout`,
`pilot_estimate`, `documented`), set by the app from the component's
measurement · `benefit_key` · for automation and
agent components: `runs`, `failed_runs` and `hours_freed` — **`hours_freed` is
capacity and never enters any benefit** · `supersedes_id` FK → component_months ·
`recorded_by` FK → users · `created_at`. Triggers abort `UPDATE` and `DELETE`; a
correction is a new row that supersedes the old one. The unique index covers
original rows (`supersedes_id` NULL); that a correction replaces the current
row of the same component and month is checked in code, since an index cannot
see which row a correction replaces.

**`client_reports`** — `id` PK · `client_id` FK · `month` · `draft_text` (from
automation 4) · `final_text` · `status` CHECK in (`draft`, `rejected`, `sent`)
· `was_corrected` 0/1 (the reviewer made a substantive correction) ·
`rejection_reason` (required when rejected) · `model` · `prompt_version` ·
`generation_cost_eur` · `reviewed_by` FK → users (a person, never a service
account; required to send or reject) · `reviewed_at`. A partial unique index
allows at most one report per client and month that is not `rejected`, so a
rejected draft stays on record and a new one can be drafted.

### Fictional shop data

**`orders`** — `id` PK · `client_id` FK · `external_id` UNIQUE · `ordered_at` ·
`customer_ref` (a pseudonymous code such as `C-01834`; no names, emails or
addresses exist anywhere) · `is_new_customer` 0/1 · `channel` · `net_revenue_eur`
(after discounts, excluding tax) · `discount_eur` (informational; already inside
net revenue) · `product_cost_eur` · `shipping_cost_eur` · `payment_fee_eur`.
Whether a customer was in a test is held in `assignments`, never on the order.

**`refunds`** — `id` PK · `order_id` FK → orders · `external_id` UNIQUE ·
`refunded_at` · `amount_eur` · `restocked_cost_eur` (product cost recovered when
stock returns). The original order is never edited.

**`sessions`** — `client_id` FK · `date` · `channel` · `sessions` · UNIQUE
(`client_id`, `date`, `channel`).

**`ad_spend`** — `client_id` FK · `date` · `channel` · `spend_eur` · UNIQUE
(`client_id`, `date`, `channel`).

### Automations

**`automation_events`** — what the automations write: `id`, `source`,
`client_id`, `event_type` (`shop_data`, `alerts`, `report_draft`),
`external_id`, `payload`, `status` CHECK in (`accepted`, `rejected`,
`duplicate`), `reason`, `received_at`. A partial unique index allows one
`accepted` row per `source` and `external_id`: a redelivered event changes
nothing, but is still recorded as `duplicate`, so the quality metrics can count
it. A `rejected` event is kept with its reason but does not hold its id, so the
corrected batch is resent under the same id (decided 4 November: the scenario
can re-run the same batch without inventing versions). For shop-data batches also the control totals
`expected_rows`, `parsed_rows`, `expected_revenue_eur` and
`parsed_revenue_eur`. **A batch is all or nothing:** if the row count differs,
the revenue totals differ once rounded to the cent, or any row
fails validation, the whole batch is rejected, no row of it is written, and the
event is kept with its reason — so data-quality problems are counted, not lost. **`outbound_events`** — the outbox of ids-only announcements to
Make, written in the same transaction as the change they announce, as in v1.

## 4 · Measurement and ROI

**Three kinds of benefit** (from plan 60), chosen before any result exists:

| `benefit_type` | What counts | How it is measured |
|---|---|---|
| `contribution` | Extra contribution from the store's orders | Computed by `measure.py` from orders, refunds and the comparison |
| `avoided_cost` | Paid spending that genuinely falls — a cancelled service, a smaller invoice | Comparison `invoice`: the paid cost before and after, recorded at close with an `evidence_note`; confidence `documented` |
| `enabler` | Work others depend on: data, tracking, reliability | Comparison `none`, cost only, never a benefit figure; the reviewer checks the acceptance criterion stated in the hypothesis, and `adopt` means it was met |

**Freed staff hours are capacity, not money**, and never enter a benefit — the
same rule as v1 and every action plan.

**Contribution of one order** = net revenue − product cost − shipping cost −
payment fee − refunds + restocked product cost. Discounts are already inside net
revenue and are **never subtracted again**.

**The Growth P&L** — the store's health for one client and month, built from the
same order formula and placed at the top of the dashboard:

| Line | Calculation |
|---|---|
| Sessions × conversion × average order value | = net revenue — an identity (conversion = orders ÷ sessions, average order = net revenue ÷ orders) used to show which factor moved |
| Discounts | shown for information; already inside net revenue |
| **Net revenue** | Σ order net revenue (after discounts, excluding tax) |
| − Refunds | Σ refund amounts in the month |
| − Product cost | Σ product cost − Σ restocked product cost |
| − Shipping and payment fees | Σ shipping cost + Σ payment fee |
| **= Contribution before marketing** | |
| − Ad spend | Σ `ad_spend` in the month |
| **= Contribution after marketing** | |
| Contribution margin % | contribution before marketing ÷ (net revenue − refunds) — the guardrail figure, comparable with the client's profile margin |

**The Growth P&L is not the agency's result.** It is the context the drivers,
efficiency and guardrail metrics hang from. Store contribution moves for reasons
the agency did not cause, so it is never shown as, or added into, an action's
benefit or the system ROI; those come only from measured, incremental results.

**A missing cost is never zero.** An order whose product, shipping or payment
cost is missing makes every Growth P&L line that depends on it show as
*incomplete* rather than computed. A contribution result built from incomplete
orders cannot close an action. The same holds for the action's own costs (27
December, item 163): with one of them empty, its investment, net benefit and ROI
show as *incomplete*, and it cannot enter review.

**No cost is subtracted twice.** An action's costs leave out product, shipping
and discounts, which its measured contribution already has taken out, and also
advertising when one channel is measured.

**An action's measured benefit** (`benefit_type = contribution`), over the
action's measurement period (the window plus `post_period_days`):

- `holdout`: (contribution per assigned customer in `test` − contribution per
  assigned customer in `control`) × customers assigned to `test`, where
  "assigned" means a row in `assignments` and contribution is summed over each
  assigned customer's orders in the measurement period. Every assigned
  customer counts, including those who bought nothing. Confidence `holdout`.
- `before_after`: contribution in the window − contribution in the equal-length
  period immediately before, for the action's scope. Confidence `before_after`,
  shown as weaker evidence. **The scope** (decided 4 November, D1): an action's
  optional `scope_channel` names one channel; with it, only that channel's
  orders count and the change in that channel's ad spend is subtracted — the
  result is contribution *after media*, so media an action saves counts as
  benefit. Without it, the whole store is compared. A channel scope works only
  with `before_after` (a `CHECK` in the schema) and must be one of the client's
  channels.

**Which refunds count.** An action's result subtracts the refunds of orders in
its measurement period that were recorded (`refunded_at`) by the end of that
period. A refund recorded later never changes a closed action; it still counts
in the Growth P&L of the month it is recorded, as every refund does.

**Two economic views, never mixed:**

| View | Formula | Used for |
|---|---|---|
| **Action — full payback** | net benefit = measured benefit − setup cost − setup hours × rate − operating cost − operating hours × rate; ROI = net benefit ÷ total investment | Closing the pilot; the decision is `adopt` only if net benefit ≥ `hurdle_eur` |
| **Component — continuation** | monthly net = monthly benefit − monthly operating cost − operating hours × rate; ROI = monthly net ÷ monthly operating cost | Keep, improve or retire. Setup is already spent and does not count again |

**A running component's monthly benefit** — after adoption there is usually no
control group any more, so each component declares how its benefit is
measured, chosen by the reviewer when it is adopted:

| `measurement` | How each month's benefit is found | Confidence |
|---|---|---|
| `holdout_kept` | The component keeps a small permanent control group (for example 10%, as email flows and cart recovery allow); the app computes the month as the pilot's holdout, from `assignments`, over that month's new entrants only (customers assigned during the month) — so a buyer whose order falls in the next month is missed, and month-to-month figures are noisy | `holdout` |
| `pilot_estimate` | No control can be kept (a checkout change applied to everyone): the pilot's measured monthly result is carried forward, shown as *"estimate from the pilot of <month>"*; six months after it started the component becomes `review_due` and should be re-tested | `pilot_estimate` |
| `invoice` | An avoided cost: the paid cost before and after, recorded by an independent lead (§5) | `documented` |

Nobody types a benefit figure that the app can compute.

**System ROI for a client and month** = (Σ benefits − Σ operating costs) ÷ Σ
operating costs over its running components, counting **each benefit once**.
**Setup payback** is shown beside it: cumulative net benefit against total
setup cost since each component started.

**Each benefit is counted once.** A `benefit_key` names the outcome a figure
belongs to. Within a client and month, at most one `component_months` row may
carry a `measured_benefit_eur` for a given `benefit_key` — enforced with a
partial unique index. Two components that contribute to the same outcome share
the key; one carries the benefit, the other records cost only. When the key is
empty, the benefit belongs to the pilot: components from the same action share
it (decided 21 December, item 39).

**Six classes of metric**, each with a fixed role, for one client and month:

| Class | Role | Metrics in the MVP |
|---|---|---|
| **Outcome** | The verdict | Benefit, net benefit, system ROI against target, setup payback |
| **Driver** | Explains the outcome | Revenue, orders, conversion (orders ÷ sessions), average order value, repeat-purchase rate (customers with two or more orders in the trailing 90 days ÷ customers with one or more) |
| **Efficiency** | Cost of the result | CAC (paid acquisition spend ÷ new customers), CPA by channel (spend ÷ orders) |
| **Diagnostic** | Helps find causes | ROAS by channel (channel revenue ÷ channel spend), beside its break-even point |
| **Guardrail** | Stops destructive optimisation | Contribution margin % (Growth P&L) and refund rate (orders refunded in the period ÷ orders placed in the period, as the Growth P&L counts refunds — counting only the period's own orders would flatter every recent period, because refunds arrive days later) — the two fixed guardrails every action is checked on; refund value shown beside them |
| **Quality and risk** | Watches the system itself | Rejected and duplicate intake batches (intake quality = accepted ÷ received batches), incomplete cost data, failed automation and agent runs, report correction and rejection rates and cost per draft (§8), open alerts |

Only **outcome** metrics decide anything. A **guardrail breach** is margin %
more than **2 percentage points** below, or refund rate more than **1
percentage point** above, the client's average over the previous three months;
it is flagged next to the outcome even when ROI looks good. The two tolerances
are illustrative constants in `measure.py`, stated here so that random
variation in the data does not count as a breach. ROAS stays a diagnostic.
`hours_freed` is reported as capacity beside quality metrics, never as money.

**The metric vocabulary** — one set of names used by `primary_metric`, the
plan templates' `moves` tags and the dashboard: `contribution`, `revenue`,
`orders`, `sessions`, `conversion`, `average_order_value`, `new_customers`,
`repeat_rate`, `cac`, `cpa`, `refund_rate`, `margin_pct`, `avoided_cost`.

**The rating scale** (18 December 2026, success criterion A9; it replaces the
single 5% rule for *weak*). Each of the ten metrics below is compared with the
client's own average over the previous three months:

| Metric | Normal up to | Weak / strong | Very weak / very strong |
|---|---|---|---|
| Sessions, new customers, CAC, CPA | 10% | 10–25% | more than 25% |
| Orders, conversion, repeat rate | 10% | 10–20% | more than 20% |
| Average order value | 5% | 5–10% | more than 10% |
| Margin % | 2 points | 2–5 points | more than 5 points |
| Refund rate | 2 points | 2–4 points | more than 4 points |

*Strong* means good for the store, so a fall in CAC, CPA or refund rate. A change
exactly on a limit stays in the milder level. CPA is also *very weak* whenever it is
higher than what an order contributes before marketing. CAC has no such rule: a
first order may cost more than it leaves if the customer returns.

- **Only complete months are rated**: the shop data must reach the last day of the
  month, and cover the three earlier months in full. Otherwise the screen says why.
- **Thin data is rated with a "low confidence" label and the reason**, not left out
  (changed 18 December 2026). Two cases. *Repeat rate*, when there are fewer than 90
  days of orders behind the earliest month (all four months then look back the same,
  shorter time) or fewer than 30 repeat customers on average (the project's own
  choice; Roble Muebles has about 5). *Margin*, when orders have a missing cost: those
  orders are left out and counted on screen; a missing cost is still never zero, and
  the Growth P&L and the guardrails still show the month as incomplete.
- **CAC and CPA do not apply** to a store without ad spend, and the screen says so.
- **The limits are this project's own choice** (`LIMITS` in `measure.py`), not an
  industry standard. The guardrails keep their own, stricter limits (2 and 1 points).
- **The sector's median conversion is shown as context and never rates a store**
  (Littledata, Shopify stores, 14 September – 12 December 2026: Home & Furniture
  1.1%, Beauty & Skincare 2.6%).

**Where to grow** — the rule behind the dashboard panel (§7). The panel lists, for
each metric rated *weak* or *very weak*, the plans whose
`moves` tags include it, that suit the client's business model and purchase
frequency, and whose `data_fit` is not `no`. Orders are sessions × conversion,
so weak orders also list the plans for those two, each marked with the metric it
works through (added 18 December 2026). It never rates a store against a
benchmark. A consultant decides whether to start one.

**The action plan and its estimate** (18 December 2026, `action_plan.py`). Written
rules, not an AI: the same data always gives the same plan.

- **Order:** metrics rated with low confidence go last; then causes (conversion,
  sessions, orders, order value, repeat rate, new customers) before consequences
  (margin, CAC, CPA, refunds); then *very weak* before *weak*. Weak orders are
  covered by their weak cause, so a store with normal visits is never sent to SEO.
- **One plan per problem:** of the plans that suit the store, one the app can start,
  the quickest to prepare. A plan that covers two problems appears once.
- **The estimate** values the loss against the store's own previous three months:
  lost orders × what an order leaves before marketing; lost order value × orders ×
  margin; extra cost per customer × customers; extra refunds × what a refund costs.
  Three scenarios, 25, 50 and 100% of the loss recovered; the plan uses 25%. The
  percentages are this project's own assumptions, not a standard.
- **Each loss is counted once:** orders, conversion, sessions, new customers, repeat
  rate, CAC and CPA are views of the same lost sales, so the total takes the largest
  of them, plus order value, plus the larger of margin and refunds.
- **When to start:** *start now* if the 25% scenario leaves the plan's hurdle (€500)
  within the test itself; *worth testing* if it does so within six months, or if the
  data is thin; *wait* if not even then. Plans the app cannot start yet are *not sized*.
  Impact, evidence and effort are labels with fixed limits, shown apart and never
  combined into one score.
- **An action the client already adopted** is not proposed again. The plan says it is
  running and asks to check first that it still works.
- **Not included:** running costs, the time an action takes to work, and any effect
  beyond the loss. A metric that is normal or strong gets no estimate.
- Starting an action from the plan fills in its expected benefit (the 25% scenario
  over the plan's own window). The person may change it until review fixes it, and
  the measured result is shown next to it at closing.

**The paid ads check** (26 December 2026, `channel_metrics` in `measure.py`). For a month
that can be rated, the action plan shows each channel with ad spend: ROAS, break-even ROAS
(channel revenue ÷ what its orders leave before ads) and the euros left after ads. ROAS is
above break-even exactly when something is left. CAC and CPA are rated for the whole store
against its own past, so they can look normal while one channel loses money. It is a
warning: it does not rate a metric, change the order of the plan or decide an action.
With a missing cost the channel is *incomplete*. A store without ad spend does not see it.
It uses the store's own orders by channel, which do not prove the ads caused the sales,
and leaves out the agency's hours. It is not in the client report.

**The client report** (18 December 2026, `templates/client_report.html`). The same plan
as a document with the agency's name, to save as PDF from the browser: summary, KPI
review, diagnosis, actions, financial impact, roadmap and method. It separates what the
data shows from possible causes, which are marked as hypotheses with the data that would
confirm them. The fixed texts are in `data/report_texts.json`, summarised from the
original plans; no AI writes them when the report is opened. Every page says that the
store is fictional.

**Loading a store's data** (18 December 2026, `shop_import.py`). Two CSV files per
store, orders and daily sessions with ad spend, from the templates on the page. All
or nothing; every error gives its line. "Check only" shows how many metrics would be
rated and writes nothing. Days must follow on from the data already loaded, with no
gaps. Fictional data only: an email address as a customer code is refused. Order ids
are stored with the client's id in front, because two stores may use the same number.

**What the app never does:** count saved hours as money; treat ROAS or
platform-attributed revenue as a result; add ROI percentages together; add up
the example ROIs of the action plans; promise a result, or show one as more certain
than its evidence; let an AI agent calculate ROI or forecast results — agents may explain
figures the code has calculated.

## 5 · Workflow, roles and access

**An action's stages** are v1's (`lifecycle.ALLOWED`):
`submitted → assigned → in_review → approved → closed`, or `rejected` /
`cancelled`.

- **To enter review:** owner, hypothesis, primary metric (unless enabler),
  lifecycle stage, benefit type, expected benefit (unless enabler), a
  comparison that matches the benefit type, measurement window and
  post-period, every cost and the team's hours (0 where there is none), and a named reviewer who is a lead assigned to the client and is
  neither requester nor owner.
- **The prediction is fixed in review.** Once an action enters review, its
  window, post-period, expected benefit, primary metric, comparison, channel
  scope and hurdle cannot change. To change one, the action is cancelled and a new one opened,
  so the history shows both.
- **To close:** measured benefit and confidence (unless enabler), an
  `evidence_note` for an avoided cost, and a decision, certified by the named
  reviewer. For an enabler the decision records whether the acceptance
  criterion was met: `adopt` if it was.
- **No early close.** An action cannot be closed before its measurement period
  ends (`window_end` plus `post_period_days`) unless an
  `early_stop_reason` is recorded — "the metric looks good" is not one — and an
  action stopped early cannot be adopted.
- **Guardrails at close.** The reviewer sees margin % and refund rate over the
  window against the client's previous three months, with the tolerances of
  §4. If one is breached, `inconclusive`,
  `revise` or `reject` may be chosen even when net benefit clears the hurdle;
  `adopt` needs a `decision_note` saying why the breach is acceptable.
- **On `adopt`,** the reviewer is offered "add to the growth system", which
  creates a component linked to the action and sets how its monthly benefit
  will be measured (§4). Nothing becomes a component any other way.
- **A component's month:** for `holdout_kept` and `pilot_estimate` components,
  any assigned consultant or lead records the month's cost and hours and the
  app fills in the benefit — a typed benefit figure is ignored. For `invoice`
  components the whole month is recorded by an assigned lead who neither
  requested nor owned the origin action, the same independence as closing an
  action.

| Role | May |
|---|---|
| `consultant` | Read assigned clients; create and own actions for them; record component months' cost and hours (never a typed benefit); edit report drafts |
| `lead` | Everything a consultant may, plus review, approve, reject and close actions they are named on, and record `invoice` component months — never for actions, or components from actions, they requested or own |
| `admin` | Create clients, users, roles and assignments; read all clients; **no** sign-off bypass |
| `service` | Write through the signed API only |

**Client isolation:** every query that reads or writes client data filters on
`client_assignments` for the signed-in user (admin excepted for reading). A
consultant who changes an id in a URL gets `404`, not another client's data.
Enforced in the data-access functions, not by hiding links.

**Forms carry a CSRF token.** Every form POST includes a token tied to the
session and is refused without it, so another site cannot submit an approval,
a close or a month on a signed-in person's behalf. The signed API is exempt:
it authenticates each request by its own signature.

**The identity rule:** nobody approves, rejects or closes an action they
requested or own, whatever their roles; admin is no exception; with no eligible
reviewer the action stays blocked. `lifecycle.User` becomes multi-role
(`roles: frozenset[str]`), and its existing identity checks stay as they are.

## 6 · Routes

| Method | Path | Who | Does |
|---|---|---|---|
| GET/POST | `/login` · POST `/logout` | anyone · signed in | session |
| GET | `/` | signed in | the client portfolio: assigned clients with profile and system ROI against target |
| GET | `/clients/<id>` | assigned | **the growth-system dashboard** (§7) |
| GET | `/clients/<id>/details` | assigned | the dashboard's Details tab (§7) |
| GET | `/clients/<id>/action-plan` | assigned | the diagnosis, the ten ratings, the ordered actions and the estimate; prints as a report (§4) |
| GET | `/clients/<id>/action-plan/report` | assigned | the same plan as a client document, to save as PDF (§4) |
| GET/POST | `/clients/<id>/import` | assigned | check or load a store's two CSV files (§4) |
| GET | `/plans` | signed in | the plan library: the featured plans with the person's own stores each one suits, then the rest by discipline |
| GET | `/help` | signed in | how an action works, a glossary of the words on the screen, and what the app does not cover |
| GET | `/clients/<id>/plans` | assigned | all 72 plans, those that suit this client first; only featured plans offer "start an action" |
| GET/POST | `/clients/<id>/actions/new` | assigned consultant | new action, optionally from a template |
| GET | `/actions/<id>` | assigned | the action, its history and its measured result |
| GET/POST | `/actions/<id>/edit` | requester, owner or assigned lead | change the action's fields before review; the prediction is then fixed |
| POST | `/actions/<id>/assign`, `/review`, `/approve`, `/reject`, `/close`, `/cancel` | per §5 | stage changes through `lifecycle.py` |
| GET | `/review` | lead | actions waiting for this lead |
| GET | `/components/<id>` | assigned | month-by-month record |
| POST | `/components/<id>/months` | assigned consultant | record a month (or a correction) |
| POST | `/components/<id>/status` | named lead | keep, mark for review, or retire |
| GET/POST | `/clients/<id>/reports/<month>` | assigned; only a lead approves it for sending | review the drafted report |
| GET/POST | `/admin/clients`, `/admin/users` | admin | set-up |
| POST | `/admin/clients/<id>/active` | admin | deactivate or reactivate a client — never delete |
| POST | `/api/events` | named automation + HMAC signature (§8) | automation writes: `shop_data`, `alerts`, `report_draft`; idempotent |
| GET | `/api/metrics` | named automation + HMAC signature (§8) | aggregates for automations 2–4 — never raw orders |

## 7 · Screens

- **Portfolio** — each assigned client: name, business model, profile (average
  order, margin, frequency, budget), system ROI against its target, and a
  "fictional" badge.
- **Growth-system dashboard**, one client and month. The main view follows the
  storyline — diagnose, levers, proof, growth — and holds five panels:
  - **Store health — the Growth P&L** at the top: sessions, orders, conversion,
    average order, net revenue, contribution before and after marketing, and
    margin %, with *incomplete* lines marked; labelled as the store's figures,
    not the agency's result;
  - **Where to grow:** the ten metrics on the rating scale, with its limits, then
    each weak metric with the plans that target it (§4);
  - **Outcome (the scoreboard):** monthly operating cost, benefit, net, system
    ROI against target, ROI by month, and setup payback;
  - **Guardrail flags:** margin % and refund rate, flagged when beyond the
    tolerance;
  - **Components:** discipline, lifecycle stage, monthly cost, benefit, ROI,
    measurement, confidence and status (a `pilot_estimate` benefit is shown as
    *"estimate from the pilot of <month>"*), with pilots in progress.
- **Details tab** of the dashboard, the other metric classes (§4):
  - **Drivers:** revenue, orders, conversion, average order, repeat rate;
  - **Efficiency:** CAC and CPA by channel;
  - **Diagnostics:** ROAS by channel, labelled diagnostic;
  - **Quality and risk:** rejected intake rows, failed runs, open alerts;
  - **By lifecycle stage:** investment and benefit per stage, with
    *"Operations (no customer stage)"* as its own row, so the consultant sees
    where the system is strong or weak.
- **Plans** — all 72, those that suit this client first, each with what it
  moves and its data fit; the ten featured plans carry a "start an action"
  button.
- **Action** — the plan, primary metric and guardrails, costs, comparison,
  history, measured result, guardrails against baseline, net benefit against
  the hurdle, and decision (with the early-stop reason, if any).
- **Report** — the AI draft beside the editable final text, with approve,
  correct or reject (with a reason), and the AI-assisted label shown as it will
  be sent.
- **Review queue**, **component** record, and admin set-up pages.

Every figure on screen states its confidence where it has one; colour is never
the only signal.

## 8 · Automations

As in [`portfolio/portfolio-plan.md`](portfolio/portfolio-plan.md), re-mapped
on 4 November: reply to a new inquiry with a booking link (event, W4) · daily
shop-data intake (scheduled, W5) · approval routing to the named lead (human
approval, W7) · monthly client report drafted by a read-only AI and reviewed
before sending (scheduled AI, W8, written up W11) · optionally, a below-target
alert on `data.loaded` (event). The application computes every flag and figure;
Make only moves data and messages. The inquiry reply runs before a client exists
and does not touch the application, so it needs no service user or API secret. Design references in the action plans: 61 and 71 (intake and
validation), 70 (alerts), 69 and 50 (the report), 72 (idempotency, bounded
retries, unknown outcomes held for review).

Every automation and AI agent component also carries a **governance checklist**,
written in the Week 11 governance document rather than stored as fields: its
purpose, the data and permissions it has, where a person approves, what happens
when it fails, how its output is checked, what it costs each month, and its main
risk. Its runs and failed runs are recorded monthly (§3) and shown as quality
metrics (§4).

**Each automation has its own credentials and scope.** Every API request
carries two headers: `X-Automation`, the automation's name, and `X-Signature`,
an HMAC-SHA256 of the request body made with that automation's secret. The app
finds the active service user with that `automation_name`, takes the matching
secret from `config.py`, and checks the signature with a constant-time
comparison; an unknown or deactivated name, or a bad signature, is refused
before anything is read or written, and the service user is recorded as the
actor. Each automation is allowed only its own event types: the report automation
may read `GET /api/metrics` and write `report_draft`, nothing else. No route the
automations can reach changes ad budgets, bids or prices, publishes a report, or
edits or deletes shop data.

**The AI client report** is a draft until a person reviews it:

- `draft` → `sent` (approved, with or without correction) or `rejected` (with a
  reason); it never goes straight from the automation to the client.
- **Quality measures** from the stored reports: correction rate = sent with
  `was_corrected` ÷ reviewed; rejection rate = rejected ÷ reviewed; cost per
  draft = Σ `generation_cost_eur` ÷ drafts whose cost is known. A draft that needs heavy correction
  counts as lower quality, not as a success because text was produced.
- **Every sent report carries the label** *"AI-assisted report: drafted with AI
  assistance and reviewed by a person before it was sent."* — a product choice,
  kept even where the law asks for less.

**For the Week 11 governance document** (not settings in the app): the list of
prohibited actions above; the known limit that a component's monthly cost and
hours are recorded by the team without independent sign-off, so an understated
cost would inflate ROI; and a 10% change in spend as an *illustrative*
threshold above which any future tool proposing spend changes would need a
person's approval. In this app even a 1% change is only ever a recommendation —
nothing executes spend.

**Privacy and AI transparency (Week 11).** The GDPR page cites EU GDPR principles
(Article 5: purpose limitation, data minimisation, storage limitation) and the
Irish Data Protection Commission — not the Spanish regulator and law (AEPD,
LOPDGDD) that the growth research assumed. The research and its review date
Article 50 of the EU AI Act (transparency) from 2 August 2026, citing EUR-Lex
and the European Commission; **legal review is required** before relying on
that, and the label above is not a compliance conclusion.

## 9 · Fictional shop data

`scripts/generate_shop_data.py` writes six months of history (May–October 2026)
for three stores, with a fixed random seed so every run produces the same data
and tests can rely on it.

| Store | Average order | Margin | Frequency | Budget/month | Sessions/week | Conversion | Orders/week | Revenue/year | Refund rate | Returning share of orders |
|---|---|---|---|---|---|---|---|---|---|---|
| Luna Home (homeware) | €65 | 35% | occasional | €5,000 | 12,300 | 1.8% | ~221 | ~€750k | ~6% | moderate |
| Brote Cosmetics (skincare subscription) | €30 | 60% | monthly | €2,000 | 4,000 | 2.5% | ~100 | ~€156k | ~3% | ~45% |
| Roble Muebles (furniture) | €600 | 25% | rare | €12,000 | 6,000 | 0.6% | ~36 | ~€1.1M | ~8% | almost none |

All figures are fictional (baselines for Brote and Roble decided 2 November;
both also get an ROI target of 0.20, like Luna Home). The agency team is
fictional too: Ana Ruiz (admin), Marta Gil and Diego Sanz (leads), Lucía Vega
and Pablo Ortiz (consultants), plus one service user per automation. Ad spend
is roughly 8–15% of revenue in each store.

**Build order.** The generator is the largest hidden piece of work in the MVP,
so it is built for **Luna Home first**, complete with its past actions, and
only then extended to Brote Cosmetics and Roble Muebles. If time runs short,
the demo still works on one store.

The generator produces daily sessions and ad spend by channel, orders with
pseudonymous customers and realistic cost fields, refunds, noise, and weekly and
seasonal patterns for **all three stores**. **Effects for past actions** are
written in where the demo needs them, not everywhere:

- **Luna Home** — about four closed actions, measured with a holdout (with
  their `assignments`, including assigned customers who never buy, such as cart
  abandoners) or before/after, among them a failure: the promotional campaign
  (ROAS 3.0, ROI −0.17); and two running components with their monthly records;
- **Brote Cosmetics** — one action closed with a holdout: plan 20, email
  segmentation, over its four groups, with fictional prospects who never buy
  in the window counted as non-buyers in their group; so the same kind of
  action can be compared across two stores;
- **Roble Muebles** — one pilot still in progress.

The matching actions, components and monthly records are written with them, so
the dashboards have a history on day one.

**Returning customers** (corrected 18 December). Each returning order goes to someone
who first bought in the previous 90 days, including customers from before May. The
first version chose from everyone who had ever bought, so every store's repeat rate
fell each month with nothing wrong in the store. The correction changes only who
placed each returning order: amounts, dates, channels and test results are the same.

**Honesty rule:** the demo proves the app measures correctly, not that any
tactic works. Every fictional client carries `is_fictional = 1`, and the screen
says so.

**Changing the source later** (a Google Sheet from Week 4, exports or a Shopify
development store) changes who fills these tables, not the tables or the
calculations.

## 10 · Plan templates in the MVP

All 72 plans are loaded as read-only reference, with their `moves` tags and
data fit from [`plan-lever-map.md`](plan-lever-map.md), so "where to grow" can
point at any of them. Ten are **featured**, and only those can start an action
in the MVP: one per discipline, plus 12, 17, 28 and 39 (added 18 December 2026).

| Plan | Discipline | Typical benefit type | Why it is in the MVP |
|---|---|---|---|
| 03 Discounts | Ecommerce | contribution | Shows why discounts are never subtracted twice |
| 20 Email segmentation | Digital marketing | contribution | Fits the repeat-purchase store; verified against the full plan on 31 October. All four of its groups are used: lapsed, recent repeat and recent first-time customers come from the orders, and **prospects** (contacts who have never bought) are fictional pseudonymous codes the generator places in `assignments` — in real use they would come from an email platform's contact list, which the MVP does not connect |
| 30 Search terms | Performance marketing | contribution | Media saved and contribution in one result |
| 43 Purchase frequency | Digital growth | contribution | A reorder shortcut that moves the repeat rate; fully measurable from the fictional orders, and it fills the thin "repeat" stage |
| 50 Analytics agents | Agentic AI | avoided_cost | Also the design of the read-only client report |
| 65 Cart recovery | Automations | contribution | The classic running component; per-customer holdout |
| 12 Returns | Ecommerce | contribution | The refund rate had no plan that could start |
| 17 Commercial SEO | Digital marketing | contribution | Sessions had no plan that could start; the result is observational (before/after on the organic channel) |
| 28 Budget allocation | Performance marketing | contribution | CAC had no plan that could start; also moves CPA |
| 39 Activation | Digital growth | contribution | New customers had no plan that could start |

Plan 38 (experiment prioritisation) is not a featured template: it is a method
for comparing ideas rather than an action, and it shapes the planning screen
instead.

## 11 · Tests (Week 7)

Fixtures are small and separate from the generated demo data.

**Core and stretch** (decided 2 November). The **core** tests are built in Week
7 whatever happens: 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18,
20, 21, 23, 24, 27, 34 and 40 — correct money, security, independent sign-off
and human review of the AI. The rest are **stretch**, built if Week 7 leaves
time; the spec keeps them so the design stays complete.

1. Contribution of an order subtracts costs and refunds, adds restocked cost, and never subtracts the discount again
2. Holdout benefit uses every customer in `assignments`, including those who bought nothing, and a customer assigned to two actions counts in each
3. Before/after benefit compares equal-length windows and is labelled `before_after`
4. An action's net benefit and ROI include setup and operating costs and hours at the client's rate
5. `adopt` is refused when net benefit is below the hurdle
6. A component's continuation ROI excludes setup cost
7. System ROI counts each `benefit_key` once; a second benefit row for the same key and month is refused
8. An `enabler` never shows a benefit or an ROI figure
9. An `avoided_cost` result requires the `documented` confidence and an `evidence_note`
10. Saved hours, including `hours_freed`, never appear in any benefit or ROI
11. A requester or owner cannot approve, reject or close their own action, whatever their roles; admin included
12. With no eligible reviewer, an action cannot enter review
13. A consultant requesting another client's dashboard, action or component gets `404` — the IDOR test
14. A consultant cannot assign an action's reviewer from outside the client's assigned leads
15. A form posting `status`, `measured_benefit_eur` or `decision` directly is ignored — the mass-assignment test
16. `action_history` and `component_months` refuse `UPDATE` and `DELETE`
17. A status change and its history row are written together or not at all
18. `POST /api/events` refuses a request with no `X-Automation` header, an unknown or deactivated automation name, or a bad signature, writing nothing; a valid request is recorded with that automation's service user as the actor; a redelivered `external_id` changes nothing
19. A refund for an unknown order, or a row for an unknown client, is refused
20. `GET /api/metrics` returns aggregates only — no order rows, no customer references
21. A service account cannot sign in or approve anything
22. The generator with the fixed seed produces identical data twice
23. A person without a password hash, or a service account with one, is refused by the schema
24. Every connection has `foreign_keys` on; deleting a client, user or action is refused (`ON DELETE RESTRICT`), and a deactivated client leaves the portfolio but keeps its history
25. An action cannot enter review without a lifecycle stage
26. A guardrail breach (margin % more than 2 points below, or refund rate more than 1 point above, the previous three months' average) is flagged on the dashboard even when the client's system ROI meets its target, and a smaller change is not flagged
27. A shop-data batch whose row count or revenue total misses its control totals (a €0.01 difference included), or that has one invalid row, is rejected whole: no row is written, and the event is kept with its reason and counted in the quality metrics
28. The Growth P&L for a fixture month adds up line by line, shows the discount without subtracting it again, and its identity (sessions × conversion × average order = net revenue) holds
29. An order with a missing product cost makes the dependent Growth P&L lines *incomplete*, never computed as zero, and a contribution result built on it cannot close an action — a plain SQL `SUM()` silently skips missing values, so this is the failure the test exists to catch
30. Store-level contribution never enters an action's benefit or the system ROI: changing it leaves both unchanged
31. An action cannot enter review without a primary metric from the vocabulary (unless it is an enabler), and margin % and refund rate are checked on every action
32. Closing before the measurement period ends is refused without an `early_stop_reason`, and an action stopped early cannot be adopted
33. With a breached guardrail, `inconclusive` is accepted even when net benefit clears the hurdle, and `adopt` is refused without a `decision_note`
34. A report cannot be sent or rejected without a person's review; a rejected report keeps its reason, and only then can a new draft for that month be stored
35. Correction rate, rejection rate and cost per draft are computed from stored reports, and every sent report carries the AI-assisted label
36. The report automation's credentials can read `GET /api/metrics` and write `report_draft` only; any other event type is refused
37. The comparison must match the benefit type (`contribution` → `holdout` or `before_after`, `avoided_cost` → `invoice`, `enabler` → `none`), and an enabler enters review without a primary metric
38. A component month for a `holdout_kept` or `pilot_estimate` component ignores a typed benefit and stores the app's figure; an `invoice` month recorded by the origin action's requester or owner is refused
39. A `pilot_estimate` component becomes `review_due` six months after it started
40. Once an action is in review, a change to its window, post-period, expected benefit, primary metric, comparison, channel scope or hurdle is refused
41. "Where to grow" lists a plan only when its `moves` include a weak metric (for weak orders, also sessions or conversion), it suits the client's business model and purchase frequency, and its `data_fit` is not `no`; a metric rated normal or better lists nothing
42. An action's result subtracts refunds recorded by the end of its measurement period and ignores later ones; a refund recorded after the action closed leaves its result unchanged but appears in that month's Growth P&L
43. A form POST without the session's CSRF token is refused and changes nothing
44. A component month whose `client_id` differs from its component's client is refused by the schema
45. A rejected shop-data batch does not hold its `external_id`: the corrected batch resent under the same id is accepted, the rejection stays on record, and a further copy is a duplicate
46. With a channel scope, a before/after result counts only that channel's orders and subtracts the change in its ad spend; without one, the whole store is compared as before; a scope with a holdout, or a channel the client does not have, is refused
47. Each limit of the rating scale, in both directions: on the limit a metric keeps the milder level, just past it the next one; a CPA above what an order contributes before marketing is very weak even if it improved
48. A month whose shop data does not reach its last day, or without three full earlier months, is not rated and lists no weak metric
49. Repeat rate with less than 90 days of orders behind each earlier month, or fewer than 30 repeat customers on average, is rated with low confidence and says why; a collapse from enough customers to none is still rated
50. In the fictional data nobody returns more than 90 days after their first order, October's repeat rate is close to July's, and the past actions keep their results
51. Margin with a missing cost leaves that order out, is rated with low confidence and says how many; the Growth P&L stays incomplete
52. The action plan starts with the cause, does not repeat a plan, and is empty when nothing is weak
53. The estimate is the lost orders at what an order leaves, counts the same loss once, and fills in the action's expected benefit with the conservative scenario
54. The plan page works without data and is closed to other teams
55. Loading files: the templates load as they are, "check only" writes nothing, each kind of bad line is explained and nothing is loaded, an empty cost stays missing, Spanish Excel files work, and only the assigned team can load
56. Four very different example stores, loaded from their files, each give the plan for the problem put into them
57. The client report: the parts of the loss add up to the total, when to start follows the net benefit, the roadmap runs one test at a time, an adopted action is not proposed again, every plan that can start has its text, a store with nothing weak gets no actions, and only the assigned team opens it
58. The paid ads check: ROAS reaches break-even exactly when the channel pays for its ads, a missing cost is incomplete, the page names only the channels that lose, and a store without ads has no check
59. The interface: every table has its own name and no empty header, only the main action of a review is a main button, assigning again is secondary once the action can be sent, the action form can be left without saving, starting an action looks like a button, and each status has its own colour and always its word
60. The action form: title, hypothesis, discipline, benefit type and hurdle are required to create an action; the action page lists what review still needs, and that list agrees with the review check
61. The plan library offers a plan only in the stores the person is assigned to and that it suits; the store's menu stays on action and component pages; the top bar marks the section
62. When the action form is refused, the field that fails is marked, receives the cursor and carries its message, also for a screen reader
63. The help page needs a sign-in, is linked from every page and explains the app's own words
64. The help page says which areas of e-commerce the app does not cover
65. An action's costs by kind: an empty one stays unknown, leaves the totals unknown and stops the review; 0 is no cost; advertising is refused when one channel is measured; upgrading an older database changes no total of a closed action (`tests/test_action_costs.py`)
66. The project's own rules: a component's month with an empty cost or hours is refused; a number, date, month or signature the app cannot use is refused without a crash; a refused client, person or component month is explained and stays in the form (`tests/test_audit_rules.py`)
67. Every rule in the database refuses bad data: each required field, each CHECK, each value that may not repeat, and each relationship both ways (a row pointing at nothing, and deleting a row others point at); a rule added or removed without its test is noticed (`tests/test_every_constraint.py`)

## 12 · Security surface — what Week 8 should find

1. **Client isolation (IDOR):** can a consultant read or change another client's data by changing an id?
1a. **Cross-site requests:** does every form refuse a POST without the session's CSRF token?
2. **Sign-off independence:** can anyone approve or close their own work, or record an `invoice` month for their own component, through the route, not just the button?
3. **Mass assignment:** can a form set a status, a result or a decision directly?
4. **The forwarded approval link:** does opening it as someone else refuse the decision?
5. **API trust:** signatures, idempotency, unknown clients, unknown automation names, oversized batches — and **replay**: a resent event is refused by its `external_id`, but a timestamp inside the signature, with old requests refused, is the stronger control to weigh here.
6. **Prompt injection in the report:** only aggregates reach the model, and a person reviews every draft.
7. **Rewriting history:** do the triggers hold, and does any route try an update?
8. **Automation scope:** can one automation's secret write another's event types, or a partial batch slip past the control totals?

The full STRIDE analysis is revised for v2 in Week 8 ([`design/stride.md`](design/stride.md), still v1).

## 13 · Out of scope

Client logins or a client portal · live connections to Shopify, GA4 or ad
platforms inside the app · loading all 72 plans as active templates in the MVP ·
the 179 influence-model layers · autonomous AI actions · marketing-mix models,
LTV, NPV or long-range forecasting (the action plan's simple estimate is in, §4) ·
real customer data · payments · editing plan templates
in the app.

From the growth research, excluded on purpose:

| Excluded | Why |
|---|---|
| LTV forecasting | Not needed to measure current contribution or a pilot's result |
| Incremental ROAS | Incremental contribution already is the causal result; another return figure adds confusion |
| Customer data platform, data warehouse | The app's own tables are enough for three stores' data |
| Marketing-mix modelling | Needs far more history and media variation than the MVP has |
| Headless commerce | Unrelated to what the app does |
| Agents that move budgets or change prices; autonomous campaign execution | Breaks the rule that people approve; the app recommends and measures, people execute |
| The report's €30k–€800k investment figures | Illustrative, not verified |
| A daily reconciliation job and a configurable spend threshold | More than the MVP needs; batch control totals and the governance document cover them |

## 14 · Open decisions ❓

1. **Real users and the lecturer's agreement** to v2.

Decided on 2 November and written above: the €35 default rate, the delete
rule, and the Brote and Roble baselines. The design pack keeps its schedule —
ERD and roles for Week 5, DFD and STRIDE for Week 8, GDPR for Week 11.
