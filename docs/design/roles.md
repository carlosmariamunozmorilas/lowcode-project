# Roles and where they are enforced

Brief requirement 3: *at least 2 roles, enforced on the data itself, not only by
hiding buttons or screens.* MarketingOps v2 has four roles. The interface hides
what a person may not do as a courtesy; the control is always on the server,
and the tests below call the routes directly as the wrong person and expect a
refusal.

This page describes the code on `main` as of 2 December 2026
(`auth.py`, `lifecycle.py`, `routes/`, `schema/002_v2.sql`).

## The roles

| Role | Who, in the agency | Signs in? |
|---|---|---|
| `consultant` | Works on the stores they are assigned to: proposes actions, does the work, records results | yes |
| `lead` | A senior consultant who may also be **named as the reviewer** of an action, and approves, rejects and closes it | yes |
| `admin` | Agency operations: creates clients, people, their roles and their client assignments | yes |
| `service` | One user per Make automation, so the record names an actor instead of a blank | **no**: no password; reaches only the signed `/api/` routes |

**A person may hold several roles** (table `user_roles`), for example
`lead` + `admin`. The approval rules are applied **by identity, not by role**:
nobody signs off an action they requested or own, whatever roles they hold, and
`admin` is no exception. With no eligible lead, an action stays where it is.
`service` is never combined with a person's roles (the admin form offers only
`consultant`, `lead` and `admin`).

**On top of the role, two relationships decide what a person may do:**

- **Client assignment** (`client_assignments`): a person sees and changes only
  the stores they are assigned to. Everyone else gets **404**, not the data and
  not a hint that it exists.
- **Their part in one action**: its requester, its owner, or its **named
  reviewer**.

## What each role can create, read, update and delete

C = create · R = read · U = update · D = delete · — = nothing.
"Assigned" means assigned to that action's or component's client.

| Data | consultant (assigned) | lead (assigned) | admin | service |
|---|---|---|---|---|
| **Clients** | R | R | C · R · deactivate or reactivate (every client) | R (list of active clients, `GET /api/clients`) |
| **Users, roles, client assignments** | — | — | C · R | — |
| **Actions** | C · R · U before review · assign the ones they requested · cancel the ones they requested or own · send the ones they own to review | as consultant, plus assign or cancel any; approve, reject, send back and close **only when named reviewer and neither requester nor owner** | R every client; changes only where also assigned | R one action (`GET /api/actions/<id>`, approval routing only); never moves a stage |
| **Action history** | R (written by the app, never by a person) | R | R | — |
| **Components** | R · record a measured month | R · record a month · **invoice months only if independent of the origin action** · keep, review or retire | R | — |
| **Component months** | C · R (append-only) | C · R (append-only) | R | — |
| **Client reports** | R · send or reject the AI draft (a rejection needs a reason) | R · send or reject | R | C a draft (`report_draft` automation only) |
| **Shop data** (orders, refunds, sessions, ad spend) | R (through the dashboard) | R | R | C (`shop_intake` only) · R aggregates (`/api/metrics`, `/api/alerts`: `below_target_alert` and `report_draft` only) |
| **Automation and outbound events** | — | — | — | C through the signed API only |

**Nobody deletes anything on the record.** Clients and users are deactivated,
actions are cancelled, a month is superseded by a new row. Every foreign key is
`ON DELETE RESTRICT`, and `action_history` and `component_months` refuse
`UPDATE` and `DELETE` at the database level.

## Where each rule is enforced

Five layers, from the outside in. A request that gets past one still meets the
next.

| Layer | What it enforces | Where |
|---|---|---|
| 1 · Sign-in | Only active people with a password hash can sign in; a service user never can. Every form `POST` carries the session's CSRF token | `load_user()`, `login()`, `check_csrf()` in `auth.py` |
| 2 · Role | Admin pages need `admin`; the review queue needs `lead` | `@role_required` in `auth.py`, on `routes/admin.py` and `routes/review.py` |
| 3 · Client assignment | Every page and form that loads a client, action, component or report goes through `get_client()`: not assigned → **404**. Admin may read every client but change only those they are assigned to | `get_client()` and `assigned_client_ids()` in `auth.py`, called by `routes/clients.py`, `actions.py`, `components.py`, `reports.py` |
| 4 · The lifecycle rule | May *this* person move *this* action to *that* stage? Only the owner sends to review; only the named lead, neither requester nor owner, signs off; review needs a hypothesis, metric, window, comparison and a named reviewer who is an assigned lead; closing needs the evidence, its label and a decision. Fields only the workflow writes (`status`, `measured_benefit_eur`, `confidence`, `decision`…) are refused from forms, and the prediction is frozen once in review | `check_transition()`, `check_sign_off()`, `check_edit()`, `may_record_invoice_month()` in [`lifecycle.py`](../../lifecycle.py), called before every write |
| 5 · The database | The reviewer is never the requester or the owner; a service user has no password and a person always has one; history and months cannot be edited or deleted; a month must carry its component's client; foreign keys are checked on every connection (`PRAGMA foreign_keys = ON` in `connect()`) | `CHECK` constraints and triggers in [`schema/002_v2.sql`](../../schema/002_v2.sql); `db.py` |

**Automations** have their own gate: every `/api/` call names its automation in
`X-Automation` and signs the request with **that automation's own secret**
(HMAC-SHA256). Each automation has a fixed scope in `config.py`
(`AUTOMATION_SCOPES`): the shop-data intake may only send shop data, the
approval routing may only read reviews, and so on. A wrong scope is refused
before anything is read or written. An automation can bring data in; it can
never move an action's stage or sign work off.

## The tests that prove it

All in `tests/`, run with `python -m pytest`.

| Rule | Test |
|---|---|
| Another client's pages are 404 for a consultant | `test_app.py::test_13_another_clients_pages_are_404` |
| Admin reads every client but cannot change one they are not assigned to | `test_app.py::test_13b_admin_reads_every_client_but_cannot_change_one` |
| The reviewer must be one of the client's assigned leads | `test_app.py::test_14_reviewer_must_be_one_of_the_clients_leads` |
| Workflow-only fields posted in a form are ignored | `test_app.py::test_15_mass_assignment_is_ignored` |
| Only the named, independent lead signs off | `test_lifecycle.py::test_11_only_the_named_independent_lead_signs_off`, `test_11b_the_named_lead_may_approve` |
| A service account cannot move an action | `test_lifecycle.py::test_service_account_cannot_move_an_action` |
| A service account cannot sign in | `test_app.py::test_21_a_service_account_cannot_sign_in` |
| Invoice months need an independent assigned lead | `test_lifecycle.py::test_38b_…`, `test_app.py::test_38b_…` |
| Forms without the CSRF token are refused | `test_app.py::test_43_forms_without_the_csrf_token_are_refused` |
| History and months refuse update and delete | `test_schema.py::test_16_history_and_months_refuse_update_and_delete` |
| The schema refuses a reviewer who is requester or owner | `test_schema.py::test_reviewer_is_never_requester_or_owner_in_the_schema` |
| The schema refuses a service user with a password, or a person without one | `test_schema.py::test_23_schema_refuses_mismatched_accounts` |
| Unsigned, unknown or wrongly signed automation calls are refused | `test_api.py::test_18_refuses_missing_header_unknown_name_or_bad_signature` |
| An automation is held to its own scope | `test_api.py::test_36_report_automation_scope`, `test_automation_api.py::test_alerts_refuse_wrong_scope_bad_month_and_unknown_client` |
| A read's signature cannot be reused for another client | `test_automation_api.py::test_a_read_signature_cannot_be_reused_for_another_client` |

## The approval deadlock — decided

In a small team, the rule that the reviewer must be someone other than both the
requester and the owner can leave nobody eligible. **Decided on 28 October
2026:** the rule stays, and such an action **stays blocked**. There is no admin
override, silence never counts as approval, and an overdue decision is reminded
(automation A4c), never bypassed. The reasoning belongs in the Week 11
governance policy.

## Found while writing this page

Two things the code does that the table above states plainly but nobody has
decided on purpose. Neither is changed here.

- **Any person assigned to a client may edit an action before review**, not
  only its requester or owner (`routes/actions.py`, `edit()`: it checks the
  client assignment and `check_edit()`, not who the person is to the action).
- **Any person assigned to a client may send or reject the monthly AI report**
  (`routes/reports.py`). This matches the role table in
  `specification-v2.md` §5 ("edit report drafts" is a consultant right), but
  no lead is required to approve what is sent to a client.
