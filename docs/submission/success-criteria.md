# Success criteria

**Reviewed and approved by Carlos on 27 December 2026: all 21 criteria.**

> **Who wrote what.** Drafted by Claude Code on 15 December 2026 at Carlos's
> request, from what the repository already records. Carlos reviewed them on
> 27 December (see below). The success criteria are not one of the
> sections the CA2 brief reserves for the student; the judgement on whether each
> one was met, at the end, is Carlos's.
>
> **Later the same day:** Carlos chose that B2 covers a restart only (on
> Lightsail a redeploy resets the data); A8 was added so the criteria cover the
> "where to grow" step his README project note describes.
>
> **16 December 2026:** B2 widened to cover a redeploy too. Matt Lemon's
> submission answers say SQLite data must survive a restart or a redeploy, so
> "a redeploy resets the data" can no longer stand as an accepted limitation.
> How (for example a persistent disk on Lightsail) is for Session 10.
>
> **18 December 2026:** A9 added at Carlos's request, drafted by Claude Code.
> The five-level scale it asks for did not exist yet on that day: the app only
> told "weak" from "not weak", and compared unfinished months with complete ones.
> It was built later the same day, with limits for all ten metrics. A metric without
> enough data is not rated and the screen says why: in November 2026, Roble's repeat
> rate (too few repeat customers) and Brote's margin (an order with no cost).
>
> **26 December 2026:** A10 added. Carlos asked for ROAS to be considered beside ROI,
> then questioned whether it fits a tool that mostly rates e-commerce metrics. The
> answer he chose is a warning by channel, only for stores that pay for ads. Worded
> by Claude Code; written and built the same day.
>
> **27 December 2026:** Carlos's review. He chose who the app is for first and
> said what would make him call it a failure: finding that it does not cover some
> aspect of e-commerce. A11 comes from that; Claude Code worded it as a gap the app
> does not admit, and Carlos accepted it. The most important decision was proposed by
> Claude Code and chosen by Carlos.
> He also set A6 to 5 minutes, said who should check A6 and A7, and changed A8: it used to
> say the app never calls the plans recommendations, but the client report does say
> "We recommend"; what matters is that a person decides.
>
> **C6 is expected to be only partly met.** Approvals, status changes, data loads and
> automation events are recorded, but the app does not record who signed in or when. On
> 27 December Carlos chose not to build that log, as Claude Code recommended: separating the
> costs of an action comes first, because it changes the ROI. The criterion stays as it was,
> so the gap is reported and not hidden.

> **A2, same day (item 163).** The criterion is unchanged. Claude Code added to how it is
> checked, because an action's own costs can now be missing too, not only an order's.

## When these were set, honestly

The CA2 brief asks for success criteria set **before** the build. These were
written down on **15 December 2026**, after most of the app was built. The
write-up must say so. A9 was added on 18 December, before the scale it checks
was built, A10 on 26 December and A11 on 27 December, the day each check was built.

What *was* decided before the build is the intent behind most of them. The
column "Intent first recorded" points to the dated document where it first
appears, so a reader can check that the criterion was not fitted to the
result. Criteria with no earlier source are marked *new*. Several criteria are
**not met yet** on the day they were written, which is the point: they are
targets, not a description of what exists.

Each criterion names who it matters to and how a person can check it. The
"Met?" column is left blank until the end (mid-January 2027).

## The problem, in one line

Scaling, a growth agency that advises several online stores, cannot show, action by
action, whether its work paid for itself after **all** its costs, because the
usual dashboards report ROAS, ignore margin and people's time, and keep no
trustworthy record of who approved what.

## Who it is for, and what it must let them decide

Scaling is first for **the lead of an agency that advises online stores**. The most
important thing it must let them decide is **whether to keep or drop an action, once its
result has been measured after all its costs** (A1).

An online store could also use it directly, without an agency. That is a possible future
use and is not tested here.

## Criteria

### A. Does it solve the problem? (for the agency's consultants, leads and their clients)

| # | Criterion | How it is checked | Intent first recorded | Met? |
|---|---|---|---|---|
| A1 | Every closed action shows its result as **net benefit in contribution euros after all its costs** — cash and people's hours — against a hurdle; never as ROAS | Open three closed actions in the demo data and read the result; the tests on the ROI calculation pass | `project-definition.md`, 21 Oct (ROI, not ROAS); `product-definition-v2.md`, 30 Oct | |
| A2 | A **missing cost is shown as incomplete, never counted as zero** | A test creates a result with a missing cost and checks that it is marked incomplete; the screen shows "incomplete". Since 27 Dec the same is checked for an action's own costs: an empty one stops the review and is never saved as 0 (`tests/test_action_costs.py`) | Decision in `AGENTS.md`; `product-definition-v2.md`, 30 Oct | |
| A3 | **No one approves or certifies work they proposed or own**, and the server refuses it, not just the screen | Tests sign in as the proposer and the owner, try to approve, and are refused | `project-definition.md`, 21 Oct; `design/roles.md` | |
| A4 | **The record cannot be quietly rewritten**: every status change leaves a history row saying who did it and when | Change an action's status in the demo; its history shows the row; a test checks it | `project-definition.md`, 21 Oct (append-only invariant) | |
| A5 | A batch of shop data whose control totals do not match is **refused whole**, and the corrected batch can be sent again under the same id | Tests; the A2 automation run of 13 Dec with one batch refused on purpose | Decision of 4 Nov (rejected batch frees its id) | |
| A6 | An agency lead can answer **"is this client's growth system paying back this month?" from one screen, in under 5 minutes**, without opening a spreadsheet *(target set by Carlos on 27 December; Claude Code had proposed 2 minutes, which he found too demanding)* | Timed walk-through, on the demo data, by someone who works in e-commerce or digital marketing and has not seen the app (Carlos will look for a classmate) | *new* | |
| A7 | A person who **works in e-commerce or digital marketing**, and does not need to know how to code, follows the Week 12 demo and can say, afterwards, in their own words, what the app decides and why that is better than ROAS | Ask one person after a rehearsal, and the audience in Week 12 | *new* | |
| A8 | For each metric in which a store is **weaker than its own baseline**, the app proposes the plans from the **catalogue of 72** that target that metric and suit the store's business model and purchase frequency. **The app proposes; the agency lead decides**: nothing starts until a person creates the action and another one approves it | Open a client's page in the demo data and check each weak metric's list against the plan tags; test 41 in `tests/test_measure.py`; create an action and see that it waits for another person's approval (A3) | `product-definition-v2.md`, 30 Oct ("where to grow"; the 72 ROI Action Plans) | |
| A9 | Each of the ten metrics is rated on a **written five-level scale**, from very weak to very strong, against the store's own average. **Only complete months are rated**, and the screen shows the rule used | A test for each limit of the scale; in the demo data, open a complete month and an unfinished one | *new*, 18 Dec (written before the scale was built) | |
| A10 | When a store pays for ads, the app shows **which channels do not cover their own cost**: ROAS beside its break-even point and the euros left after ads. It is a warning; **ROAS never decides** whether an action worked | Test 58 in `tests/test_paid_ads.py`; in the demo data, open the action plan of Roble Muebles for September 2026 (two channels lose) and of Luna Home for November (none does) | *new*, 26 Dec; ROAS as a diagnostic only: `product-definition-v2.md`, 30 Oct | |
| A11 | The app **says what it cannot measure**: every plan shows whether the app's own data can measure it (yes, partial or no), and the areas of e-commerce it does not cover are written down. It has **failed if an important area is missing and nobody was told** | Read the "What Scaling does not cover" part of the Help page and the data fit of each plan on a store's Plans page; test 64 in `tests/test_interface.py` | *new*, 27 Dec; data fit of the plans: `specification-v2.md`, 2 Nov | |

### B. Does it work as a real application? (for the marker and anyone who takes it over)

| # | Criterion | How it is checked | Intent first recorded | Met? |
|---|---|---|---|---|
| B1 | **Deployed** at a public HTTPS address that the marker can reach at the deadline, with **one sign-in per role** | Open the URL from another network; sign in with each test account | CA2 brief; Project Brief, 24 Oct | |
| B2 | **Data survives a restart and a redeploy** of the app and of its container | Add a record, restart the app, then the container, then redeploy, and check the record is still there each time | `AGENTS.md` rule 7; Session 5 restart test (`docs/evidence/session05/`); hosting decision, To-do item 77; Matt Lemon's submission answers, Dec 2026 ("that data has to survive a restart or a redeploy", covered in Session 10 on 6 Jan) | |
| B3 | Someone other than Carlos can **redeploy it from the documentation alone** | A clean machine, `docs/deployment.md` only, no help: the app runs and signs in | CA2 brief | |
| B4 | The **tests pass from a fresh clone** by following the README, and every database rule has a test that tries bad data and sees it refused | `git clone`, install, `python -m pytest` on a machine that has not run the project | `AGENTS.md`, test rules | |

### C. Is it built responsibly? (for the agency, its clients and the marker)

| # | Criterion | How it is checked | Intent first recorded | Met? |
|---|---|---|---|---|
| C1 | **No secrets in the repository**, in its history or in any AI tool's input; all of them come from environment variables | Search the git history for keys and passwords; read `config.py` and the deployment settings | `AGENTS.md`; Week 4 decisions on credentials | |
| C2 | **Every security-scan finding** is either fixed or accepted with a written reason; none left unanswered | `docs/security-report.md`: no row without an action | CA2 brief; Session 8 | |
| C3 | **Only fictional data**: no real person's or client's data in the app, the repository, the automations or the prompts sent to AI tools | Read the seed generator and the demo database; check the automation test addresses | `design/user-group.md`; `design/gdpr.md` | |
| C4 | The main pages can be used **with the keyboard alone, at 200% zoom and on a phone-width screen** | The Session 6 checks, run again on the deployed app | Session 6 (*new as a criterion*) | |
| C5 | **No automation fails silently**: every failed or refused run leaves a log row and, where a person must act, sends them one email | Automation run evidence: refused batch, API error, empty input | `docs/portfolio/automation-strategy.md` | |
| C6 | After an incident, the **audit trail shows who did what and when**: sign-ins, approvals, data loads and automation events | Walk through one action and one data load in the history and event tables | `project-definition.md`, 21 Oct (`automation_events`, transitions); Session 11 | |

## For the write-up

- Say plainly that these were written on 15 December (A9 on 18 December, A10 on 26 December, A11 on 27 December), and why: the app's scope
  was decided in October, but the criteria were never written as a list.
- Report each criterion as met, partly met or not met, with the evidence, at
  the end. A criterion not met is reported as such, not reworded.
