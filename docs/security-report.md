# Security report — MarketingOps v2

Session 8, security scanning. Baseline scanned **9 December 2026** on branch
`docs/session-08-security` (base commit `c188e44`, the same code as `main`).

> **Who wrote what.** The facts below (commands, counts, file and line, what the
> flagged code does) were gathered and written by Claude Code from the scan
> outputs in [`security/`](../security/). Every judgement is Carlos's: the
> *Real?* and *Action* columns, the decisions and the discussion are marked ✍️
> and left blank on purpose. CA2 does not allow the AI to write them.

## How the scans were run

The commands follow the Session 8 solution sheet. They ran in the project's
`.venv` on Windows 11 with Python 3.

| Tool | Version | Command | Output |
|---|---|---|---|
| Bandit | 1.9.4 | `bandit -r . -x ./.venv,./tests -f json -o security/bandit-before.json` (and `-f txt` for the readable copy) | [`bandit-before.json`](../security/bandit-before.json), [`bandit-before.txt`](../security/bandit-before.txt) |
| Semgrep | 1.188.0 | `semgrep --config=p/python --metrics=off --json -o security/semgrep-before.json .` | [`semgrep-before.json`](../security/semgrep-before.json) |
| pip-audit | 2.10.1 | `pip-audit -r requirements.txt` · `pip-audit -r requirements-dev.txt` · `pip-audit` (the whole `.venv`) | [`pip-audit-before.json`](../security/pip-audit-before.json), [`pip-audit-dev-before.json`](../security/pip-audit-dev-before.json), [`pip-audit-venv-before.json`](../security/pip-audit-venv-before.json) |
| pip freeze | — | `python -m pip freeze` | [`pip-freeze.txt`](../security/pip-freeze.txt) |

Notes on scope:

- Bandit scanned 4,683 lines, `tests/` and `.venv/` excluded as the sheet says.
  It still scans `experiments/`, `scripts/` and `tools/`.
- Semgrep scanned only files tracked by git (27 targets, 151 rules). The rules
  were downloaded from the Semgrep registry; `--metrics=off` stopped it sending
  usage data. No code was uploaded.
- `pytest` before any change: **158 passed**.

## Summary

| Tool | Before (9 Dec) | After (20 Dec) | Again (27 Dec) |
|---|---|---|---|
| Bandit HIGH | 0 | 0 | 0 |
| Bandit MEDIUM | 11 | 2 | 2 |
| Bandit LOW | 25 | 8 | 8 |
| Semgrep ERROR (blocking) | 3 | 2, both false positives (S1, S2) | The same 2 |
| Semgrep WARNING | 2 | 2 | 2 |
| pip-audit, `requirements.txt` (the app) | 0 | 0, after fixing 1 new advisory (P5) | 0 |
| pip-audit, `requirements-dev.txt` | 1 advisory (listed twice by the tool) | 0, after the same fix | 0 |
| pip-audit, whole `.venv` | 13 advisories in 4 packages (the tool lists 20 rows, with repeats) | 0, after the same fix | 0 |

The *After* column is the scan of 20 December, on the merged code; what is left
and why is under *After the fixes* below. The last column is the same scan on the
code of 27 December; a wider one that day found S6, under *Scanned again*.

## Bandit findings

### MEDIUM (11)

| # | ID | Conf. | File:line | What the flagged code does | Real? ✍️ | Action ✍️ |
|---|---|---|---|---|---|---|
| B1 | B608 SQL built from strings | Med | `routes/actions.py:149` | `INSERT INTO actions (…)`: the column names are the keys of the form values, read through `read_form()` from the fixed `TEXT_FIELDS`, `MONEY_FIELDS` and `INT_FIELDS` lists, plus four set in code; every value goes through `?` | False positive | Kept and marked (item 37, PR #48) |
| B2 | B608 | Med | `routes/actions.py:250` | `UPDATE actions SET {sets}`: column names from the same form fields, only the ones that changed; values through `?` | False positive | Kept and marked (item 37, PR #48) |
| B3 | B608 | Med | `routes/actions.py:277` | `UPDATE actions SET {sets} … AND status = ?` in `move()`, used by the lifecycle routes: column names from the `updates` the route code passes in, plus `status`; values through `?` | False positive | Kept and marked (item 37, PR #48) |
| B4 | B608 | Med | `routes/admin.py:35` | `INSERT INTO clients (…)`: column names from the fixed `CLIENT_TEXT` and `CLIENT_NUMBERS` tuples; values through `?` | False positive | Kept and marked (item 37, PR #48) |
| B5 | B608 | Med | `measure.py:587` | `report_quality()`: joins either `WHERE client_id = ?` or nothing into the query; the client id goes through `?` | False positive | Kept and marked (item 37, PR #48) |
| B6 | B608 | Med | `scripts/generate_shop_data.py:247` | The fictional-data generator's `INSERT INTO actions (…)`: column names from the generator's own dictionaries; values through `?` | False positive | Kept and marked (item 37, PR #48) |
| B7 | B608 | Med | `scripts/generate_shop_data.py:538` | `SELECT COUNT(*) FROM {t}` for five table names written in the code | False positive | Kept and marked (item 37, PR #48)  |
| B8 | B608 | Low | `scripts/build_metric_templates.py:796` | The f-string is the Markdown text of the document the script writes. It is not sent to the database | False positive: not SQL | Kept and marked (item 37, PR #48) |
| B9 | B310 `urllib` URL open | High | `outbox.py:22` | `urllib.request.urlopen()` posts announcements to the Make webhook URLs read from the environment; `timeout=5` is set | Real | Fixed: only https addresses are used (PR #55)|
| B10 | B104 binds all interfaces | Med | `experiments/week02/tool-b/run-1/app.py:22` | `app.run(host='0.0.0.0', …)` in a Week 2 tool-comparison experiment, not part of the app |False positive | Not changed: Week 2 evidence, kept unedited|
| B11 | B104 | Med | `experiments/week02/tool-b/run-2/app.py:21` | The same, in the second run of that experiment | False positive | Not changed: Week 2 evidence, kept unedited |

### LOW (25)

| # | ID | Count | Where | What the flagged code does | Real? ✍️ | Action ✍️ |
|---|---|---|---|---|---|---|
| B12 | B101 `assert` used | 23 | `scripts/build_metric_templates.py:524–659` | Self-checks in the script that builds `docs/metric-templates.md`. Python drops `assert` when run with `-O` (decision D4, Sheet item 59) | Real | Fixed: explicit checks instead of assert (PR #56) |
| B13 | B311 `random` | 1 | `scripts/export_shop_feed.py:76` | `random.Random(FEED_SEED)`: a fixed seed so the fictional shop-data feed is the same every run | False positive | Not changed: fixed seed for repeatable fictional data, not a secret |
| B14 | B311 `random` | 1 | `scripts/generate_shop_data.py:296` | `random.Random(SEED)`: the same, for the fictional seed data | False positive | Not changed: fixed seed for repeatable fictional data, not a secret |

Bandit found no HIGH. The 8 B608 lines are the same ones behind decision D3
(Sheet item 37); Ruff counts 12 for the same rule (S608).

## Semgrep findings (p/python)

| # | Rule | Severity | File:line | What the flagged code does | Also found by | Real? ✍️ | Action ✍️ |
|---|---|---|---|---|---|---|---|
| S1 | `tainted-sql-string` | ERROR | `routes/actions.py:149` | The same `INSERT INTO actions` as B1. Semgrep follows the data from the request into the SQL string | Bandit B1 | False positive | Kept and marked (item 37, PR #48) |
| S2 | `tainted-sql-string` | ERROR | `routes/admin.py:35` | The same `INSERT INTO clients` as B4 | Bandit B4 | False positive | Kept and marked (item 37, PR #48) |
| S3 | `nan-injection` | ERROR | `routes/admin.py:32` | `float(request.form.get(k, ""))` for the admin's new-client numbers. `float()` accepts the text `nan` and `inf`. The action form's `read_form()` refuses both (`routes/actions.py:70–71`); this admin form has no such check | — | Real | Fixed: the form refuses nan and inf (PR #54) |
| S4 | `avoid_app_run_with_bad_host` | WARNING | `experiments/week02/tool-b/run-1/app.py:22` | The same `host='0.0.0.0'` as B10 | Bandit B10 | False positive | Not changed: Week 2 evidence, kept unedited |
| S5 | `avoid_app_run_with_bad_host` | WARNING | `experiments/week02/tool-b/run-2/app.py:21` | The same as B11 | Bandit B11 | False positive | Not changed: Week 2 evidence, kept unedited |

## Dependency findings (pip-audit)

`requirements.txt` was already pinned (`==` on all seven packages), so no
`pip freeze > requirements.txt` was needed. On 9 December the app's own dependencies had
**no known vulnerabilities**; one appeared later (P5).

| # | Package | Installed | Advisory | Aliases | Fixed in | Where it comes from | Ships with the app? | Action ✍️ |
|---|---|---|---|---|---|---|---|---|
| P1 | pytest | 8.3.5 | PYSEC-2026-1845 | GHSA-6w46-j5rx-g56g, CVE-2025-71176 | 9.0.3 | `requirements-dev.txt` | No | Fixed: pytest 9.0.3 (commit 8b06dc7) |
| P2 | pip | 25.0.1 | PYSEC-2026-1795, -1796, -2875, -2876, -196, -3721 (6) | — | 25.3 to 26.2 (the latest fix is 26.2) | The installer inside `.venv` | No | Fixed: pip 26.3.1 in a rebuilt .venv |
| P3 | mcp | 1.29.0 | CVE-2026-59951, -115563, -116684, -116685, -116686 (5) | — | 1.30.0 | A dependency of Semgrep | No | Fixed: removed with the rebuilt .venv (Semgrep installed on its own) |
| P4 | wcmatch | 8.5.2 | CVE-2026-132276 | — | 11.2 | A dependency of Semgrep | No | Fixed: removed with the rebuilt .venv (Semgrep installed on its own) |
| P5 | python-dotenv | 1.1.1 | PYSEC-2026-2270 | GHSA-mf9w-mj56-hr94, CVE-2026-28684 | 1.2.2 | `requirements.txt`; found on 20 December, not in the baseline | **Yes** | Fixed: python-dotenv 1.2.2 |

What the advisory says, for P1: pytest up to 9.0.2 on Unix uses predictable
`/tmp/pytest-of-{user}` folders, which can let another local user cause a
denial of service or possibly gain privileges.

### Two dependency facts found during the scan

- **Semgrep and the app cannot share one install.** Semgrep 1.188.0 needs
  `click` below 8.5, and `requirements.txt` pins `click==8.5.0`. Installing
  Semgrep into `.venv` quietly downgraded `click` to 8.4.2 (see
  `pip-freeze.txt`), so the `.venv` no longer matches `requirements.txt`.
  `pip-audit -r requirements-dev.txt` refuses to resolve if Semgrep is added
  there, so `requirements-dev.txt` now pins Bandit and pip-audit and only
  names Semgrep in a comment.
- **The tests passed with `click` 8.4.2** (158 passed), but `.venv` no longer
  matched `requirements.txt`.

**What was done (14 December 2026).** Item 124: Semgrep 1.188.0 was installed
on its own with `uv tool install`, outside `.venv`, and `click` went back to
8.5.0. Item 70, finding group 7: `.venv` was rebuilt from
`requirements-dev.txt`, which removed the libraries Semgrep had left behind
(P3 `mcp`, P4 `wcmatch`); pip was updated to 26.3.1 (P2); pytest was raised to
9.0.3 (P1). Afterwards `pip check` found no conflicts, the tests passed (158 on
this branch, 225 on the code branches), and `pip-audit` found no known
vulnerabilities in `requirements.txt`, `requirements-dev.txt` or the whole
`.venv`.

## After the fixes: scan facts (20 December 2026)

Gathered by Claude Code; the discussion stays Carlos's to write.

**What was scanned.** `main` at `c75c041`, with every fix merged (PRs #44, #46
to #50, #52 to #56), using the same commands and tool versions as the baseline.
The app has grown since then: Bandit read 7,981 lines (4,683 before) and Semgrep
32 files (27 before). Tests on the same code: **311 passed**; Ruff: no findings.

| Tool | What is left | Output |
|---|---|---|
| Bandit | 0 HIGH. 2 MEDIUM: B10 and B11, the Week 2 experiments. 8 LOW: B311 `random`, below. 9 lines skipped by their `# nosec B608` marker (item 37) | [`bandit-after.json`](../security/bandit-after.json), [`.txt`](../security/bandit-after.txt) |
| Semgrep | 2 ERROR: S1, now `routes/actions.py:203`, and S2, now `routes/admin.py:53`. 2 WARNING: S4 and S5, the Week 2 experiments | [`semgrep-after.json`](../security/semgrep-after.json) |
| pip-audit, `requirements.txt` | 1 advisory found (P5), then 0 after the update | Found: [`pip-audit-dotenv-found.json`](../security/pip-audit-dotenv-found.json) · after: [`pip-audit-after.json`](../security/pip-audit-after.json) |
| pip-audit, `requirements-dev.txt` and the whole `.venv` | The same one, then 0 | [`pip-audit-dev-after.json`](../security/pip-audit-dev-after.json), [`pip-audit-venv-after.json`](../security/pip-audit-venv-after.json) |

Gone since the baseline: B9 (`urlopen`, PR #55), B12 (the 23 `assert`, PR #56)
and S3 (`nan-injection`, PR #54).

**New: P5, a library the app ships with.** `python-dotenv` 1.1.1 reads the
`.env` file. Its functions `set_key()` and `unset_key()`, which *write* to that
file, could be tricked into overwriting another file. The app never calls them,
so it was not exposed. Decided by Carlos on 20 December: update to 1.2.2, the
version that fixes it. The 311 tests pass with it and Flask still loads `.env`.
The earlier scans missed it because the code scanned on 9 and 15 December did
not have this library in its `requirements.txt` yet.

**The 8 `random` lines (B311).** All use a fixed seed, so the fictional data is
the same every run; none makes a password, key or token. Decided by Carlos on
20 December: false positives, not changed, for the same reason as B13 and B14.

| File | Lines |
|---|---|
| `scripts/generate_shop_data.py` | 312, 534 (was B14), 736 |
| `scripts/export_shop_feed.py` | 92 (was B13), 99 |
| `scripts/example_stores.py` | 73, 91 |
| `scripts/load_shop_feed.py` | 82 |

**S1 and S2 are still reported.** The lines are marked for Ruff (`# noqa: S608`)
and Bandit (`# nosec B608`), and Semgrep reads neither marker. Decided by Carlos
on 15 December: they stay as they are, justified in writing as false positives
(item 37), with no `# nosemgrep` marker, so Semgrep keeps counting 2 ERROR.

Not scanned: the operating-system packages inside the Docker image. These three
tools read the Python code and its libraries only.

## Scanned again (27 December 2026)

Gathered by Claude Code, because the app changed after 20 December (costs by
kind, a help page, a plan library, a clearer action form).

**The same scan.** `main` at `dee005c`, with the same commands and tool versions,
leaving out one private folder that Git ignores. Bandit read 8,120 lines and
Semgrep 32 files. Nothing new: the findings are the ones of 20 December, some on
other lines (S1 is now `routes/actions.py:229`; two `random` lines of
`generate_shop_data.py` are now 537 and 739). 437 tests pass; Ruff: no findings.
Outputs: `security/*-2026-12-27.*`.

**A wider scan.** Semgrep with two more rule sets, `p/flask` and
`p/security-audit`: 229 rules on 229 files, 23 findings
([`semgrep-wide-2026-12-27.json`](../security/semgrep-wide-2026-12-27.json)). It
could not read part of the `Dockerfile` (from line 30). Four findings are the ones
above; the other 19:

| # | Rule | Count | Where | What was found | Real? ✍️ | Action ✍️ |
|---|---|---|---|---|---|---|
| S6 | `open-redirect` | 1 | `auth.py:221` | After sign-in the app goes to the page named in `?next=`. It refused `//other-site`, but not the same address with a tab between the two slashes (`/%09/other-site`): tried in a test, the app answered with a redirect to `//other-site`. Someone must first open such a link and then sign in; the link does not reveal the password | | |
| S7 | `open-redirect` | 1 | `routes/clients.py:184` | The address is built by `url_for`, so it is always a page of this app; only the month comes from the request | | |
| S8 | `dynamic-urllib-use-detected` | 1 | `outbox.py:27` | The same line as B9: only `https` addresses from the configuration are used | | |
| S9 | `unquoted-attribute-var` | 15 | `templates/action_form.html` | The `bad()` macro writes whole attributes, with their quotes. The field names and help ids in it are fixed in the template | | |
| S10 | `react-insecure-request` | 1 | `docs/evidence/session06/table-tree-check.mjs:4` | A Session 6 check that talks to a browser on the same computer (`127.0.0.1`); not part of the app | | |

**S6 is fixed.** Carlos decided on 27 December to fix it. The app now also refuses
an address with a tab, a line break or a backslash, and goes to the home page
instead. The test was written first: `tests/test_login_redirect.py`, where three of its six
cases failed before the change. Semgrep still reports the line: it sees a redirect
to a value from the request, not the check before it.

## Triage and discussion ✍️

*Carlos to write (Sheet item 71): for each finding above, real, false
positive or accepted risk, and why; what was fixed and in which commit; the
reason for anything left. Uses decisions D3 (item 37, the SQL lines) and D4
(item 59, the `assert` lines). Every HIGH or blocking finding is fixed or
justified in writing; `pytest` runs after each fix.*

## Not found by any scanner

The scanners read code line by line. They do not check who is allowed to do
what. Two such questions were raised in the Week 8 forum post as OWASP A01
(broken access control) risks. Both are decided, built and tested:

- Anyone assigned to a client could edit an action before review (decision D16,
  Sheet item 35). Now only the requester, the owner or a lead can (PR #46).
- Anyone assigned to a client could approve the monthly AI report (decision
  D17, Sheet item 36). Now only a lead can approve it for sending (PR #47).

The threats the design pack expects, and where each one stands, are in
[`design/stride.md`](design/stride.md).
