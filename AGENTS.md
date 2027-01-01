# Project rules for AI coding agents

This file tells any AI coding agent (Cursor, GitHub Copilot, Gemini CLI, Claude Code and others) how to work on this project. Read it before making changes, and follow it every time.

*Adapted from the Session 5 kit (CCT, 11 November 2026). Four kit rules were
changed to match how this repository already works; each change is marked
**(adapted)**. The fourth, rule 4, was added on 14 December (item 37).*

## About this project

- **What the app does, in one or two sentences:** Scaling, a consulting tool for a
  small (fictional) growth agency, also called Scaling, that advises several online stores. Every
  growth action is a bounded test with a prediction fixed before it starts, an
  approval, a measured result and a decision; adopted actions become running
  components of the client's growth system, judged on contribution ROI.
- **The main things (entities) the app stores:** users and their roles, clients
  (the stores), plan templates, actions and their history, test assignments,
  components and their monthly results, client reports, and the stores'
  shop data (orders, refunds, sessions, ad spend), plus the events exchanged
  with the Make automations. 18 tables in all.
- **How they connect:** one client has many actions, components, orders,
  sessions and ad-spend rows; one action has many history rows and assignments
  and may become one component; one component has many monthly results; one
  order has many refunds; one user can hold several roles and be assigned to
  several clients.
- **The full data model lives in:** `docs/data-model.md`. Treat it as the source of truth. If the code and that file disagree, stop and ask me.

### Decisions I have made (kept up to date)

| Decision | What I chose | Why |
|---|---|---|
| Name | **Scaling** for the project, the app and the fictional agency (18 Dec). The old working name, MarketingOps, stays only in historical records (Week 3 files, v1 specification, applied schema files) and in the database file name `marketingops_v2.db` | Scaling a business is the main purpose of any digital marketing or ecommerce agency: helping businesses to grow and optimising their profit without requiring an increase in costs |
| Deleting a parent row that still has children (every relationship) | RESTRICT; clients and users are deactivated (`is_active = 0`), never deleted | Deleting a store would harm the people who need to look up its actions and results: the context of that data would be lost and orphan records could remain. Deactivating it prevents future use without destroying the history |
| How the schema is applied | `flask --app app init-db` from `schema/002_v2.sql` then the numbered files after it (003 to 007); `flask --app app upgrade-db` for an older database; not the kit's `migrate.py` (decision 12A, 14 Nov; 003 added 14 Dec, item 34) | It is the procedure used in this deployment, and I would not call the two methods equivalent without a check. Checked on 21 Dec: `init-db` builds the full schema and loads the 72 plans (the server's first start builds its demo database with the same code, `create_schema()` in `db.py`); `migrate.py` contains no schema changes of its own and cannot apply these files (`docs/data-model.md`, *Health check*) |
| Password storage | Werkzeug scrypt (recorded in the specification, 28 Oct) | Passwords must not be stored in readable form. A slow, irreversible hash lets the app check them at sign-in without keeping the original text, and makes them harder to recover if someone gets hold of the database |
| Missing costs | stay missing (NULL) and mark a result incomplete; never counted as zero. Known limit: a component's month written outside the app, with no cost, would get a 0 (item 168, `docs/data-model.md`) | An empty cost means we do not know it, not that it is 0. Counted as 0, the ROI could be artificially inflated or impossible to calculate, because the cost is part of the formula |
| A rejected shop-data batch | frees its `external_id`; only an accepted batch holds it (4 Nov) | A rejected batch never became part of the valid data, so it must not hold its identifier for good. Freeing it lets the batch be corrected and sent again under the same identifier; the rejected attempt and its cause are kept, so it can be traced |
| Where the automations' signing keys live in Make | Team variables (readable in Make), one key per automation with its own permissions, plus the mitigations in `docs/portfolio/automation-strategy.md` (16 Nov, confirmed 17 Nov, kept with limits 21 Dec) | Variables the whole team can read are an excessive risk: anyone with access can use or copy the keys. They stay for this submission only with limits (who can see them, rotation), recorded as a limitation; the next step is a secrets mechanism with restricted access |

## Technology

- Python with **Flask** for the web app, **SQLite** for the database. Use SQLite syntax, never MySQL or PostgreSQL syntax (for example `AUTOINCREMENT`, never `AUTO_INCREMENT`).
- Use only Python's built-in `sqlite3` module. Do not add an ORM (such as SQLAlchemy) unless I ask for one.
- Keep things simple enough that a beginner can read them.

## Database rules

1. **(adapted)** **The schema lives in `schema/002_v2.sql` plus the numbered files after it** (`003_assignments_primary_key.sql`, `004_rules_as_triggers.sql`, `005_ad_delivery.sql`, `006_login_limits.sql`, `007_action_costs.sql`, listed in `SCHEMA_FILES` in `db.py`; `schema/001_initial.sql` is the retired Week 3 slice). A new database gets them all with `flask --app app init-db`; an older one gets the missing ones with `flask --app app upgrade-db`. The kit's `tools/migrate.py` is kept for comparison only.
2. **Never edit a migration that has already been applied.** To change the database, add a new numbered file. Never "fix" things by deleting the database.
3. **(adapted)** **Every database connection must run `PRAGMA foreign_keys = ON`.** In this app that one function is `connect()` in `db.py`; every part of the app, the tests and the generator use it. SQLite ignores foreign keys without it. The one exception (decided 1 January 2027, item 169): two course tools, which the app does not use. `tools/sql.py` switches them on only with `--fk`, and `tools/check_db.py`, which only inspects, does not.
4. **(adapted)** **Only parameterised queries.** Values always go in through `?` placeholders, for example `conn.execute("SELECT * FROM loan WHERE id = ?", (loan_id,))`. Never put a value into SQL with f-strings, `.format()`, `%` or `+`. The one exception (decided 14 December, item 37): an f-string may insert **table or column names that come from a fixed list in the code**, never from a form, a URL or an API body. Every such line carries a comment saying where the names come from, plus `# noqa: S608  # nosec B608`.
5. **Constraints belong in the database:** `NOT NULL` for required fields, `UNIQUE` for things that must never repeat, `CHECK` for allowed values and limits, `FOREIGN KEY` for every relationship.
6. **Never choose an `ON DELETE` behaviour by yourself.** Whether deleting a parent row blocks (`RESTRICT`), deletes its children (`CASCADE`) or empties the link (`SET NULL`) is a business decision. Ask me, then record my answer and the reason in `docs/data-model.md`.
7. **The database is the app's memory.** Do not store app data in Python lists, dictionaries or global variables. Data must still be there after the app is stopped and started again.
8. Database files (`*.db`) are never committed to Git. Make sure `.gitignore` contains `*.db`.

## Web app rules

- If something is asked for that does not exist (for example `/loans/999`), return a **404 Not Found** page, never a crash (500).
- If the database rejects data (a constraint fails), show the user a friendly message and keep them on the form. Do not show a Python error page.
- **No secrets in code.** Passwords, API keys and secret keys come from environment variables (for example `os.environ["SECRET_KEY"]`), never typed into a `.py` file.

## Tests

- **(adapted)** Write tests with **pytest**, as the existing suite does (`python -m pytest`).
- For every constraint, write a test that tries to put **bad data** in and checks it is **rejected**: a duplicate, a value the CHECK rule forbids, a missing required field, a row pointing at something that does not exist, and the delete rule in action.
- Write one test that proves data survives closing and reopening the database file.
- Tests must use a temporary database, never the real `app.db`.

## How to work with me

- Change only what I asked for. Do not rewrite files I did not mention.
- Explain what you did in plain English. I am not a professional developer.
- **An item is not done until it is completely done** (rule added 19 December). Before marking a to-do item "Done", check:
  1. every requirement in the item's own text, one by one, against the real file, page or record, not from memory;
  2. every place that mentions it (documents, README files, to-do notes, captions, links, numbers): they all agree, and no "pending", "still to do" or outdated note about it is left;
  3. small details: wording, dates, names, numbering, broken links, layout.

  If anything is left, finish it or keep the item "In progress" and say exactly what is missing. Work that belongs to another item must be written in that item before this one is closed. If finishing needs my approval or my own writing, ask me; never close the item around it.
- **At the end of every reply, list any decision you made that I did not specify** (names, types, limits, delete behaviour, libraries, anything). Use the heading "Decisions I made that you did not specify". If there were none, say so.
