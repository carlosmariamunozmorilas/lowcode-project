# CA2 write-up: checked facts

*Gathered by Claude Code on 27 December 2026 from the code, the tests and GitHub (to-do items 99 to
105). **Facts, not text to paste.** The design-decision analysis, the security findings discussion, the
accessibility review and the limitations section are Carlos's to write: the brief does not permit AI there.*

## 1 · Testing (item 101)

**759 tests pass**, run with `python -m pytest` on 1 January 2027. Growth: 90 (2 November), 158
(2 December), 311 (20 December), 759 (1 January). The last jump is mostly one file, `test_every_constraint.py`: 7 functions that run 271 times,
once or more per database rule. Test functions by file; one function can run as several tests:

| Area | Files in `tests/` | Functions |
|---|---|---|
| Rules of an action and its costs | `test_lifecycle.py` 23, `test_action_costs.py` 16 | 39 |
| Measuring results | `test_measure.py` | 30 |
| Growth action plan and paid ads | `test_action_plan.py` 27, `test_paid_ads.py` 7 | 34 |
| Pages, roles and forms | `test_app.py` 31, `test_interface.py` 12, `test_action_form_defaults.py` 9, `test_admin_numbers.py` 2, `test_audit_rules.py` 17 | 71 |
| The signed API and automations | `test_automation_api.py` 21, `test_api.py` 12, `test_api_bad_input.py` 4, `test_webhook_addresses.py` 4 | 41 |
| Database rules | `test_schema.py` 16, `test_constraints.py` 11, `test_every_constraint.py` 7 | 34 |
| Sign-in | `test_login_limits.py` 8, `test_login_redirect.py` 1, `test_secure_cookie.py` 1 | 10 |
| Data and scripts | `test_ad_delivery.py` 11, `test_generator.py` 6, `test_export_feed.py` 2, `test_metric_templates_checks.py` 2, `test_load_feed.py` 1 | 22 |

**Not covered by the automated tests:**

- How much of the code the tests reach: no coverage tool is installed, so there is no percentage.
- The Make scenarios. They were tested by hand ([run records](../evidence/automation-runs-2026-12-13.md)).
- A real browser. The tests ask the app for pages directly; browser and screen-reader checks were
  separate and are in the [UI review](../week06-ui-review.md).
- Many people using the app at once, or its speed under load.
- The live server: the app is not online yet.
- **Nothing runs the tests automatically.** The repository has no GitHub Actions workflow. They are run
  on the laptop before each change is merged.

**Defects:** 38 in [`week07-bugs.md`](../week07-bugs.md): 12 found by the audit against the project's own
rules, 10 by extra checks or the second AI reviewer, 7 by running the app, 4 by tests, 3 in Make and 2 in design.

## 2 · Privacy, credentials and secrets (item 102)

- What personal data there is, on what basis, for how long and who sees it: [`gdpr.md`](../design/gdpr.md).
  All of it is fictional. The retention periods are approved (items 134 and 172). Nothing in the
  app applies them: they are a known limit with a manual procedure.
- What reaches Make and the AI provider: [data handling facts](../portfolio/ca1-data-handling-facts.md).
- Secrets come from the environment or a `.env` file that Git ignores. [`.env.example`](../../.env.example)
  has names and no values. Where each key lives: [automation strategy](../portfolio/automation-strategy.md).

## 3 · What the audit trail shows (item 102)

| Question after an incident | Can the app answer it? | Where |
|---|---|---|
| Who created, assigned, sent, approved, rejected, cancelled or closed an action, and when? | **Yes.** The database refuses to change or delete these rows | `action_history` |
| Which data load or event arrived, and was it refused? | **Yes**, with the reason | `automation_events`; calls refused before that, such as a wrong signature, in the server log since 1 January |
| Was an announcement delivered to Make? | **Yes**, the delivery time | `outbound_events` |
| Who approved or rejected a monthly report? | **Yes** | `client_reports` |
| Who edited the figures of an action before review, and what were they before? | **No.** An edit replaces the old value and leaves no history row | `routes/actions.py`, `edit()` |
| Who added a user or a store, or deactivated a store? | **No** | `routes/admin.py` |
| Who signed in, when, and from where? | **No.** Only the current count of failed attempts and the end of a lock. Carlos's decision, 27 December; criterion C6 is expected to be partly met | `users` |

**Monitoring today:** nothing checks by itself that the app answers, and there is no alert. The app's own log
holds a few warnings and every refused API call. CloudTrail starts when the app is deployed.

## 4 · Licences and ownership

- The app has an MIT licence, © 2026 Carlos María Muñoz Morillas ([`LICENSE`](../../LICENSE)).
- Licences declared by the installed packages: **BSD** for Flask, Werkzeug, Jinja2, click, itsdangerous,
  MarkupSafe and python-dotenv; **MIT** for gunicorn and blinker; **Apache-2.0 or BSD-2** for packaging.
- Which code is generated: [AI-usage log](../ai-usage-log.md#which-parts-are-generated).
- Not checked: Anthropic's terms on who owns generated code. Cite them in the AI Fluency declaration.

## 5 · Out of date or unsupported: do not copy

| Where | It says | Checked on 27 December |
|---|---|---|
| Hosting costs in [`platform-comparison.md`](../platform-comparison.md) | Prices of 2 December | Look at them again before citing |
| [`success-criteria.md`](success-criteria.md) B rows | Criteria for the live app | Not met yet: not deployed |
