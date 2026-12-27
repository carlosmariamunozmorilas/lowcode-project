# Presentation script — 10 minutes

> **⚠️ Out of date (16 Dec 2026).** Matt Lemon has since confirmed the format:
> **Wednesday 20 January**, online, a fixed **5-minute slot**: about 4 minutes
> presenting, then **one question**, usually about the recommendation. What is
> marked is the **live demo at the public URL** and the **recommendation**
> (invest, iterate, hand to a development team, or shelve). Pitch it at a
> manager, not a developer. Slides are optional, **2–3 at most** (the problem,
> the evidence, the recommendation), and are not submitted. Keep a short screen
> recording of the app working as a backup. Everything below was planned for
> 10 minutes. **The cut-down version is [`script-4min.md`](script-4min.md).**

The words to say, slide by slide. This file and the deck move together: every
slide has a section here with the same number and name, and a change to one
is made in the other.

- **Deck:** "Scaling — Final presentation (CCT Week 12)" in Claude: https://claude.ai/artifact/Vaw9pZycKdbNGDfaEttjYq (downloads as .pptx or PDF)
- **Structure and marking advice:** [`outline.md`](outline.md) · likely questions: [`qa-prep.md`](qa-prep.md)

**Who wrote what.** The spoken text in slides 1–4 and 6 is a **draft by Claude
Code** (2 Dec 2026), built from the repository; declare it in the AI-usage log,
and rewrite it in your own words, because you must be able to say it naturally
and defend every sentence. Slides 5 and 7 are **✍️ yours**: the briefs reserve
the discussion of failures, security findings and limitations for you, so
those sections hold only facts and links. `[brackets]` mark facts that do not
exist yet (the live URL, the scan results, the deployment).

**Timing.** Ten minutes is a hard stop: one-minute warning, then the lecturer
cuts you off. Speaking pace ≈ 130 words a minute, so each slide's word budget
is shown next to its time.

| # | Slide | From – to | Words (≈) |
|---|---|---|---|
| 1 | Title | 0:00 – 0:15 | 30 |
| 2 | The problem | 0:15 – 1:00 | 100 |
| 3 | Live demo | 1:00 – 3:00 | (demo, little talk) |
| 4 | How I built it | 3:00 – 5:00 | 260 |
| 5 | What the AI got wrong ✍️ | 5:00 – 7:00 | 260 |
| 6 | The evidence | 7:00 – 9:00 | 200 (plus showing output) |
| 7 | Who owns it ✍️ | 9:00 – 10:00 | 130 |
| 8 | Questions | after 10:00 | — |

---

## 1 · Title — 0:00 to 0:15

**On screen:** Scaling. Growth actions that prove their return. Name, course,
date.

**Say** *(AI draft — rewrite)*:

> I'm Carlos. I built the tool an AI implementation specialist would use to
> prove return on investment to a client. In the next ten minutes: the
> problem, the live app, how I built it, what the AI got wrong, and who owns it.

**Move on:** "Start with the problem."

## 2 · The problem — 0:15 to 1:00

**On screen:** "Busy is easy to mistake for effective." ROAS vs contribution
after all costs. Who it is for.

**Say** *(AI draft — rewrite)*:

> Scaling is a small growth agency, fictional, that advises several online
> stores. Its problem is one every marketing team has: lots of work ships, and
> three months later nobody can say which of it paid for itself. The usual
> report shows ROAS, revenue over ad spend. It ignores the margin on what was
> sold and the hours people spent. So in this app every growth action is a
> bounded test: a prediction fixed before it starts, an approval by someone who
> did not propose it, a result measured from the store's own data, in
> contribution euros, and a decision.

**Check before you say it:** [who other than you cares about this problem —
the brief requires it; see `docs/design/user-group.md`].

**Move on:** "Here it is, live."

## 3 · Live demo — 1:00 to 3:00

**On screen:** the public URL only. Then switch to the browser.

**Demo script** *(AI draft — rehearse and cut to fit two minutes)*:

1. Open `[public URL]` and sign in as `[consultant test account]`.
2. Open one client's growth system: point at the Growth P&L at the top
   (sessions × conversion × average order, down to contribution after
   marketing). One sentence.
3. **Create something:** propose a new action from one of the 72 plan
   templates, with its prediction and costs. Point at the cost table: an empty cost
   stops the review. Save, assign an owner and a reviewer, send it to review.
4. Sign out, sign in as `[lead test account]`, approve it. One sentence on why
   the person who proposed it cannot approve it.
5. Show one finished action with its measured result and decision.

**Say while clicking** (keep it short):

> I'm a consultant at Scaling… this is one client's store… I'll propose a
> test… with what I expect and everything it costs; a missing cost stops
> the review… now the lead, who didn't propose it, approves it… and this is one
> that finished: measured from the store's data, in euros of contribution.

**If the URL is down:** say so first, then use the local run or the recording.
You lose only the deployment marks.

**Move on:** "How I built it."

## 4 · How I built it — 3:00 to 5:00

**On screen:** the stack in one line; a timeline (spec → generate → review →
test → secure → deploy); one prompt that worked, verbatim.

**Say** *(AI draft — rewrite)*:

> The app is Flask and SQLite, eighteen tables, built mostly with Claude Code,
> and reviewed by a second model, Gemini. I chose code over a visual low-code
> platform like Bubble or Glide because [your reason, from section 3 of
> `docs/platform-comparison.md`, on PR #41, not yet in main]. Every week went the same way: a written
> specification first, a branch before generating anything, the raw generated
> code committed unchanged, then a review, and fixes in separate commits
> through a pull request. Here is one prompt that worked: [verbatim prompt, and
> why it worked — pick one from `docs/ai-usage-log.md`]. The automations run in
> Make and call the app only through its signed API, never its database.

**Facts to draw on:** 18-table schema (`schema/002_v2.sql`); `[N]` tests on
main (110 test functions on 2 Dec); automations A1–A5 in Make
(`docs/portfolio/automation-strategy.md`); Week 2 tool comparison
(`docs/week02-tool-comparison.md`).

**Move on:** "And here is what the AI got wrong."

## 5 · What the AI got wrong, and how I found it — 5:00 to 7:00 ✍️

**On screen:** two failures, each as: what it generated → what was wrong →
what caught it → what I changed.

The lecturer calls this section "the single best indicator of who understood
the course". **Write the spoken text yourself.** Pick two of these facts:

- **Week 3 scaffold** (`docs/week03-review.md`, raw commit `74369c5`):
  infinite and NaN costs accepted (F3, fixed `d6752f2`); checking and updating
  status as separate steps, so a cancelled action could come back (F4, fixed
  `ed1086e`); a predictable `"dev"` secret key (F1, fixed `9eeb1b3`).
- **The AI reviewer was wrong too:** of Gemini Flash-Lite's 7 findings, 4 were
  wrong — for example it claimed an XSS risk that Jinja2 autoescaping already
  prevents (F10, F11 in the same review).
- **Week 2:** the "unpinned Werkzeug" finding was a truncated answer that was
  read as a real one (`docs/week02-tool-comparison.md`, around line 23).
- **Week 7, 2 Dec:** the form-defaults bug that a create check found and 158
  tests had not (`docs/week07-bugs.md`, on PR #41, not yet in main).
- **Week 8:** `[a scanner finding, once the security audit is done]`.

**Say:**

> ✍️

**Move on:** ✍️

## 6 · The evidence — 7:00 to 9:00

**On screen:** real output, not descriptions: the test run, the scan summary,
the deployment.

**Say** *(AI draft — rewrite; fill the brackets when the work exists)*:

> Three kinds of evidence. Tests: `[N]` tests pass before every change goes in, including
> one for each database rule — a duplicate, a value the rules forbid, a
> missing field, a link to something that doesn't exist. Here is the run:
> `[screenshot of python -m pytest]`. Security: `[scanners]` found `[N]`
> issues; I fixed `[N]` and kept `[N]` with a written reason — `[one example]`.
> Deployment: it runs in a container on `[host]`, and redeploying is
> `[one command / documented in …]`.

**Show:** `[pytest output]` · `[scan summary]` · `[Dockerfile / host console]`.

**Move on:** "Last minute: who owns this."

## 7 · Who owns it, and what I still don't understand — 9:00 to 10:00 ✍️

**On screen:** owner · what I don't fully understand · next step (invest,
iterate, hand off or shelve).

The briefs reserve limitations and the next step for you. **Write it
yourself.** Facts to draw on: the governance policy
(`docs/submission/governance-policy.md`, Week 11); the stores, agency and
figures are fictional (`docs/design/user-group.md`); real-user evidence is
still outstanding.

**Say:**

> ✍️

**End on time.** The deck's marking advice: honesty in the final minute earns
marks; overrunning loses them.

## 8 · Questions — after 10:00

Answers are in [`qa-prep.md`](qa-prep.md) ✍️.

---

## Learning it

**Lines to know by heart** (fill in once your own versions exist):

- Opening (slide 1):
- Into the demo (end of slide 2):
- The prompt that worked (slide 4):
- The two failures (slide 5), one sentence each:
- Closing sentence (slide 7):

**Rehearsal log.** Against a clock, every time.

| Date | Total time | Over on slide | What to cut or change |
|---|---|---|---|
| | | | |
