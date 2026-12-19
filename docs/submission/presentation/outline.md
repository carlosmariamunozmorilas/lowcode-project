# Presentation outline — 10 minutes, then 5 for questions

> **⚠️ Out of date (16 Dec 2026).** Matt Lemon has since confirmed the format:
> **Wednesday 20 January**, online, a fixed **5-minute slot**: about 4 minutes
> presenting, then **one question**, usually about the recommendation. What is
> marked is the **live demo at the public URL** and the **recommendation**
> (invest, iterate, hand to a development team, or shelve). Pitch it at a
> manager, not a developer. Slides are optional, **2–3 at most** (the problem,
> the evidence, the recommendation), and are not submitted. Keep a short screen
> recording of the app working as a backup. Everything below was planned for
> 10 minutes. **The cut-down version is [`script-4min.md`](script-4min.md).**

The timing is strict: there is a visible timer, a one-minute warning, and then
the lecturer stops you. The structure below is the lecturer's own, from the
Session 12 deck and the Week 12 sheet. Rehearse it against a clock at least
once.

**The words to say** are in [`script.md`](script.md), slide by slide. **The
slides** are the deck "Scaling — Final presentation (CCT Week 12)" in Claude:
https://claude.ai/artifact/Vaw9pZycKdbNGDfaEttjYq (download it as .pptx or
PDF for the day).

**Storyline:** *the tool an AI implementation specialist uses to prove ROI to a
client.* Open with diagnosis and growth levers, and use ROI as the proof. Do
not cite the Instagram post's figures.

**What loses marks:** a feature tour with no pipeline · "the AI did it all and
it was great" · overrunning · a demo that fails because the service was deleted.
**What earns marks:** demoing the LIVE URL · specific failures, for example
"Bandit found SQL injection generated in week 3" · honesty in the final
minute · finishing on time.

No slide count is set. One slide per block below is enough.

---

## Minute 1 — The problem, and who it is for

- Who:
- What problem:
- Why it matters to them:
- Evidence that someone other than me cares:

## Minutes 2–3 — Live demo at the public URL

Create something live. Do not use localhost.

- Public URL:
- Account to sign in with (which role):
- Demo script (what to click, what to create, in order):
  1.
  2.
  3.
- What the audience should notice:

## Minutes 4–5 — How I built it

- Tools, and why these ones:
- One prompt that worked (verbatim, with a link to its entry in [`../../ai-usage-log.md`](../../ai-usage-log.md)):

## Minutes 6–7 — What the AI got wrong, and how I found it ✍️

The lecturer's notes call this "the single best indicator of who understood
the course". Be specific: what it generated, what was wrong, which test,
review or scanner caught it, and what I changed.

- Failure 1:
- Failure 2:

Places to look: [`../../week03-review.md`](../../week03-review.md),
[`../../v2-code-review.md`](../../v2-code-review.md),
[`../../v2-build-notes.md`](../../v2-build-notes.md), the AI-usage log, and
the Week 7 and Week 8 findings.

## Minutes 8–9 — The evidence: tests, security, deployment

Show the output itself, not a description of it.

- Tests: (screenshot or terminal output of `python -m pytest`)
- Security scan and what I did about the findings:
- Deployment: where it runs, how it is redeployed:

## Minute 10 — Governance: who owns it, and what I do not understand ✍️

- Who owns it in a year:
- What I still do not fully understand:

---

## On the day

- [ ] Check the URL works **that morning**, not the night before
- [ ] If it is down, tell the lecturer before starting: present from a local run or the recording, and lose only the deployment marks
- [ ] Demo recording ready as a fallback
- [ ] Test accounts signed out and ready
- [ ] Timer running during the last rehearsal
