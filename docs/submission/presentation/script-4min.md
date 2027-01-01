# Presentation script: 4 minutes, 3 slides

The version for the real format, confirmed by Matt Lemon in December 2026:
**Wednesday 20 January**, online, a fixed **5-minute slot**, which means about
**4 minutes presenting and then one question**, usually about the
recommendation. What gets marked is the **live demo at the public URL** and the
**recommendation**. Pitch it at a **manager**, not a developer. Slides are
optional, 2–3 at most, and are not submitted.

**Slides:** the deck in Claude, cut to these 3 slides on 16 Dec 2026:
https://claude.ai/artifact/Vaw9pZycKdbNGDfaEttjYq (downloads as .pptx or PDF).
The old 8-slide version is in the deck's version history.

This replaces the 10-minute [`script.md`](script.md), which stays as the source
of facts. Stack, prompts and the build timeline are dropped: a manager does not
need them, and they belong in the CA2 write-up.

**Who wrote what.** The spoken text for slide 1, the demo and slide 2 is a
**draft by Claude Code** (16 Dec 2026), cut down from `script.md`. Declare it in
the AI-usage log and rewrite it in your own words. The AI failure on slide 2
and the whole of slide 3 (the recommendation and its limits) are **✍️ yours**:
the briefs reserve them for you, so those parts hold only facts and options.
`[brackets]` mark facts that do not exist yet.

**Timing.** Speaking pace is about 130 words a minute. Most of the 4 minutes
goes on the demo, because it is marked.

| # | What | From – to | Words (≈) |
|---|---|---|---|
| 1 | Slide 1: The problem | 0:00 – 0:40 | 85 |
| — | Live demo (no slide, the browser) | 0:40 – 2:30 | 120 + clicking |
| 2 | Slide 2: The evidence | 2:30 – 3:20 | 105 |
| 3 | Slide 3: The recommendation ✍️ | 3:20 – 4:00 | 85 |
| — | One question | 4:00 – 5:00 | — |

---

## Slide 1 · The problem: 0:00 to 0:40

**On screen:** one line, "Busy is easy to mistake for effective."
Underneath: *who it is for* (a small growth agency and the online stores it
advises) and *what it does* (every growth action becomes a bounded test that
proves, or fails to prove, its return).

**Say** *(AI draft, rewrite)*:

> I'm Carlos. Every marketing team ships a lot of work, and three months later
> nobody can say which of it paid for itself. The usual report shows revenue
> over ad spend. It ignores the margin and the hours people put in. I built
> Scaling, an app for a small growth agency that advises online stores. Every growth
> action is a test: a prediction fixed before it starts, an approval from
> someone who didn't propose it, and a result measured in real profit. Let me
> show you.

**Check before you say it:** [who other than you cares about this problem.
The brief requires it; see `docs/design/user-group.md`].

## Live demo: 0:40 to 2:30

**On screen:** the browser at `[public URL]`. Not localhost.

**Before you start:** have **two browser windows already signed in**, one as
`[consultant test account]` and one (private window) as `[lead test account]`.
Signing out and in live costs about 20 seconds you do not have.

**Click path** *(rehearse until it fits 1 minute 50)*:

1. Consultant window: open one client's growth system. Point at the
   profit summary at the top. One sentence.
2. **Create something live:** propose a new action from a plan template, with
   its prediction and costs. Point at the cost table: an empty cost stops the
   review. Save, assign an owner and a reviewer, send it to review.
3. Lead window: refresh, approve it. One sentence on why the person who
   proposed it cannot approve it.
4. Open one finished action: its measured result and the decision taken.

**Say while clicking** *(AI draft, rewrite)*:

> This is one client's store, and at the top is what the business actually
> made after all costs. I'm a consultant, so I'll propose a new test. I write
> what I expect it to bring in and everything it will cost. If a cost is
> missing, the app won't send it for approval, so nobody commits money blind. Now I'm the team lead. I didn't propose this, so I'm
> allowed to approve it. The person who proposes can never sign off their own
> idea. And this is one that finished. The result comes from the store's own
> sales data, in euros of profit, and the decision is on record: keep it, or
> stop it.

**If the URL is down:** say so in one sentence, then play the backup screen
recording. Do not debug live.

## Slide 2 · The evidence: 2:30 to 3:20

**On screen:** three short lines with real numbers, no screenshots to read:
tests · security · running live. Optionally one line: "What the AI got wrong."

**Say** *(AI draft, rewrite; fill the brackets once the work exists)*:

> Why trust it? Three reasons. It's tested: `[N]` automatic checks pass
> before every change goes in, including one for every rule the data has to follow. It's
> been security-scanned: the scanners found `[N]` issues, I fixed `[N]`, and
> the rest are written down with a reason. And it's live: it runs at a public
> address, the data survives a restart and a redeploy, and someone else could
> redeploy it from the instructions. ✍️ *[One sentence: one thing the AI got
> wrong and how you caught it.]*

**Facts to draw on:**

- Tests: 755 on 27 Dec, run by hand before merging (nothing runs them on GitHub); count again on
  the day with `python -m pytest`.
- Security: Bandit, Semgrep and pip-audit, before and after
  (`security/`, `docs/security-report.md`, Summary table, 20 Dec).
- Running live: depends on Session 10 (6 Jan); success criteria B1–B3 in
  [`../success-criteria.md`](../success-criteria.md).
- AI failures you could pick one from (✍️ say it yourself, one sentence):
  the Week 3 scaffold accepted infinite and NaN costs (F3); a cancelled action
  could come back (F4); the AI reviewer flagged an XSS risk that the
  templates already prevented (F10/F11). All in `docs/week03-review.md`.

## Slide 3 · The recommendation: 3:20 to 4:00 ✍️

**On screen:** one word in large type (your choice of the four), then two
reasons and one condition.

This is marked, and the one question will most likely be about it. **Write it
yourself.** A shape that fits 40 seconds:

1. **The decision**, in one word: invest, iterate, hand to a development team,
   or shelve.
2. **Two reasons**, in a manager's terms (money, risk, time).
3. **What it would take**: the condition or next step, and **who owns it**.
4. **One honest limit**, in a sentence.

**Facts to weigh** (not a recommendation):

- Every store, the agency and all figures are **fictional**; no real user has
  used it yet (`docs/design/user-group.md`).
- It is built by one person with AI help; [governance policy,
  `../governance-policy.md`, not written yet] says who would maintain it.
- What each option would mean here:
  - *Invest*: real stores' data, a pilot with real users, a budget for hosting
    and support.
  - *Iterate*: a short pilot with one real store before deciding further.
  - *Hand to a development team*: the specification, tests, schema and
    deployment notes are what they would inherit.
  - *Shelve*: what was learned, and what would have to change to revisit it.

**Say:**

> ✍️

**Finish on time.** End on the decision, then stop.

## The one question: 4:00 to 5:00 ✍️

Usually about the recommendation. Prepare two or three spoken sentences for
each of these in [`qa-prep.md`](qa-prep.md):

- Why that choice and not the others?
- What would make you change your mind?
- What would it cost, or what would you need, to do it?
- Who owns it in a year?

---

## Learning it

**Lines to know by heart** (fill in once your own versions exist):

- Opening line:
- Into the demo:
- The AI failure, one sentence:
- The decision, one sentence:

**Rehearsal log.** Against a clock, every time, with the demo clicked for real.

| Date | Total time | Over on | What to cut or change |
|---|---|---|---|
| | | | |
