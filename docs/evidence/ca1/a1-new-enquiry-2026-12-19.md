# A1: a new enquiry gets the automatic reply, 19 December 2026

One invented enquiry, sent by Claude Code from the test address at Carlos's request (to-do item 146). The last automatic
reply to that address was on 14 November, more than 30 days before. Copied from Make's record and from the test mailbox.
Email addresses and the form link are left out. Times are UTC.

| | |
|---|---|
| Run | `8218038d11a340d1a338e6c77122276c`, 14:25:06, success, 5.213 seconds, 8 operations, 8.03 credits |
| AI's answer | `inquiry` |
| Sent-folder check | No reply found in the last 30 days |
| Log row | `2026-12-19 14:25`, `inquiry`, `reply unless answered in the last 30 days`, and the run id |
| Automatic reply | Sent, and received in the same thread as the enquiry, **but in the spam folder** |
| Team notice | Sent; Gmail's answer to Make includes the label `INBOX` |

## The enquiry

> Subject: Growing our online ceramics store
>
> Hello, I run a small online store selling handmade ceramics on Shopify. We get a fair number of visits, but few people
> come back for a second order. Could you tell me how you work with stores like ours and what the first step would be?
> Thanks, Test sender (A1 new-enquiry test, 19 Dec 2026)

## The reply

> Subject: Re: Growing our online ceramics store
>
> Hi Carlos,
>
> Thank you for getting in touch and for considering Scaling to help your business grow.
>
> We are a small team of growth consultants for online stores. We work in short, measured pilots: we agree a change, predict
> its effect before we start, and judge it on the extra profit it brings in your own orders — not on clicks or
> platform-reported ROAS. Our app keeps that record for every action, so you always see what paid off and what didn't.
>
> The next step is a 30-minute onboarding call, where we'll explain how we work, show you the app, and agree what we need to
> assess where your store stands today.
>
> **Before the call, please tell us about your store in this short form** (about 5–8 minutes; ranges and rough figures are
> fine): *[form link]*. When you submit it, you'll be able to book a time for the call.
>
> We'll agree a secure way to share data during the call. Please never send passwords or customer lists by email.
>
> Best regards, Alex, Scaling
>
> *This is an automatic reply confirming we received your message; a member of the team will follow up personally.*

As received: [`e9-new-enquiry-reply-in-spam.jpg`](img/e9-new-enquiry-reply-in-spam.jpg).

## The team notice

> Subject: New inquiry: *sender's address*
>
> New inquiry from *sender*. Subject: Growing our online ceramics store. The automatic reply with the intake form has been
> sent. Their answers will arrive from Google Forms when they submit it. Please follow up personally.

## What this shows, and what it does not

- A1 sorted the enquiry, answered it once, logged it and told the team.
- **The reply went to spam.** Gmail's explanation: "similar to messages that were identified as spam in the past". A real
  prospect could miss it. Make shows the run as a success, and the team notice says the reply "has been sent": neither
  can see where it landed.
- One message to one Gmail address does not say how often this happens, nor why. The three replies sent later that day by
  the copy, to the same address, went to spam too ([failure tests](a1-failure-tests-2026-12-19.md)).
- Carlos accepted this as a known limit of A1 on 19 December. No fix was tried.
