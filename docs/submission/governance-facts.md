# Governance policy: checked facts

*Gathered by Claude Code on 27 December 2026 (to-do item 90), under the seven sections the item asks
for. **This is not the policy.** The policy goes in [`governance-policy.md`](governance-policy.md) and its
decisions, marked ❓, are Carlos's.*

| Section | What is true today | To decide ❓ |
|---|---|---|
| **1 Purpose** | Scaling helps a small, fictional agency advise online stores. Each growth action is a test with a prediction, an approval, a measured result and a decision. All data is fictional | Named owner, and who takes over |
| **2 Access** | Four roles: consultant, lead, admin and service ([`roles.md`](../design/roles.md)). People see only the stores assigned to them; an admin can read every store, but can change actions only in a store assigned to them. Only a lead who neither requested nor owns an action can approve it. Five wrong passwords lock an account for 15 minutes. Carlos is the only member of the Make team | Who adds and removes people, and how often access is reviewed. The app has no screen to deactivate a person |
| **3 Data** | What is held and who sees it: [`gdpr.md`](../design/gdpr.md). Stores are deactivated, never deleted. The main retention periods were approved on 27 December (item 134). Nothing deletes old data automatically | Whether to build the clean-up or declare it as a limit (item 172); how long to keep orders, test groups and the Google Sheets logs, which item 134 did not cover |
| **4 Changes** | Every change since November goes through a branch and a pull request. Tests and Ruff are run by hand before merging. GitHub does not protect `main` and runs no checks by itself. A database change is a new numbered file, never an edit to an applied one. How to update and go back: [`deployment.md`](../deployment.md) | Who approves a change when one person does everything; whether to protect `main` |
| **5 AI use** | Built with Claude Code; each commit it made names it. Two automations use AI: A1 sorts emails into five labels, and A5 drafts the monthly report. **Neither decides.** An unknown A1 label becomes `other`; an A5 draft is not sent until a lead approves it. The project rules for AI tools are in [`AGENTS.md`](../../AGENTS.md) | What AI must never do here; whether real client data may go to an AI provider |
| **6 Incidents** | A refused data load is logged and emailed. What the records can and cannot show: [facts, §3](ca2-facts.md#3--what-the-audit-trail-shows-item-102). Keys were changed on 13 and 24 December | Who is told, how fast, and who may stop the app |
| **7 Lifecycle** | A redeploy, a return to the old version and a backup restore were rehearsed on a laptop. The app is not online | Review date; when to retire the app, and what happens to its data |

**Whether to mention where the signing keys live** (also in item 90): they are in Make team variables,
readable by anyone in the team, kept with limits by Carlos's decision of 21 December
([record](../portfolio/automation-strategy.md)). ❓ In the policy or not.
