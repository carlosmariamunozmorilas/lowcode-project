# A4 and A4c: failure tests on copies, 19 December 2026

To-do item 148. Round 1: what A4 (approval routing) and A4c (approval reminders) did when something went wrong.
Round 2: the fixes, tested on the copies. Then the same fixes went into **the real A4 and A4c**, which ran normally afterwards.

**How it was done.** Claude Code ran the tests at Carlos's request, on **separate copies of A4 and A4c** in Make. They talked
to a local copy of the app, through a temporary address, with a copy of the database and three fictional actions (9, 10 and 11).
They wrote to their own log tab. Emails carried `[TEST 148]` and went only to Carlos's own mailbox; addresses are left out.
One difference from the real automations: when a person has no email address, the copy leaves the recipient empty. The real ones
send everything to the test mailbox for now, which would have hidden that case. Times are UTC.

**The failures were provoked.** They show how the steps react to an error, not how often one happens.

Carlos decided to keep both copies after the tests. They are switched off in Make, with their log tab, `runs TEST`.

## Round 1, A4: ask the reviewer, tell the requester

| # | Case | How it was provoked | Expected | Actual | Run |
|---|---|---|---|---|---|
| 1 | Normal request | Action 10 sent to review in the app | Reviewer asked | As expected, `ASKED` | `feaf6da4f5ab4bcf9bc623321f5b0375` |
| 2 | Rejection with a reason | The named reviewer rejected action 10 | Requester told, with the reason | As expected, `ANSWERED`; the email carries the reason | `d605280465a14a97afc29583a97165f8` |
| 3 | Unknown action | An announcement for action 999 | Log row, team warned | As expected, the app answered 404 | `1dfaa1e3248345fba547fe623e9b09fa` |
| 4 | No action number | An announcement without it | Log row, team warned | As expected, 404 | `b6d82d30605841f18c9091d55c0948eb` |
| 5 | Same event twice | The rejection of action 10 announced again | No second email | **A second, identical email** | `de43d312253249a9b8df76510f5d2fa0` |
| 6 | Out-of-date event | "Review requested" for action 10, already rejected | No email, and a trace | No email, correct. **No log row: the run ends as a success and nothing says why** | `ff3e559522fe41fd8f7ef7769b064012` |
| 7 | Event A4 does not handle | `action.closed` | No email, and a trace | The same as case 6 | `9723bf0206c74ac29ae50539dd264ae8` |
| 8 | Reviewer without an email | The reviewer of action 7 made inactive | Team told | Error 400. **No log row and no email to the team** | `6646513a2909400baec762b7139a1672` |
| 9 | Request email cannot be sent | An invalid recipient | Team told | Error 400. **No log row and no email to the team** | `9e7f2543d01b48fea9dbe4e50d4613fe` |
| 10 | Outcome email cannot be sent | An invalid recipient | Team told | The same. **The requester is never told**: A4c only covers actions still in review | `508282d3dbe64cada2d8e16cf64663c4` |
| 11 | App not answering | The local app stopped | Log row, team warned | As expected | `b158fffb92cf462781f270981958e61f` |

**Make switched the copy off after three errors in a row** (cases 8, 9 and 10). Two approvals made while it was off waited in the
queue. When it was switched on again, both requesters were told (`1aeefc89f2a74632a3b72b70c81e1e5a`,
`e34f687709544c489c686e05d9d36321`).

## Round 1, A4c: reminders

| # | Case | How it was provoked | Expected | Actual | Run |
|---|---|---|---|---|---|
| 12 | Normal reminders | Actions 7 and 9 waiting two business days or more | Two reminders | As expected, two `REMINDED` | `6c15d0ad9c404227be9d442c8d6ebc7a` |
| 13 | Reviewer without an email | The reviewer of action 7 made inactive | Team told, the others reminded | Error 400. **The run stopped at action 7, so action 9 got no reminder. No log row, no email to the team** | `4575ac9736e54519a5fe1b800a0ec964` |
| 14 | Reminder cannot be sent | An invalid recipient | Team told | Error 400. **No log row and no email to the team** | `cb14cb705b7e4469bcf3ad21b8e20a7d` |
| 15 | Nothing overdue, after both decisions | Actions 7 and 9 approved; action 11 in review since the same day | No reminder | As expected: no email, run successful. No log row | `cf041d2117d54381b0f3a9c88b0e1796` |
| 16 | App not answering | The local app stopped | Log row, team warned | As expected | `f52ca10b8e1841b4a22aa6202fc797f2` |

## Who may decide, in the app

Tested on action 10, whose named reviewer is Diego Sanz. The app refused the requester, the other consultant of that store, another
lead who was not the named reviewer, and the administrator. Only the named reviewer could decide. The status did not change and nothing was
announced to Make on any refusal.

## The gaps

1. A request, outcome or reminder email that cannot be sent tells nobody.
2. One action without a reachable reviewer stops the reminders of all the actions after it.
3. The warnings to the team go out from the same mailbox as the emails that may have failed.
4. An out-of-date event leaves no trace.
5. The same event twice sends the same email twice.

## The fixes

- **Gaps 1 and 2.** When one of those emails fails, the automation writes an `ERROR` row, warns the team with the action, the
  person and what to do by hand, and goes on with the next action.
- **Gap 3.** Every warning to the team now leaves from the second mailbox.
- **Gap 4.** An event that does not match the state of the action writes a `SKIPPED` row that says why.
- **Gap 5 stays as a known limit.** A repeated email does little harm, and avoiding it means keeping a list of the events already
  handled.
- The warning of cases 3, 4 and 11 now also names the event and the action. It said that the reminders would pick the action
  up, which is not true for a decision already made.

## Round 2: the fixed copies

| Cases | Result | Run |
|---|---|---|
| 9, request email cannot be sent | `ERROR` row, team warned | `9ffe32e0cd9749eeaba6ab7a80724db6` |
| 10, outcome email cannot be sent | `ERROR` row, team warned with the outcome and the reason | `2a926967e5554b77a55213c9fd7d6412` |
| 14, reminders cannot be sent | Two `ERROR` rows, two warnings: the first failure no longer stops the second | `2b1bbb11dfe043a9a64a0e1366229f16` |
| 8, reviewer without an email | `ERROR` row, team warned | `5d5aab5effbd46f5bf523ea40a37cf62` |
| 13, the same in A4c | Action 7: `ERROR` row and warning. **Action 9 was reminded** | `911ff6e7a3114b8381ca52a551b355b6` |
| 6, out-of-date event | `SKIPPED`: "action 10 is rejected, the event was action.review_requested: no email" | `7af3a22da63c49488f12301afbfe78c6` |
| 7, event A4 does not handle | `SKIPPED` row | `4b7df354c2d7454f88e1150060cdfbf1` |
| 3, unknown action | `ERROR` row, warning from the second mailbox | `8559c3d5ff064956b0e73a223b74864e` |
| 1, normal request | `ASKED` | `7bc312c8a37c471f872defe5b1a3f29c` |
| Normal approval | `ANSWERED` | `30a44ed4dd214555af248214737bc58b` |
| 15, nothing overdue | No email | `71a645c113254ea3ac824ca7b852f409` |
| 11, app not answering, A4 | `ERROR` row, warning from the second mailbox | `0de4a7e4447f440d87d4eae583d8b5d5` |
| 16, app not answering, A4c | `ERROR` row, warning from the second mailbox | `01cf303231aa49138743000236566bef` |

Cases 4 and 5 were not repeated: 4 takes the same path as 3, and nothing changed for 5. The nine warnings left from the second
mailbox and **reached the team's inbox**, not spam (checked on 20 December):
[`a4-team-warnings-received.jpg`](img/a4-team-warnings-received.jpg).

## The real A4 and A4c, after the fixes

The same changes went into the real scenarios on 19 December at 19:02, without the test texts. Then they ran against the same test
copy of the database. For those runs the app's temporary address was written in the steps that call it; afterwards the team
variable was put back, and A4c was switched off again. Emails went to the test mailbox.

| Automation | Input | Actual | Run | Log row |
|---|---|---|---|---|
| A4 | Action 10 sent to review in the app | Reviewer asked | `4205f51fa5c14b59a67eb60321fee14c` | `ASKED` |
| A4 | Action 10 rejected in the app, with a reason | Requester told | `5a97780de038491db4edaf1f6381a55c` | `ANSWERED` |
| A4 | "Review requested" for action 10, already rejected | No email | `0466ff76531c431f8906d1b14b225a72` | `SKIPPED` |
| A4c | Actions 7 and 9 waiting | Two reminders | `e1fbfa61d2874ef2a6095e833f409807` | 2 `REMINDED` |

**The new error routes were not provoked on the real A4 and A4c.** Their evidence is round 2, on the copies. The links in these emails did
not work, because the team variable still held an older temporary address.

## Limits

- A failed email no longer marks the run as failed, so Make does not switch the automation off. The trace is the `ERROR` row and the warning.
- If the second mailbox also fails, the team is not told. Not tested.
- If the row in the log cannot be written, there is no separate warning. Not tested.
- Not tested: a real outage of Gmail or Google Sheets, and the new error routes on the real A4 and A4c.
