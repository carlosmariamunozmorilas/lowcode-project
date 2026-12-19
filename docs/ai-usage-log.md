# AI-usage log: MarketingOps v2 (Scaling)

This log is a graded part of CA2 and feeds the AI Fluency declaration
(Delegation, Description, Discernment, Diligence). Prompts are pasted exactly
as typed. **The log starts on 14 November 2026.** Earlier AI work is recorded
elsewhere in the repository: the tool comparison in `experiments/week02/`, the
Week 3 review in `docs/week03-review.md`, and Gemini's reviews of the
specification and the code in `experiments/spec-v2-review/` and
`experiments/v2-code-review/`.

The fields marked ✍️ (the decision and why) are Carlos's to write.

## Tools I used

| Tool | Version or plan | What I used it for |
|---|---|---|
| Claude Code | desktop app, Claude Opus 5.5 | building and testing the app, the Make automations through Make's API, documents |
| Gemini | 3.1 Pro (High), signed in | independent reviews of the specification (2 Nov) and the code (2 Nov) |
| ChatGPT | free | third tool in the Week 2 comparison |

## Log entries

---

### Entry 1: Test the webhook with bad input (Session 4, Block 2)

- **Date:** 2026-11-14
- **Tool:** Claude Code (Claude Opus 5.5)
- **Task (why I used AI here):** ✍️
- **Prompt (verbatim):** answering Claude Code's offer to *"send the app's
  signed `POST /api/events` the bad inputs the brief lists … show that each one
  gets a 400 error, not a crash"*:

  ```text
  Yes, webhook tests
  ```

  and, after it reported that 100,000-character values were accepted:

  ```text
  Cap long values first
  ```

- **What it produced:** `tests/test_api_bad_input.py` (30 bad-input cases) and
  fixes in `routes/api.py`: 11 inputs that crashed with a 500 now get a 4xx;
  length limits on ids and text. Pull request #34.
- **Decision:** ✍️ Accepted / Modified / Rejected
- **Why:** ✍️
- **What I checked:** ✍️ *(the tests were run: full suite 129 passed, ruff clean)*
- **Decisions the AI made that I did not specify:** the limits (100 characters
  for ids, 200 for other short text, 20,000 for a report draft); which status
  codes to use (400 for a malformed body, 422 for bad rows); checking all four
  row lists before writing anything; the 30 test cases themselves.
- **Commit:** `d2957d3 Refuse bad webhook input with a 4xx instead of crashing`

---

### Entry 2: Answer 21 open decisions in one message

- **Date:** 2026-11-14
- **Tool:** Claude Code (Claude Opus 5.5)
- **Task (why I used AI here):** ✍️
- **Prompts (verbatim):**

  ```text
  give me the complete to do list, put separately all the items that implies making decision i could answer all at the same time with one prompt
  ```

  ```text
  give me all the recommendations you can and above the options point the one you would recommend me
  ```

  The answer was written in Spanish; English translation (the original is in
  the session transcript): *"OK, I'm going to choose the options from the
  recommendation list I asked you for a moment ago, so I'll tell you them one by
  one. 1A, 2A, 3B, 4A, 5A, 6B, 7A, 8A, 9A, 10A, 11A, 12A, 13A, 14A, 15A, 16A,
  17A, 18A, 19A, 20A, 21A."*
- **What it produced:** a decision list with a recommendation and a reason for
  each; the choices recorded in the to-do list and acted on (PRs #31, #34, #35;
  automation 1's signer and fallback warning in Make).
- **Decision:** ✍️
- **Why:** ✍️ *(every recommendation was taken: worth a sentence on whether
  that was judgement or delegation)*
- **What I checked:** ✍️
- **Decisions the AI made that I did not specify:** the wording of each option
  and which one to recommend; the fallback warning's text in Make.
- **Commit:** `5d0c87c` (PR #31), `d2957d3` (PR #34), PR #35

---

### Entry 3: The Session 5 lab on an app whose schema already existed

- **Date:** 2026-11-14
- **Tool:** Claude Code (Claude Opus 5.5)
- **Task (why I used AI here):** ✍️
- **Prompt (verbatim):**

  ```text
  Session 5 lab first
  ```

  (choosing between the Session 5 lab and the automation 1 AI step, which
  Claude Code had offered as the next two items)
- **What it produced:** the kit added with three rules adapted (`AGENTS.md`);
  `docs/data-model.md` with the field tables generated from the schema, a
  Mermaid ERD and four things to look at; `tools/check_db.py` run and its
  output saved; the restart test done in the browser on a scratch database;
  `tests/test_constraints.py` (13 tests); the predict-then-prove sheet.
- **Decision:** ✍️
- **Why:** ✍️
- **What I checked:** ✍️
- **Decisions the AI made that I did not specify:**
  - generating the field tables from the SQL instead of writing them by hand;
  - writing the data model after the schema, and saying so at the top of it;
  - adapting three kit rules in `AGENTS.md` (`flask init-db`, `connect()`,
    pytest) instead of following them as written;
  - leaving the 11 f-string lines flagged by `check_db.py` unchanged, for
    Carlos to decide;
  - which constraint tests to write, and a fixed-SQL helper in them so the new
    file adds no f-string;
  - a scratch copy of the demo database for the restart test, and a second
    launch configuration (`restart-test`, port 5001) to run it.
- **Commit:** `153c310`, `f8c0c64`, `5697082`, `582f909`

---

### Entry 4: Build v2 from the specification (added on 2 December, before the log started)

- **Date:** 2026-11-02 (recorded on 2026-12-02 from the session transcript; the log
  itself started on 14 November)
- **Tool:** Claude Code (Claude Opus 5.5)
- **Task (why I used AI here):** ✍️
- **Prompt (verbatim):** after the specification v2 and its reviews were merged:

  ```text
  do now everything you can do from spec v2
  ```

- **What it produced:** the whole v2 application in one pass: the 18-table
  schema (`schema/002_v2.sql`), `db.py`, `config.py`, `auth.py` (Werkzeug scrypt,
  client isolation, CSRF), `lifecycle.py` and `roi.py` rewritten or extended, the
  new `measure.py`, seven route blueprints, 14 templates, the signed API, the 72
  plan templates as data, the fictional shop-data generator, and 90 passing tests.
  47 files changed. It also wrote `docs/v2-build-notes.md`, listing nine places
  where the build departed from the specification and six bugs it fixed while
  building (see `docs/week07-bugs.md`, rows 6–11).
- **Decision:** ✍️
- **Why:** ✍️
- **What I checked:** ✍️ *(the departures were reviewed and accepted the same day,
  PR #28; a second assistant reviewed the code the same day, PR #29)*
- **Decisions the AI made that I did not specify:** the nine departures listed in
  `docs/v2-build-notes.md` (CSRF, the stage on plan templates, `client_id` on
  component months, the event type and partial unique index on automation events,
  the refund-rate definition, the where-to-grow tolerance, the edit and active
  routes, template defaults, fictional names), accepted or settled on 2 November; the file and
  blueprint structure; the test cases.
- **Commit:** `b893061 Build v2 from the specification: schema, rules, screens, API, data and tests` (PR #27)

---

### Entry 5: An AI step that sorts automation 1's inbound email (added on 13 December)

- **Date:** 2026-11-14, 20:03 UTC (recorded on 2026-12-13 from the session transcript;
  the session hit its usage limit at 20:15, before this entry or `automation-01.md`
  could be written)
- **Tool:** Claude Code (Claude Opus 5.5), building in Make through Make's API
- **Task (why I used AI here):** ✍️
- **Prompt (verbatim):** after choosing option 5A ("add an AI step to automation 1")
  in the list of 21 decisions (entry 2), and reading the assistant's plan for it:

  ```text
  Yes, build it
  ```

- **What it produced:** in automation 1, an AI step (Make's own AI provider, small
  model) that gives each inbound email one label (`inquiry`, `job_seeker`,
  `supplier`, `spam`, `other`), a check that turns any unknown answer into `other`,
  a log Sheet with no personal data, and a router: only an `inquiry` gets the
  fixed reply. The prompt is quoted word for word in `automation-01.md` §4. The
  email goes between markers as "data, not instructions"; the AI's answer never
  goes into an email.
- **Tested:** on 13 December, with five emails from the personal test address
  (one per label, one of them a prompt injection asking for the inquiry label and
  a 50% discount). Each got the expected label; the injection was labelled
  `other`. Results in `automation-01.md` §7.
- **Decision:** ✍️
- **Why:** ✍️
- **What I checked:** ✍️
- **Decisions the AI made that I did not specify:** Make's own AI module rather
  than its "Categorize text" module (which hides its prompt); the small model; the
  five labels and their definitions; `other` as the safe default; what the log
  Sheet records; the wording of the team email.
- **Commit:** this entry and the documentation, `fix/automation-decisions-135-137`
  (13 December). The Make scenario itself is not in the repository.

### Entry 6: Fix item 139 and test automation 1's AI step on 20 emails (13 December)

- **Date:** 2026-12-13, 01:35–01:55 UTC
- **Tool:** Claude Code (Claude Opus 5.5), in Make through Make's API and in this repository
- **Task (why I used AI here):** ✍️
- **Prompt (verbatim):** with a screenshot of the assistant's three "Where you're
  exposed" points (item 139, only one prompt version for automation 1, personal
  data sent to the AI provider):

  ```text
  fix that
  ```

  then, after the assistant's plan and its recommendation to send the AI less text:

  ```text
  Yes, add minimisation
  ```

  and, after reading the results of v1, v2 and v3:

  ```text
  Yes, switch to v3
  ```

- **What it produced:** A5 sends each run's draft under its own id and logs
  "already there" apart from "saved" (item 139); a fix to A5's "already
  drafted?" check, which had never worked; one app test; 20 synthetic test
  emails with expected labels committed before the runs; a temporary Make
  scenario comparing prompt v1 with a minimised v2 (1,000 characters, masked)
  and, after v2 missed a long inquiry, a v3 (2,000 characters, masked); the
  facts on where the AI provider processes the text; automation 1 switched to v3
  (13 December, 01:55 UTC). Results in
  `automation-01.md` §4 and `evidence/automation-runs-2026-12-13.md`.
- **Decision:** ✍️
- **Why:** ✍️
- **What I checked:** ✍️
- **Decisions the AI made that I did not specify:** the run id inside A5's
  draft id; logging `200` and `409` as `ALREADY THERE` with no email; the 20
  emails, their hard cases and expected labels; the masking patterns and the
  1,000-character limit for v2; running a v3 after v2 failed; two runs per
  version; deleting the temporary scenario.
- **Commit:** `fix/automation-decisions-135-137` (13 December). The Make
  scenarios themselves are not in the repository.
