# Week 7 · Block A — forum post

Posted to the course's Discussion & Posting Forum, thread *Output posting*, as
one reply ("Re: Output posting") on **2 December 2026 at 20:24**, during the
Session 7 live session (the sheet asks for it before the session). The text
below is transcribed from the forum's notification email. The only change: a
blank line before and after the list in answer 3, so that it displays as a list.

**How it was written:** drafted with Claude Code on 2 December at Carlos's
request, from that day's work in this repository, and posted unchanged. It is
recorded as AI-drafted, as the Week 3 post was.

**Since posting:**

- The figures were measured on branch `docs/catch-up-before-session-8`
  (PR #41), the one that adds the course's `ruff.toml`.
- Line length was set to 100 (Carlos's decision, 2 December), `ruff --fix`
  sorted the imports, and `ruff format` was run, each in its own commit.
- `experiments/` (the Week 2 evidence) and `tools/` (the Session 5 kit) are now
  excluded and kept verbatim. That removes the bugbear finding (`tools/migrate.py`)
  and the two bind-to-all-interfaces findings (Gemini's Week 2 `app.py` files).
- **95 findings remain:** 53 long lines (E501), 23 `assert` in
  `scripts/build_metric_templates.py` (S101), 12 SQL strings (S608), 3 hard-coded
  passwords (S105/S106), 2 `urlopen` (S310) and 2 `random` (S311). Each still
  needs a written reason or a fix: that is the Session 7 checkpoint.
- The "€0 hurdle" bug in answer 1 was fixed on the same branch, with the tests
  written first (`tests/test_action_form_defaults.py`).

---

## Reply — 2 December 2026, 20:24

WEEK 7 BLOCK A

1. Name one kind of problem a linter catches, and one it cannot.

A linter catches problems you can see in the code itself without running
it. In my app the clearest example is Ruff's security rule S608: it flags
the 12 places where SQL text is built with an f-string, which is the
pattern behind SQL injection (in my case only table and column names from
fixed lists go in that way, and values still go through ? placeholders, but
the linter cannot know that, so I have to justify each one). What a linter
cannot catch is code that is valid Python but does the wrong thing. Today I
found one: on a blank "New action" form the hurdle box was empty instead of
showing the €500 default, so a new action was saved with a €0 hurdle.
Ruff reported nothing, because nothing in the code was "wrong" as code;
only creating an action in the browser and comparing the result with what
the app is supposed to do showed it.

2. What is arrange-act-assert?

It is the three-step shape of a good test. Arrange sets up the situation
(for example, a team lead signed in on a client's page); Act does one
single thing (open the blank New action form, or submit it); Assert checks
that what happened is what the specification says should happen (the hurdle
is 500 and the benefit type is "contribution"). Keeping the three steps
separate makes it obvious what each test proves, and when a test fails you
know straight away whether the set-up, the action or the expectation is
wrong. The important part is that the assert comes from the specification,
not from reading the code, otherwise the test just records the bug as
correct.

3. My ruff check . finding count, by rule family

With Ruff's default rules my repository is clean: 0 findings. With the
course's ruff.toml (families E, F, I, B and S, assert allowed in test
files) it reports 835:

- E (style): 777, all of them lines longer than 88 characters (my code uses
up to 100, so this is a line-length decision before it is a fix)
- F (pyflakes): 0
- I (import order): 13, all fixable with --fix
- B (bugbear): 1, a raise inside except without "from"
- S (security): 44 – 23 asserts in a build script, 12 SQL strings built
with f-strings, 3 hard-coded passwords (demo and test values, to check), 2
bind-to-all-interfaces, 2 urlopen, 2 uses of random

The S findings are the ones I will triage one by one; I will not suppress
any of them without a written reason.
