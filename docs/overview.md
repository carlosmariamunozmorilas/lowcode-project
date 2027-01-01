# Scaling — the application in plain English

> **This page describes version 2, the application as built (27 December 2026).**
> The first version, for one store and its team, is in the Git history and in
> [`specification.md`](specification.md).

A shared workspace for a **marketing agency** whose team advises several online
stores. The team plans its work for each store, gets it approved, does it, and
then records what it actually achieved — so the return on every euro and every
hour is on the record, not in someone's memory. The agency, the stores and their
data are fictional.

> Every piece of marketing work has to justify itself, and the record shows
> whether it did.

This page explains the idea without the technical detail. The precise version —
fields, routes, tests — is in [`specification-v2.md`](specification-v2.md), and
the reasons behind the direction are in
[`product-definition-v2.md`](product-definition-v2.md).

---

## The problem

Marketing teams are busy, and busy is easy to mistake for effective. Requests
arrive from everywhere, work gets done, campaigns go live — and three months
later nobody can say which of those things paid for itself. The usual report
shows ROAS: revenue divided by ad spend. It looks precise and it misleads,
because it ignores two things that decide whether money was made: the margin on
what was sold, and the hours people spent.

Scaling asks a question up front and answers it at the end. Before work
starts: *what is this meant to move, by how much, and what will it cost?* After:
*what did it actually move, how sure are we, and did it pay?*

## What it is — and what it is not

**Project management for return on investment.** It looks like a project tool —
pieces of work with an owner, stages and an approval — but it judges
success differently. A normal project tool asks *was it delivered?* This one
asks **was it worth it?** The closest everyday comparison is a helpdesk
system, but for marketing bets: instead of tickets, actions; instead of
*solved*, *did it pay?*

| Like a project tool | Not like a project tool |
|---|---|
| Work with an owner and dates | No task lists, Gantt charts, dependencies or timesheets |
| Stages, and an approval before the work | Success means profit, not "done on time" |
| A view of what is waiting on whom | Every action has to justify itself in money |

**A conservative estimate, then the actual result.** For each store the
application rates ten metrics, proposes an ordered action plan and estimates
what recovering the loss could be worth, in three scenarios (25, 50 and 100%),
working with the lowest one. It is an estimate, not a promise (changed 18
December 2026; before that the application made no estimate of its own).

The person proposing an action states what they expect to move and why, and the
least it must bring to be worth keeping. When the measurement period closes, the
application calculates the real result from the store's own orders and puts it
next to that. The value is in the comparison, action after action: which bets
paid and which did not.

## One example, start to finish

An online store over one quarter, at 40% margin. Three ideas (invented figures, worked
out with the first version's simpler formulas):

| Idea | What it should move | What it costs |
|---|---|---|
| **A · Remove forced sign-up at checkout** | conversion rate, +0.3 points | 24 hours of a developer's time, no cash |
| **B · A Meta prospecting campaign** | sessions, +8,000 | €5,000 of ads and 10 hours |
| **C · Two product bundles** | average order value, +€3 | €800 and 8 hours |

On ROAS — the number most dashboards show — B looks healthy at 1.92 and C
looks even better at 3.75. A doesn't appear at all: it spent nothing on ads.

Counting margin and people time, the picture flips. A returns **€3.29 for every
€1 invested**. C barely breaks even. B **loses money**. The campaign that looks
fine on the usual report is the one that should not be repeated, and the fix
that never shows up on it is the best thing the team did all quarter.

That reversal is what this application exists to make visible.

## How a piece of work moves through it

Each piece of work is an **action**: a test with an end, for one store.

1. **Someone chooses what to test.** They write their own action, or start from the
   library: it holds 72 plans, and ten of them can start an action directly. They say what they
   expect to happen and why, and the least it must bring. It is **submitted**.
2. **The people are named.** An owner does the work. A reviewer decides: a lead
   who neither asked for the action nor owns it. It becomes **assigned**.
3. **The owner sends it to review.** The application refuses while something is
   missing: the hypothesis, the figure it should move, the dates, what the result
   will be compared with, or any cost. From here the prediction cannot change, so
   nobody can adjust it afterwards to fit what happened.
4. **The named reviewer approves it,** rejects it, or sends it back.
5. **The test runs on its dates.** The work happens in other tools.
6. **When the measurement period is over, the reviewer closes it.** The
   result carries a label that says **how sure it is**: measured by the
   application against customers who did not get the action or against the period
   before, or, for a cost avoided, taken from the invoices. The reviewer decides:
   adopt, revise, reject or inconclusive. An action that brought less than its
   minimum cannot be adopted.
7. **An adopted action can keep running** as a **component** of that store's
   growth system, with its cost and its result recorded every month.

Every step adds a line to the action's history: **who acted, what changed,
when, and the note they left.**

## The central screen: one store's growth system

For each store, one page answers *is this paying back?* It adds up everything
that is running, counts each benefit once, and shows the month's return against
the store's target. A second tab holds the action plan: the store's ratings, the
actions worth trying first and what they could be worth. From there comes a
report the store can be given.

A cost nobody has written down is shown as missing. It is never counted as zero,
because that would make the return look better than it is.

## Who uses it

The team of a **hypothetical** agency ([user group](design/user-group.md)). It is
a design assumption, not evidence from real users; that evidence is still
outstanding. One person can hold more than one role.

| Role | Their part |
|---|---|
| **Consultant** | Works on the stores assigned to them: proposes actions, does the work, records each month, corrects the report draft. Cannot see any other store. |
| **Lead** | A senior consultant who can also be named as reviewer: approves actions and closes them with their result, and approves a report for sending. |
| **Administrator** | Creates the stores and the people, and decides who works on which store. |
| **Automations** | Each has its own account, with no password. It can bring data in or read what it needs; it can never approve or close anything. |

The stores have no login. Three fictional ones come with the demo: Luna Home
(homeware), Brote Cosmetics (skincare) and Roble Muebles (furniture).

The question the team is answering is not *"did my colleague do their job?"*
It is **"which of our marketing bets are actually worth the money?"** The
review step exists only so that answer can be trusted.

**The rule at the centre of the design:** the person who asked for the work and
the person who did it never sign it off — not when it is approved, and not
when its result is recorded. Nobody grades their own homework — the same reason
nobody approves their own expense claim. If whoever did the work could also
certify its result, every action would look like a success. And only the
one reviewer named on an action can sign it off, so an approval link that gets
forwarded does not hand the decision to whoever clicks it.

That rule has a cost: in a small team it can leave nobody eligible. **Decided:**
the action then stays blocked. There is no override, silence never counts as
approval, and an overdue decision is reminded, never bypassed.

## Where the numbers come from

From the store's own orders, refunds, visits and ad spend, day by day.

- **Contribution** = what is left of the orders after refunds, product, shipping
  and payment costs
- **Investment** = tools, advertising, suppliers and other costs, plus people's
  time at the store's hourly rate
- **ROI** = (contribution the action added − investment) ÷ investment

Time is never free here, and hours an action "frees up" are never counted as
money. The platforms' own claims about sales are never used as a result.

## A record that cannot be quietly rewritten

The point is not the charts. It is that the numbers can be trusted. So the
history of every action and every month of a component can only grow. A month
that is corrected is added as a new entry that replaces the old one, and the old
one stays visible. The database itself refuses to change or delete them.

And a result is never shown as more certain than it is. A return resting on a
before-and-after comparison is labelled as one.

## The five automations around it

Built in **Make**, a tool that connects services through a sequence of steps.
The course brief asks for three kinds — one that runs on a schedule, one that
reacts to an event, and one with a person's approval in it — and these cover all
three.

| Automation | In everyday terms | Kind | State |
|---|---|---|---|
| **A1 · Reply to an inquiry** | A store owner writes asking for help. An AI sorts the email; a real inquiry gets a prepared reply with a link to the intake form, and the team is told. | Reacts to an event | On |
| **A2 · Shop data** | Every morning, each store's new orders, visits and ad spend are loaded. | On a schedule | Tested, off |
| **A3 · Below-target alert** | New data arrives and something is under target, or a test has finished with nobody reading the result: the consultants get one email. | Reacts to an event | On |
| **A4 · Approval** | The named reviewer is asked, and the requester hears the outcome. A second one reminds whoever has not answered. The decision is made in the application, by that person. | A person approves | On; reminders tested, off |
| **A5 · Monthly report** | An AI drafts the store's report from the month's figures. A person corrects it, and a lead approves it. | On a schedule | Tested, off |

*State on 27 December 2026. The ones that are off wait until the application has a
fixed public address. A3 starts when A2 loads data, so it waits too.*

Four rules apply to the four that work with the application (A2 to A5). They go
**only through the application's own door**, never straight into its database.
**Sending the same thing twice changes nothing.** **They never do the maths**: the
application computes every return, where it can be tested. And **they never
decide**: an automation can ask for an approval, but only the named person, signed
in, can give it. A1 runs before a store is a client and does not touch the
application at all.

The AI in the monthly report sees the month's **calculated figures**, the store's
name, the **titles of the actions closed** that month and the **texts of that
month's alerts**, which name actions and components. It never sees orders or
customer codes. Those names are typed by people, so that is a small way in for text
nobody checked, and one more reason why a person reads every draft.

## Where the ideas come from

Three places. The return calculation comes from revenue-operations practice:
margin-aware, with people's time counted as a cost — more honest than the
dashboards most marketing teams use. The review checklist comes from the
governance layer of my earlier research, the *AI-Era Influence Model*: evidence
for every claim, permitted use of data, audience eligibility, human oversight.
And the rules around the return — fix the prediction before the result, close
every action with a decision, show the break-even point, never count saved
hours as money — come from my own *ROI AI Influence Model* series. Here all
three stop being frameworks and become things the software checks.

How the influence models started, how they grew into three generations, and
exactly what this application takes from each — and leaves out — is told in
[`influence-models.md`](influence-models.md).

## What it deliberately does not do

It does not connect live to ad platforms, build its own formulas, promise a
result, or claim to prove what caused what. Proving cause in marketing is a research
field; this application records what was expected, what happened, and how sure
anyone can be — honestly.

## Built with

Python and Flask for the application, SQLite for the data, Docker for packaging,
Make for the automations, GitHub for the code and its history, and AWS Lightsail
planned for hosting. All the data is invented: no real store, no real customers,
no real figures.

## Where it stands

**Built, tested, and not online yet** (27 December 2026). The application runs on
a laptop, directly or in Docker, and 759 automated tests pass. The five
automations have been tested in Make. The design the course brief asks for —
data model, roles, data flows, threats and data protection — is in
[`design/`](design/README.md). Still to do: put it on a public server
([`deployment.md`](deployment.md)), switch on the remaining automations and
finish the course write-ups ([`submission/`](submission/README.md)).
