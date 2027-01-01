# Make scenario exports

**To-do item 155.** The six scenarios, exported with Make's *Export blueprint* on 27 December 2026 and then cleaned.
Compiled by Claude Code. None of the scenarios had been edited since 19 December.

**Changed on 1 January 2027 (item 91).** A1 got the step `8b · Log: reply sent`; A2, A3, A4c and A5 got `1b` or `3b · Log: checked`, each
with its error route. These steps were added to the five files from the configuration read in Make that day; the files were not
exported again, so the new steps have no screen position. A4 did not change.

| Process | File | Scenario in Make | Scenario ID | State on 27 December |
|---|---|---|---|---|
| P1 Inbound emails | [`a1-reply-to-inquiry`](a1-reply-to-inquiry.blueprint.json) | A1 | 10104840 | Active |
| P2 Shop data and alerts | [`a2-shop-data-intake`](a2-shop-data-intake.blueprint.json) | A2 | 10173002 | Inactive |
| P2 Shop data and alerts | [`a3-below-target-alert`](a3-below-target-alert.blueprint.json) | A3 | 10173019 | Active |
| P3 Approvals | [`a4-approval-routing`](a4-approval-routing.blueprint.json) | A4 | 10173020 | Active |
| P3 Approvals | [`a4c-approval-reminders`](a4c-approval-reminders.blueprint.json) | A4c | 10173022 | Inactive |
| P4 Monthly report | [`a5-monthly-report-draft`](a5-monthly-report-draft.blueprint.json) | A5 | 10173031 | Inactive |

**What was removed.** Email addresses, the Google Form link and the Google Sheet IDs were replaced with `REDACTED_…`.
The numbers of the connections, webhooks and data store were replaced with `0`. Everything else is as Make exported it.

**What was never in them.** The signing keys: the files only name the Make variable that holds each one, for example
`var.team.secret_shop_intake`.

**Using them.** They are for reading. To run one, import it into Make, then choose your own connections, Sheet, webhook
and data store and create the team variables. Importing these cleaned copies has not been tested. The files do not
include the schedule: A2 runs daily at 06:00, A4c on weekdays at 09:00 and A5 on day 1 of each month at 07:00, once active.
