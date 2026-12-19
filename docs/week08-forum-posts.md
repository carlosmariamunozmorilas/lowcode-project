# Week 8 · Block A — forum post

Posted to the course's Discussion & Posting Forum, thread *Output posting*, as
one reply ("Re: Output posting") on **8 December 2026 at 18:12**, the day
before the Session 8 live session (9 December; the course runs one week late).
The text below is transcribed from a screenshot of the posted reply, unchanged.

**How it was written:** drafted with Claude Code on 8 December at Carlos's
request, from that day's results in this repository, and posted as drafted.
The post itself does not carry the "drafted with Claude Code" line; it is
recorded here as AI-drafted, as the Week 3 and Week 7 posts were.

**Where the figures come from:**

- Bandit 1.9.4 was run on `main` (merge of PR #42) on 8 December, with the
  sheet's command `bandit -r . -x ./.venv,./tests -ll`. With `-ll` it lists
  only the 11 Medium findings; the summary counts all severities (0 High,
  11 Medium, 25 Low).
- The 11 Medium: 8 × B608 (`measure.py:587`, `routes/actions.py:149, 250, 277`,
  `routes/admin.py:35`, `scripts/build_metric_templates.py:796`,
  `scripts/generate_shop_data.py:247, 538`), 2 × B104
  (`experiments/week02/tool-b/run-1/app.py`, `run-2/app.py`), 1 × B310
  (`outbox.py:22`).
- `docker run --rm hello-world` was run on the Legion on 8 December (Docker
  engine 29.10.1) and printed "Hello from Docker!".
- The access-control facts in answer 1 are decisions D16 and D17 in the
  course TODO, still open.

**Since posting:**

- In the posted text the Bandit command shows `-x ./venv,./tests`; the
  command actually run was `-x ./.venv,./tests`.

---

## Reply — 8 December 2026, 18:12

Session 8

1. Two OWASP Top 10 items in my application

I picked Broken Access Control (A01) and Injection (A05) from the 2025
edition. Broken Access Control is a real risk in my app: anyone assigned to a
client can edit an action before it is reviewed and can approve the monthly AI
report, with no lead or owner check. I have not yet decided whether that is
acceptable. For Injection, every value goes into SQL through ? placeholders.
However, Bandit flags 8 queries where table or column names are joined into
the SQL string. Those names come from fixed lists in the code, not from the
user, so I believe they are safe, but I still have to justify each one in
writing.

2. Why AI-generated code may be more likely to contain a common vulnerability

An AI learns from huge amounts of public code, and much of that code is
insecure, so it reproduces common bad patterns confidently. It also produces a
lot of working code very fast, and code that runs and passes the tests looks
finished, so it gets less scrutiny. A beginner writes less code, more slowly,
and usually has to understand each line to make it work. In my project most of
the code was written with an AI assistant, and every SQL string Bandit flagged
comes from that code.

3. Bandit count and docker hello-world

bandit -r . -x ./venv,./tests -ll found 0 High, 11 Medium and 25 Low issues
(36 in total). Of the 11 Medium: 8 are SQL built from strings (B608), 2 are
"binding to all interfaces" (B104) in my Week 2 experiment files, not the app,
and 1 is urlopen (B310) in the module that calls the Make webhooks. docker run
--rm hello-world printed "Hello from Docker! This message shows that your
installation appears to be working correctly." I had to fix a Docker Desktop
start-up error on my new laptop first, by renaming a stale secrets-engine
folder.
