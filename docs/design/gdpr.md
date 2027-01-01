# Data protection — the GDPR write-up

*Brought up to v2 by Claude Code on 27 December 2026 (to-do item 91), against the schema, the code and
the [data handling facts](../portfolio/ca1-data-handling-facts.md). Decisions still open are marked ❓
and are Carlos's.*

Brief requirement 6: *lawful basis, data minimisation, retention period, and who
can see personal data.* Written for the application as it would run in a real
team. In this project every record is invented — no real store, staff,
customers or figures — so no real personal data is processed during the course.

## What personal data there is

**Three groups of people: the team, the stores' customers and prospects.** Every record is invented,
but the design treats it as it would have to be treated with real people.

| Data | About whom | Why it is needed |
|---|---|---|
| Full name | Each team member | Shows who raised, owns, reviewed and certified each action — the point of the record |
| Work email | Each team member | Sign-in; where approval requests and reminders are sent |
| Password hash | Each team member who signs in | Sign-in. The password itself is never stored |
| Actor on each history row | Each team member | Who changed what, and when — the audit trail |
| Failed sign-ins and the end of a lock | Each team member who signs in | Stops password guessing |
| Customer code on each order (such as `C-L04404`), with date, channel, amounts and whether the customer is new | Each store's customers | Measures orders, new customers and contribution |
| Customer code and test or control group | Customers in a pilot | Compares the two groups |
| Name, email address and message | Prospects who write to the agency (automation 1) | Replies to them. **Not stored in the app**: it passes through Gmail and Make |
| Name, email address and figures about their store | Prospects who fill in the intake form | Prepares the first call. Stored by Google Forms, not in the app |

**A customer code is still personal data.** It carries no name, but it follows one
shopper's orders over time, so it is pseudonymised data (Article 4(5)). The app
never receives customers' names, email addresses or postal addresses, and it
refuses a customer code that contains `@`. Sessions and ad spend are daily totals
per store and describe no individual.

**One residual risk:** action titles, hypotheses and notes are free text, so a
person could type a customer's name into one. The form does not warn against it, and the
automations forward some of it: action titles go into emails and into the
monthly report prompt, and a decision note into the email to the requester (see
[`stride.md`](stride.md), T19 to T21).

## Lawful basis

**Legitimate interests** (Article 6(1)(f)): an employer recording who did,
approved and certified which piece of work, so that marketing spend can be
accounted for. The processing is expected by the staff involved, limited to
work data, and gives them nothing to object to beyond what any work tracker
records. A short legitimate-interests assessment goes in the Week 11
governance document. Consent is not the right basis — staff cannot freely
refuse a work tool.

**Prospects:** answering their own request, a step before a contract (Article
6(1)(b)). A question is not consent to marketing.

**The stores' customers:** with a real client, the store would normally decide why
and how its customers' data is used, and the agency would work on its
instructions. That needs a data-processing agreement with each store, and the
basis would be the store's. ❓ *To be confirmed before any real use; no real
customer data is processed in this project.*

## Data minimisation

- Team: name, work email and role — nothing else about a person: no phone, no photo,
  no personal address, no tracking.
- Customers: a code, never a name or contact details.
- Emails to staff carry the client's name, the action's title and people's names;
  the answer to a request also carries the decision note. Accepted because the data
  is fictional (to-do item 126; [`stride.md`](stride.md), T21). For real use the
  proposal is to send only the action number and a link.
- The monthly report prompt gets monthly totals, the client's name, that month's alert texts and the titles of
  closed actions: no orders and no customer codes (T19).
- The email-sorting prompt gets the subject and the first 2,000 characters of the
  message. Email addresses and phone numbers are masked in the message, but not in
  the subject; names are not masked (T18).

## Retention

| Data | Kept for | Then |
|---|---|---|
| Actions, history, targets, measurements | The project period plus 24 months | Archived; the record is the business's accounting trail |
| A user who leaves | Account deactivated on the day | Pseudonymised after 12 months — see below |
| Outbound events | 90 days after delivery | Deleted — they are a delivery queue, not the record |
| Automation event payloads | 90 days | Deleted; the `(source, external_id)` key is kept so an old redelivery still changes nothing |
| Orders and test groups, with customer codes | Not proposed yet ❓ | — |
| Intake form answers | 6 months if no work follows, as the form promises | Deleted by hand |
| Make run history, including whole prospect emails | 30 days, set by the plan | Deleted by Make |
| Run log, email-sorting log and shop-data feed (Google Sheets) | No limit set ❓ | — |

Carlos approved the first four periods on 27 December 2026 (to-do item 134). The
rows marked ❓ are not decided. **Nothing in the app deletes or pseudonymises old
data automatically today**: building it, or declaring it as a known limit, is
item 172.

## Erasure without breaking the audit trail

The history tables cannot be edited — that is their purpose. So a request to
erase a former colleague does not delete their rows; it **pseudonymises the
user**: name becomes *Former user #17*, email becomes an address that cannot
receive mail, the account is deactivated. Every history row still points at
user 17, so the record stays intact and honest — *someone* approved this — but
no longer names the person. This is decided now because it is the one place
where the project's main invariant, a record that cannot be rewritten, meets a
data-protection right.

## Who can see personal data

| Who | Sees |
|---|---|
| Consultants and leads | For their assigned clients only: names on actions and their history, and that store's data |
| Admin | Names, emails and roles, to manage users; every store's data, to read only |
| The named reviewer and the requester | Their own approval messages by email |
| Make (processor) | Prospects' emails, order rows with customer codes, and the names and email addresses of the staff it writes to |
| Google (processor) | The emails in Gmail, the shop-data feed and logs in Sheets, and the intake form's answers |
| Calendly (processor) | What a prospect types when booking a call |
| AI provider, through Make (processor) | The masked prospect message, which can still hold a name; the report figures with the client's name, action titles and alert texts |

These companies would be **processors**, and each would need a data-processing
agreement before real data is used. Make's account is in its EU zone, but the text
that automation 1 sends to the AI is processed in the United States. The model
behind the monthly report, and how long the AI provider keeps prompts, are not
known: see the [data handling facts](../portfolio/ca1-data-handling-facts.md), sections 5 and 6.
