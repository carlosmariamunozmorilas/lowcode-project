# Final submission — drafts and checklist

One place for every end-of-course deliverable. Each file below is a skeleton:
headings and the brief's requirements are filled in, the content is not. Fill
them in as the weeks go, not in January.

**✍️ = Carlos writes this himself.** The CA1 and CA2 briefs do not permit AI to
write the reflective commentary, the design-decision analysis, the
security-findings discussion, the accessibility review or the limitations.
AI may help gather evidence and links for those sections, but not write them.
Any AI help elsewhere goes in [`../ai-usage-log.md`](../ai-usage-log.md).

**Dates (confirmed by Matt Lemon, December 2026).** CA1 and CA2 are both due
on **Wednesday 20 January 2027**, as two separate submissions on Moodle (the
submission points open before 6 January). The presentation is the same day,
20 January, online at the usual time and link. Late work is accepted for 5
calendar days after the deadline, with a 10% penalty. The running order goes
on Moodle by Friday 8 January; a slot problem must reach Matt by 13 January.
(The original dates, before the course slipped a week, were project due
6 Jan and portfolio and presentations 13 Jan 2027.)

## Deliverables

| Deliverable | File | Weight | Due | Status |
|---|---|---|---|---|
| Application project write-up (~2,500 words, not counting references and appendices) | [`ca2-write-up.md`](ca2-write-up.md) | CA2, 60% | 20 Jan | not started; [checked facts](ca2-facts.md) ready |
| Success criteria, set before building | [`success-criteria.md`](success-criteria.md) | CA2 | 27 Dec | 21 criteria, approved by Carlos on 27 December (written from 15 December: the write-up must say so); "Met?" is filled in mid-January |
| Governance policy | [`governance-policy.md`](governance-policy.md) | CA2 | 20 Jan | not started; [checked facts](governance-facts.md) ready |
| Workflow automation portfolio, with its ~1,200-word reflective commentary | [`ca1-portfolio.md`](ca1-portfolio.md) | CA1, 40% | 20 Jan | technical draft of the four processes (A1–A5) in the CA1 Google Doc; the reflective commentary is not started |
| Presentation (5-minute slot: ~4 min presenting, then one question) | [`presentation/outline.md`](presentation/outline.md) | CA2 | 20 Jan | not started; **outline written for 10 min, must be cut** |
| Presentation script, 4 minutes, 3 slides | [`presentation/script-4min.md`](presentation/script-4min.md) | CA2 | 20 Jan | AI draft of slide 1 and the demo (16 Dec); evidence line and slide 3 (recommendation) ✍️ |
| Presentation script, old 10-minute version (source of facts) | [`presentation/script.md`](presentation/script.md) | — | — | superseded |
| Presentation slides, optional, 2–3 at most, not submitted (deck in Claude, downloads as .pptx/PDF) | https://claude.ai/artifact/Vaw9pZycKdbNGDfaEttjYq | CA2 | 20 Jan | cut to 3 slides on 16 Dec (problem, evidence, recommendation); placeholders in brackets |
| Answers to likely questions (one question, usually about the recommendation) | [`presentation/qa-prep.md`](presentation/qa-prep.md) | CA2 | 20 Jan | not started |
| Three forum answers, before the session | [`week12-forum-answers.md`](week12-forum-answers.md) | Week 12 Block A | before the Week 12 session | not started |
| ~~500-word reflective statement~~ **Dropped:** Matt confirmed it is not a separate submission. The reflection goes in the CA1 reflective commentary and in the AI declarations (see below) | [`reflective-statement.md`](reflective-statement.md) | — | — | notes only |
| Two peer reviews | [`peer-reviews.md`](peer-reviews.md) | Week 12 Block B | after the Week 12 session | not started |

## How to submit (Matt Lemon's answers, December 2026)

- **One document per CA**, PDF preferred (Word is accepted), named with the full
  student number: `sbam26xxx_CA1_Portfolio.pdf` and `sbam26xxx_CA2_WriteUp.pdf`.
- **No separate template.** Use each brief's "Suggested structure" list for the headings.
- **CCT Assessment Cover Sheet** (on Moodle) is the first page of both documents,
  with the full student number.
- **AI declaration** goes in the cover sheet's appendix: copy the AI Fluency table
  from the brief being submitted (CA1 and CA2 each have their own) and fill in
  the Student response column. Each brief's declaration also has **two short
  reflections of about 100 words each** ✍️.
- **CA2, first page:** the live URL, the GitHub link, and sign-in details for the
  test accounts. If the repository is private, add the lecturer as a
  collaborator.
- **CA1:** each Make scenario's export (the blueprint file) as an appendix or a
  link to the repository. **Check every export for sheet IDs and email
  addresses before sharing it.**
- **Presentation:** marked on the live demo at the public URL and the
  recommendation (invest, iterate, hand to a development team, or shelve).
  Pitch it at a manager, not a developer. Slides are optional and not submitted.
  No recording is marked, but keep a short screen recording of the app working
  as a backup.
- **Keep the app running** until Matt emails to say CA2 marking is finished:
  plan on at least the end of January 2027.

## Also required, outside this folder

From the CA2 brief and the Project Brief (Dr Matt Lemon, 24 Oct):

- [ ] App deployed, with sign-in and persistent data, reachable by the marker at the deadline and kept running until marking ends (at least end of January)
- [ ] SQLite data survives a restart **and a redeploy** (Matt; covered in Session 10, 6 Jan)
- [ ] Working `Dockerfile` (Week 9)
- [ ] Passing tests (`python -m pytest`)
- [ ] Security-scan output, and what was done about it (Week 8)
- [ ] Redeploy instructions (Week 10)
- [ ] AI-usage log: [`../ai-usage-log.md`](../ai-usage-log.md)
- [ ] ERD: [`../design/erd.md`](../design/erd.md) · roles: [`../design/roles.md`](../design/roles.md) · DFD: [`../design/dfd.md`](../design/dfd.md) · STRIDE: [`../design/stride.md`](../design/stride.md) · GDPR: [`../design/gdpr.md`](../design/gdpr.md)
- [ ] One test account per role, given to the marker
- [ ] A short demo video (also the fallback if the live URL fails on the night): [script](presentation/demo-video-script.md), not recorded
- [ ] A licence for the code: [`../../LICENSE`](../../LICENSE)
- [ ] CA1 extras: Make scenario exports (checked for sheet IDs and emails), run evidence, AI Fluency declaration, CCT cover page, Harvard references
- [ ] CA2 extras: CCT cover page, AI Fluency declaration, live URL + GitHub link + sign-in details on the first page

## Sources for these skeletons

- CA1 and CA2 briefs, `MCLCD_Oct26_CA1_…docx` and `MCLCD_Oct26_CA2_…docx` (read 4–5 Nov 2026)
- Project Brief, "Low-Code No-Code Project Brief", Drive (24 Oct 2026)
- Session 12 deck and Week 12 Directed Learning sheet
- **Not read yet:** the "Session 12 brief" in Moodle, which holds the presentation's marking criteria. Check the outline against it once it is downloaded.
