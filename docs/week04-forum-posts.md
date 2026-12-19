# Week 4 · Block A — forum posts

Posted to the course's Discussion & Posting Forum, thread *Output posting*, as two
replies ("Re: Output posting"): the three required answers on **4 November 2026 at
12:12**, and two additions the same day at **18:30**. The text below is transcribed
from the forum's notification emails. The emails lost the typographic characters
(apostrophes, quotation marks, one dash); they are restored here, and nothing else
is changed.

**How it was written:** ✍️ *Carlos to say: drafted with Claude Code on 4 November
(session "Sesión 4: preguntas del foro"), then posted as is or edited by you.*

**Since posting:** the automation numbering changed on 16 November. The shop-data
intake is now automation 2 and the below-target alert automation 3
(`docs/portfolio/automation-strategy.md`); automation 1 replies to a new inquiry.
The rejected-batch fix in answer 5 is PR #30. The tunnel question in the second
post was settled with a Cloudflare quick tunnel (17 November).

---

## Reply 1 — 4 November 2026, 12:12

WEEK 4 BLOCK A

4. What is the difference between a polling trigger and a webhook trigger,
and why does it matter for cost?

A polling trigger asks the source on a timer whether anything is new, for
example Make’s “Watch rows” every 15 minutes, and every check costs
an operation even when the answer is “nothing new”. A webhook trigger
waits instead: the source calls the scenario’s URL when something
happens, so you only pay for real events and they arrive immediately.
Polling every 15 minutes is 96 checks a day, about 2,900 a month, which is
nearly three times Make’s free 1,000 before any useful work is done.
That’s why my first automation, shop data intake, runs on a once-a-day
schedule. That’s still polling, but once a day instead of 96 times, which
suits data that arrives as a daily batch. My second, the below-target
alert, will use a webhook, because the app knows exactly when a client’s
new data has finished loading.

5. What happens if your automation runs twice on the same event?

Without protection it would load the same day’s orders twice, and every
revenue and ROI figure for that client would be inflated with nothing
showing it was wrong. In my app each batch carries an external_id, and the
API keeps one accepted record per automation and external_id. A second copy
gets back “duplicate”, writes nothing, and is still logged so
redeliveries can be counted. Orders also have their own unique ids, and
sessions and ad spend are unique per client, day and channel, so even a
batch re-sent under a new id is rejected whole rather than half-loaded. One
gap I found while checking: a rejected batch also held its external_id, so
a corrected batch resent under the same id was treated as a duplicate and
nothing loaded. I changed it so only an accepted batch holds its id; the
rejected attempt stays on record with its reason, and a test now covers it.

6. Which step in your planned automation could the visual tool not do on
its own?

Make can run the schedule, read each client’s rows from the sheet and
send them as one request per client, but it can’t judge whether the data
is right. That judgement lives in my Flask handler. The row count and
revenue must match the control totals to the cent or the whole batch is
refused. Every refund must match a known order, unknown clients are
refused, missing costs are stored as missing rather than zero, and
everything is written in one transaction, so a failure leaves nothing
half-loaded. Make also never calculates ROI: that stays in roi.py, where it
is tested, because a formula inside a Make module would be untested and
invisible to the audit log. The step I still have to check is the HMAC
signature: Make has to sign the exact body it sends, and I haven’t yet
tested whether its HTTP module can do that.

---

## Reply 2 — 4 November 2026, 18:30

Two additions to my post above. Context: since Week 3 my project has moved
to v2 — the same ROI workflow, now used by an agency advising three
fictional online stores, so “client” means a client store.

And a question for tonight: Make runs in the cloud and my app stays on
localhost until Week 10 — would you recommend a tunnel such as ngrok, or
testing the scenario against a Make webhook first?
