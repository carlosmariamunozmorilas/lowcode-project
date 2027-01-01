# Session 9: the container, checked again

*Run by Claude Code on 27 December 2026 on this laptop: Docker 29.10.1, Docker Desktop 4.102.0. The code is `main` at
`44710c3` plus the `.dockerignore` line below. Carlos ran the first checkpoint himself on 15 December.*

It ran as a separate copy, with its own name, port and empty volume, so the everyday container and its data were not
touched. The key was made up for the check, and no address or key of the Make automations was given to it.

| Check | 15 December | 27 December |
|---|---|---|
| Image size, limit 250 MB | 206 MB | 210 MB |
| User inside the container | `appuser` | `appuser` |
| `/login` answers | 200 | 200 |
| Data survives `down` and `up -d` | Yes, action 9 | Yes: the same 8 actions, 10,068 orders and 1 failed sign-in made just before |
| Ruff inside the container | Clean | Clean |
| Tests inside the container | 158 pass | 443 pass (366 + 77, in two parts) |
| Bandit inside the container (`-ll`) | 0 High, 9 Medium | 0 High, 0 Medium |

Output: [`container-checks-2026-12-27.txt`](container-checks-2026-12-27.txt). The 15 December figures come from the
to-do list (items 80 and 81); their output was not saved.

**Found and fixed.** `.dockerignore` did not list `local-ca1`, a private folder that Git ignores. An image built on this
laptop would have included it. No image already on the laptop had it, and a server that clones the repository never gets the
folder. After the fix it is not in the image, and neither is `.env` or any database file.

**Not checked:** HTTPS and the production file (`docker-compose.prod.yml`), last rehearsed on 20 December
([`deployment.md`](../../deployment.md)).

## Checked again after the rules audit, 1 January 2027 (item 165)

*Run by Claude Code on this laptop: Docker 29.10.2, Docker Desktop 4.103.0, the code of `main` at `6dd9d30`.* Same method:
a separate copy with an empty volume and made-up keys, deleted afterwards. It had no address of the Make automations.

| Check | Result |
|---|---|
| Image | 210 MB, user `appuser`, no `.env`, database or private folder inside |
| Tests inside the container | 759 pass (304 + 228 + 227, in three parts) |
| Ruff and Bandit (`-ll`) | Clean; 0 High, 0 Medium |
| Sign-in | Right password 200, wrong password 401 |
| Pages | Portfolio, a client and an action 200; an action that does not exist 404 |
| Data survives `down` and `up -d` | Yes: a new container, the same number of rows in all 18 tables, and the failed sign-in made just before |
| API, good requests signed by each automation's user | 200 |
| API, a badly written month (`2026-13`, `november`, `2026-1`) | 400, "month must look like 2026-10" |
| API, a body that is not JSON, is a list or is empty | 400 with the reason |
| API, unknown client, no permission, wrong key | 404, 403, 401 |
| Server log | One line per refusal; no Python error |

Output of the tests, tools and row counts: [`container-checks-2027-01-01.txt`](container-checks-2027-01-01.txt).

### One controlled run of the real automations, 1 January 2027, 21:57 UTC

With Carlos's yes, the same image ran on a copy of the local database with 31 December removed, behind a temporary public
address. For the run, that address was written in the five steps of A2, A3 and A4c that call the app.

| Automation | Expected | Result |
|---|---|---|
| A2 | Load 31 December for three stores | Three batches accepted (201). Orders, revenue, sessions, ad spend and refunds equal to the original day |
| A3, started by the app three times | One alert, already recorded | No new alert and no email |
| A4c | One reminder, for action 7 | One email, to the demonstration mailbox; Gmail's answer shows it in the inbox |

45 Make operations in total, no errors, and no refusal in the app's log. The run ids and log rows are in
[the facts about the automations' records, section 8](../ca1/audit-logging-facts.md). Afterwards the five steps were put back
and read, A2 and A4c were switched off again, the address was closed and the copy was deleted.

**Not run:** the real A5, because it would have drafted December's reports with paid AI and marked the month as done. Its copy
ran the same day, against an app that already had the audit corrections, and stopped before the AI step. A4 was not run, and A1
does not call the app. The link in the reminder email does not open: it uses the team variable, which holds an old address until deployment.
