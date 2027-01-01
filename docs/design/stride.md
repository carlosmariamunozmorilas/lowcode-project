# Threat analysis — STRIDE (v2)

*Brought up to v2 by Claude Code on 9 December 2026 (Session 8). Each
mitigation and its status was checked against the code and the test names in
`tests/`. Where a row needs a decision, it says so and names the Sheet item;
the decision is Carlos's. T1, T9 and T22 were brought up to date and T26 to T32 were
added on 27 December. The v1 table is in git history.*

Brief requirement 5: *STRIDE applied to every flow that crosses a trust
boundary, with a mitigation for each threat.* The flows are numbered in
[`dfd.md`](dfd.md). Fourteen of them cross a boundary, and every one of those
appears below at least once.

The six questions, as the brief puts them: can someone pretend to be someone
else (**S**poofing), change data they should not (**T**ampering), deny an
action (**R**epudiation), see data they should not (**I**nformation
disclosure), stop the service (**D**enial of service), or gain rights they
should not have (**E**levation of privilege)?

**Status** says where each mitigation stands:

- **Built**: the code exists and the test named proves it (`pytest`, 158
  passing on 9 December).
- **In Make**: built in the scenario, with no automated test.
- **Not built** or **Open**: nothing yet, or a decision is waiting. The Sheet
  item is named.

## The application (F1)

| ID | STRIDE | Where | Threat | Mitigation | Status |
|---|---|---|---|---|---|
| T1 | Spoofing | F1 | Someone signs in as a colleague, or raises an action in someone else's name | Passwords hashed with Werkzeug scrypt; session cookie `HttpOnly` and `SameSite=Lax`; the requester is taken from the session, never from a form field | **Built** · `test_sign_in_and_out`. The cookie is marked `Secure` when `SESSION_COOKIE_SECURE=1`, which `docker-compose.prod.yml` sets for the hosted copy · `test_secure_cookie_follows_the_environment` |
| T2 | Tampering | F1 | An owner posts `status=closed` or a result in a form and grades their own work (mass assignment) | `read_form()` reads only the editable fields; status, result and decision are written only by the lifecycle routes | **Built** · `test_15_mass_assignment_is_ignored`, `test_15b_workflow_fields_are_never_edited` |
| T3 | Tampering | F1 | Another website makes a signed-in user's browser post a form (CSRF) | A per-session CSRF token checked on every POST | **Built** · `test_43_forms_without_the_csrf_token_are_refused` |
| T4 | Information disclosure | F1 | A consultant changes the id in a URL and opens another client's pages | Access is checked where the data is loaded; any client not assigned to the user is 404 | **Built** · `test_13_another_clients_pages_are_404`, `test_13b_admin_reads_every_client_but_cannot_change_one` |
| T5 | Elevation of privilege | F1 | A requester approves their own action, or calls `/actions/<id>/approve` directly | `lifecycle.check_transition()` on every lifecycle route: only the named, independent lead signs off; the schema refuses a reviewer who is the requester or owner | **Built** · `test_11_only_the_named_independent_lead_signs_off`, `test_14_reviewer_must_be_one_of_the_clients_leads`, `test_reviewer_is_never_requester_or_owner_in_the_schema` |
| T6 | Elevation of privilege | F1 | Anyone assigned to a client edits an action before review, or approves the monthly AI report | Only the requester, the owner or a lead may edit an action; only a lead may approve the report for sending. Named in the Week 8 forum post as an OWASP A01 risk | **Built** (Sheet items 35, 36; PRs #46, #47) · `test_35_a_consultant_who_is_neither_requester_nor_owner_cannot_edit`, `test_item36_a_consultant_cannot_approve_a_report_for_sending` |
| T7 | Repudiation | F1 | A reviewer approves an action and later denies having done it | Every status change writes an `action_history` row with the actor, in the same transaction; triggers make history and monthly records append-only | **Built** · `test_17_status_change_and_history_are_one_transaction`, `test_16_history_and_months_refuse_update_and_delete` |
| T8 | Information disclosure | F1 | Error pages leak stack traces, configuration or SQL | Debug only when `FLASK_DEBUG=1`, off by default; own 404 and 403 pages; secrets only from the environment | **Built**: Bandit found no B201 (debug) on 9 December. There is no custom 500 page; Flask's default shows no trace when debug is off |
| T9 | Denial of service | F1 | Password guessing against `/login` | Five wrong passwords in a row lock that account for 15 minutes, even for the right password; a right password clears the count (`schema/006_login_limits.sql`). Password hashes at the OWASP minimum for scrypt, N = 2^17 (item 132) | **Built** (Carlos decided 14 December 2026, Sheet item 125; PR #53, merged 19 December) · `tests/test_login_limits.py` |
| T26 | Spoofing | F1 | A link to the real sign-in page carries a `next` address that sends the person to another site after they sign in, for example to a copy of the page that asks for the password again | `login()` accepts only local paths; it refuses `//`, tabs, line breaks and backslashes | **Built** 27 December (S6 in [`../security-report.md`](../security-report.md)) · `test_sign_in_never_leaves_the_app` |

## The signed API (F9, F11, F13, F14)

| ID | STRIDE | Where | Threat | Mitigation | Status |
|---|---|---|---|---|---|
| T10 | Spoofing | F9, F11, F13, F14 | A forged call to the API records fake shop data or reads a client's figures | `X-Automation` names the automation; `X-Signature` is an HMAC-SHA256 with that automation's own secret, over the POST body or the GET path and query; compared in constant time; refused with 401 before anything is read | **Built** · `test_18_refuses_missing_header_unknown_name_or_bad_signature`, `test_a_read_signature_cannot_be_reused_for_another_client` |
| T11 | Tampering | F9, F11, F14 | A replayed or duplicated event records a batch, an alert or a report twice | `external_id` per event; a redelivery returns 200 "duplicate" and changes nothing; a second report for a month is refused with 409 | **Built** · `test_18b_accepts_a_valid_batch_once_and_records_its_automation`, `test_review_b_a_racing_copy_is_a_duplicate_not_a_crash` |
| T12 | Tampering | F9, F14 | A malicious or broken payload: wrong types, unknown client, oversized body, a batch that does not add up | Fields checked by type and length; parameterised SQL; bodies over 2 MB refused; a shop-data batch is all or nothing against its control totals; bad input is 4xx, never 500 | **Built** · `test_bad_input_is_refused_without_a_crash`, `test_oversized_body_is_refused`, `test_27_control_totals_reject_the_whole_batch` |
| T13 | Elevation of privilege | F9, F11, F13, F14 | One automation's secret is used for another's work, or to approve or close an action | Each automation may send only its own event types and read only its grants (`AUTOMATION_SCOPES`); service accounts cannot sign in; the API cannot change an action's status | **Built** · `test_36_report_automation_scope`, `test_only_the_routing_automation_reads_reviews`, `test_21_a_service_account_cannot_sign_in`, `test_service_account_cannot_move_an_action` |
| T14 | Information disclosure | F13, F11 | The routing and alert reads expose staff names and emails to anyone who calls the API | Signature required; only the `reviews` grant reads requester and reviewer; `/api/alerts` returns only the client's consultants' emails | **Built** · `test_only_the_routing_automation_reads_reviews`, `test_alerts_refuse_wrong_scope_bad_month_and_unknown_client` |

## Announcements (F10, F12)

| ID | STRIDE | Where | Threat | Mitigation | Status |
|---|---|---|---|---|---|
| T15 | Spoofing | F10, F12 | Someone who learns a Make webhook URL sends a forged announcement | Announcements carry ids only, and Make reads the true state over the signed API before acting, so a forged one cannot supply false figures or approve anything; each announcement is signed with `OUTBOX_SECRET`; the webhook URLs live in `.env`, not in the repository. **A3 and A4 do not check that signature**, so the URL is the only protection. A forged call can repeat a review request or an outcome email, make A3 send a real alert (even for another client or an older month, because the id received is placed in the address Make reads), and use up Make operations | Signing **built** · `test_outbox_sends_ids_only_signed_and_marks_delivered`. The missing check in Make: **accepted** (Carlos, 20 December 2026, Sheet item 127) while the data is fictional. Before real organisational data: check the signature in A3 and A4 |
| T16 | Denial of service | F10, F12 | Make is down, or a burst of changes uses up Make's monthly operations | One announcement per change; the outbox keeps undelivered rows in order and sends them later instead of retrying in a loop | **Built** · `test_outbox_keeps_rows_when_make_is_down_or_not_listening` |

## Emails, the AI provider and Google (F5–F8, F15–F17)

| ID | STRIDE | Where | Threat | Mitigation | Status |
|---|---|---|---|---|---|
| T17 | Spoofing | F5, F7 | Anyone who has the mailhook address makes A1 send mail; a forged sender makes A1 reply to someone who never wrote | The mailhook address is kept out of the repository; a filter drops automatic mail and Scaling's own address; one reply per address in 30 days (search of Sent) | **In Make** (`automation-01.md`) |
| T18 | Information disclosure · Tampering | F6 | The prospect's email, which is personal data, goes to the AI provider; text in the email tries to change the label (prompt injection) | A1 sends the first 100 characters of the subject and the first 2,000 of the text, with email addresses and phone numbers masked in the text; names and the subject are not masked. Only five labels are accepted and anything else becomes `other`; the label only routes the email, and the reply is a fixed template; the label is logged with no personal data | **In Make**. Five test emails were sent; the prompt injection did not get the inquiry label (`automation-01.md`). Provider and retention terms: [`ca1-data-handling-facts.md`](../portfolio/ca1-data-handling-facts.md), section 5 |
| T19 | Information disclosure | F14, F15 | Commercial figures or personal data reach the AI provider and are kept | `/api/metrics` sends aggregates, no email addresses, no order rows or customer references. It does send the client's name, closed actions' titles and alert messages | **Built** · `test_20_metrics_are_aggregates_only`, `test_metrics_carry_closed_actions_and_alerts_but_no_emails`. Provider and retention terms to name |
| T20 | Tampering | F14, F15 | An action title typed by a person carries instructions into the A5 prompt, or the draft turns "correlated" into "drove" | The data sits between `<<<DATA` markers and the prompt says it is data, not instructions; the confidence labels are passed in and must be kept; the result is saved only as a `draft`, and a person corrects or rejects it, and only a lead approves it; nothing reaches the client automatically; pages escape it (no `|safe` in the templates) | **Built** for the draft and the review · `test_34_report_needs_a_person_and_a_reason_to_reject`, `test_bad_report_draft_is_refused_without_a_crash`. No test of an injected title yet |
| T21 | Information disclosure | F16 | Emails put client and action details into inboxes and forwards | Emails go only to staff: the client's consultants, the named reviewer, the requester, the team. v1 promised "action number and link only"; in v2 the alert messages and routing reads include the client's name and the action title | **Changed from v1; accepted** (Carlos, 14 December 2026, Sheet item 126): the clients are fictional, a company name is not personal data, and the emails reach staff only. Before real organisational data: go back to number and link only |
| T22 | Denial of service | F16 | A Gmail connection fails and the error warning, sent through the same connection, fails with it | The warnings go through a second, fallback mailbox: A1 since 14 November, the error emails of A2 and A3 since 14 December (Sheet item 41). A2 and A3 write the run-log row first | **In Make**, tested 14 and 19 December. **Limit:** if the fallback mailbox fails too, nobody is told. On 24 December, 11:32–11:33 UTC, its Gmail permission had expired and A2 (twice), A4c and A5 stopped before their first step; they ran normally from 11:34. The cause is not known. Check the connection before relying on unattended runs (Sheet item 156) |
| T23 | Tampering | F8 | Someone with access to the feed Sheet changes figures, and A2 loads them | The control totals catch rows lost or changed in transfer. They come from the same Sheet, so they do not catch a deliberate edit. Keep the Sheet shared with as few accounts as possible | Control totals **built** · `test_feed_rows_carry_control_totals_that_match_their_orders`. The Sheet is private, open only to its owner (checked 20 December 2026, Sheet item 127) |
| T24 | Information disclosure | F17 | The run log collects personal data that is kept for longer than needed | A1 logs the label with no personal data. A2 to A5 log batch, alert and action ids, client names, dates and results; no person's name, email address or customer code was found in the 348 rows logged so far (fields in [`dfd.md`](dfd.md)). The Sheets are private to their owner | **In Make** (checked 20 December 2026, Sheet item 127). Nothing deletes old rows yet, and how long to keep them is not decided (Sheet item 172) |

## Inside the Make account (F18)

F18 does not cross a boundary, but the secrets it carries protect every
boundary-crossing flow to the API.

| ID | STRIDE | Where | Threat | Mitigation | Status |
|---|---|---|---|---|---|
| T25 | Information disclosure · Elevation of privilege | F18, then F9–F14 | Someone gets into the Make account and reads the four API secrets, which Make stores unencrypted in team variables | One secret per automation, each limited to its own scope (T13); secrets out of the repository; Carlos's decision of 16 November to keep them in team variables, reviewed 21 December: kept with limits for this submission, recorded as a limitation; 2FA on Make; only one member in the team | Scopes **built**. 2FA on, Carlos the only member, and all four secrets changed again: **in Make**, 24 December (Sheet item 24) |

## The server (planned, not deployed)

The app is not online yet. These rows describe the server planned in
[`../deployment.md`](../deployment.md); *rehearsed* means tried on the laptop on 27 December.
Rows marked ❓ need Carlos's decision before the deployment.

| ID | STRIDE | Where | Threat | Mitigation | Status |
|---|---|---|---|---|---|
| T27 | Tampering · Information disclosure | F1, F9–F14 | Someone on the network reads or changes what travels to the app | Caddy gives HTTPS and sends `http://` to it; the session cookie is `Secure`; port 5000 is closed to the internet | **Rehearsed**, with a test certificate |
| T28 | Spoofing | F1, F9–F14 | The free name (`sslip.io`) belongs to someone else, who could point it at another server | None of our own; a domain of Carlos's would remove it | **Open**: comes with the free name chosen on 20 December. ❓ Accept it while the data is fictional, or use an own domain |
| T29 | Elevation of privilege | Server | Someone gets into the server and reads `.env`, with every secret, and the database | Only ports 22, 80 and 443 open; `.env` readable by its owner only; the app runs as `appuser`, not as administrator | App user **built**; the rest **planned**. ❓ Port 22 is open to every address: limit it to Lightsail's own connection window or keep it |
| T30 | Spoofing | F1 | Someone signs in with the demo password, which is in the public repository | The server does not start without its own `DEMO_PASSWORD`; the public one is refused | **Rehearsed** |
| T31 | Denial of service | D1 | A failed update, a mistake or a deleted server loses the data | The file is on the server's disk, outside the container; a backup before every update, and steps to go back | **Rehearsed**. ❓ Backups are made by hand: decide how often, and where a copy outside the server is kept |
| T32 | Elevation of privilege | AWS account, server | Someone gets into the AWS account, or uses a known fault in the server's own programs | MFA on the main user (15 December); a second user limited to Lightsail | MFA **on**; second user **not created yet** (Sheet item 82). ❓ Nobody is named to update the server's programs |

## What this table does not cover yet

**Insiders with admin rights.** An admin can create users and clients. That
trust is deliberate; history and monthly records still cannot be edited by
anyone, including an admin (T7).

**The scanners' findings.** Line-level findings from Bandit, Semgrep and
pip-audit are triaged in [`../security-report.md`](../security-report.md), not
here.
