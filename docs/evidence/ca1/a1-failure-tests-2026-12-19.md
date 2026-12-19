# A1: ten failure tests on a copy, 19 December 2026

To-do item 146. Round 1: what A1 did when something went wrong. Round 2: the fixes, tested on
the copy. Then the same fixes went into **the real A1**, which was tested once.

**How it was done.** Claude Code ran the tests at Carlos's request, on a **separate copy of A1** in Make, with its own
address and its own tab in the log. The real A1 stayed on, and was changed only after round 2. The copy had the same steps, filters and
instructions, with three differences: a shorter reply, `[TEST]` in the team emails, and the test changes listed below.
All emails were invented and went only between Carlos's own mailboxes. Email addresses are left out. Times are UTC.
Carlos decided to keep the copy after the tests. It is switched off in Make, with its log tab.

**The failures were provoked.** For tests 2, 4 and 6 to 10 the copy was changed on purpose. They show how the steps react to
an error, not how often a real service fails.

| # | Case | How it was provoked | Expected | Actual | Run | Log row |
|---|---|---|---|---|---|---|
| 1 | Empty subject and body | An empty email | `other` and the team told, or an AI error | `other`, team told. The notice shows the subject as "your message" | `473528d01e31476caafca2868de758c3` | Yes |
| 2 | No sender address | The sender field was blanked in step 2 | Lost with no notice | **Lost with no notice.** Stopped at the first filter. Make says "success" | `75ce1e6946614dcd8de93631f9ebff0e` | **No** |
| 3 | Out-of-office reply | An email with the header `Auto-Submitted: auto-replied` | Stopped at the first filter | As expected | `6ecbaa9a903c44df93bfae7a017139b4` | No, by design |
| 4 | AI answers a word not on the list | The instruction asked for "pineapple" | `other` and the team told | As expected | `60e4d92947a8450f90858a54b68932f9` | Yes |
| 5 | Second enquiry within 30 days | A second email the same day | No second reply | As expected. The team is not told about the second email either | `b9612c2a38764880a9ce4dbb399afb16` | Yes |
| 6 | AI fails | A model name that does not exist | Error, no reply, no notice | Error 400. No reply, **nobody in the team told** | `f757c5a8158f454484a342f06d0f6c0b` | **No** |
| 7 | Log Sheet fails | A tab that does not exist | Error, no reply, no notice | Error 400. No reply, **nobody in the team told** | `c3180aa228b641c89a6c39fc07f592c8` | **No** |
| 8 | Gmail search fails | A wrong Gmail address for the search | Error, no reply, no notice | Error 404. No reply, **nobody in the team told**. The log row still says "reply unless answered in the last 30 days" | `01f6bc17c6fd4c34959b24c5b532c2d7` | Yes, misleading |
| 9 | Reply cannot be sent | An invalid recipient | Warning through the fallback mailbox | Error 400, warning sent. It reached the team's inbox | `d064cd906d734245bc1849b7fd73fbe0` | Yes |
| 10 | Team notice cannot be sent | An invalid recipient | The client gets the reply, the team is not told | As expected. **The reply went to spam** | `b2c5eba352a8467d967924c5405aa2e6` | Yes |

For tests 8 to 10 the 30-day search was given a phrase that never matches. Otherwise the sender's earlier reply would have
stopped the run.

## What else the tests showed

- **Make switched the copy off after three errors in a row** (tests 6, 7 and 8), not after the first. Make's
  [help page](https://help.make.com/scenario-settings) says that a scenario with an instant trigger stops at the first error.
  The result on the copy was different. Whether the real A1 has the same limit was not checked.
- **Emails that arrive while it is off are kept.** The email of test 9 arrived after the switch-off, waited in the queue, and
  was processed when the copy was switched on again.
- **Make tells the account owner.** It sent one email for each of the five errors, the third saying that the scenario "has
  been stopped". They went to Carlos's personal mailbox, not to the team's.
- **The reply went to spam again**, as in the [new enquiry of the same day](a1-new-enquiry-2026-12-19.md): two out of two
  up to that point.

## What needed fixing

1. An email with no sender disappears: no log row and no notice.
2. If the AI, the log or the Gmail search fails, the enquiry gets no reply and the team is not told which one it was.
3. If the team notice fails, the client has a reply and nobody knows they must follow up.
4. Three errors in a row stop everything until someone switches A1 on again.

## Round 2: the fixes, tested on the copy

The changes below were made and tested on the copy on the same day.

| Gap | Change |
|---|---|
| No sender | The first filter lets it through. The label is always `other`, so nobody gets an automatic reply and the team is told |
| AI fails | The run carries on with the label `other`. The team notice says "AI step failed" |
| Log fails | The team gets the missing row by email from the fallback mailbox. The run carries on and the client gets the reply |
| Gmail search fails | No reply, because a repeat cannot be ruled out. The team is asked to reply by hand, from the fallback mailbox |
| Team notice fails | The same notice goes out from the fallback mailbox. This covers both team notices |

| # | Case, provoked as in round 1 | Actual after the fix | Run | Log row |
|---|---|---|---|---|
| 2 | No sender address | `other`, team told "no sender address" | `a4520925e3b747f198849adabbb24a27` | Yes |
| 6 | AI fails | `other`, team told that the AI step failed | `73b294af297d4f899560c025a5f7138a` | Yes |
| 7 | Log Sheet fails | Reply sent, team told twice: the missing row and the new enquiry | `6c6b641879964a4fb656b094e2107462` | No, sent by email |
| 8 | Gmail search fails | No reply, team asked to reply by hand | `0f1997d027cb4092a2c5ab60e7222a47` | Yes |
| 10 | Notice of a new enquiry fails | Reply sent, notice sent from the fallback mailbox | `dde39de4e08e42029c5fb329cc4a7cd9` | Yes |
| 11 | Notice "to handle by hand" fails (new case, a supplier email) | Notice sent from the fallback mailbox | `7665e50a38aa48259dfe5d426fce9f08` | Yes |
| 3 | Out-of-office reply, to check nothing else changed | Still stopped at the first filter | `b6a9b414ce3a4d2da2edcd1af7b87162` | No, by design |
| 5 | Second enquiry within 30 days, same reason | Still no second reply | `9b8437d735784da6ae861045e30ef5f8` | Yes |

All eight runs ended without an error, so the copy was not switched off.

**The fallback notices arrived.** Those of tests 7, 8, 9, 10 and 11 are in the team's inbox, not in spam, checked the same day:
[`a1-team-notices-received.jpg`](img/a1-team-notices-received.jpg). They are the last five rows, sent from Carlos's personal mailbox.

**Limits of the fixes**

- Make now shows these runs as "success" and no longer emails the account owner. The team notice is the only signal.
- If the fallback mailbox fails too, the run ends in an error, as before. This was not tested.
- A reply that cannot be sent (test 9) still ends in an error on purpose, after the warning. Three in a row can still switch
  A1 off.
- The two replies sent in this round (tests 7 and 10) also went to spam: four out of four that day.

## The real A1, after the fixes

The same changes went into the real A1 on 19 December at 14:46, without the test texts. It now has 21 modules instead of 12,
and an error route on the AI, the log, the search, the reply and both team notices.
Each new route ends in a warning to the team, except the AI's: there the run carries on and the normal team notice says
what happened.

| Case | Input | Actual | Run | Log row |
|---|---|---|---|---|
| A normal email after the change | A fictional supplier, "Product photography for your agency clients" | `supplier`, team told, no automatic reply. 6 operations | `7788103afa08486aad3eb919b6b564fd` | Yes |

After that run only the position of the modules on Make's screen was changed. The scenario as it is now:
[`a1-scenario-after-fixes.jpg`](img/a1-scenario-after-fixes.jpg).

**The new error routes were not provoked on the real A1.** Their evidence is round 2, on the copy. The reply to an inquiry
has not been sent again by the real A1 since the change.

## Test 12: an email with a broken format

Sent to the copy, with the fixes, on 19 December at 14:53, after the change in the real A1. One fictional supplier email
was broken on purpose: invalid characters in the subject and the text, an unfinished encoding mark in the subject, HTML tags
left open, no plain-text version and no closing mark.

| Expected | Actual | Run | Log row |
|---|---|---|---|
| No crash; `supplier` or `other`, and the team told | `supplier`, team told, no automatic reply. No error, 6 operations | `4eb2fc48fdbd4cd49f5639aa53502292` | Yes |

- **The AI did not see the whole email.** The plain text that A1 received had only the first sentence; "Would you like a price
  list?" was only in the HTML version. A1 uses the plain text when there is one, so a broken email can lose words without
  any warning. Here the label was still right.
- The team notice showed the damaged subject as plain text: the `<b>` in it did not act as formatting.
- **Gmail repaired part of the email on the way.** A1 received it with a new, valid structure. A broken email sent by a system
  that repairs nothing could arrive in a worse state. That was not tested.

## Not tested

An email that reaches Make with only HTML, and a real outage of the AI, Google Sheets or Gmail.
