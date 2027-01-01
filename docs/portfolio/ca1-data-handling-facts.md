# CA1 section 6: data, access and retention, checked facts

**To-do item 154.** Checked by Claude Code on 19 December 2026, read only: no setting was changed and no secret value
was read. Section 3 and the secrets were checked again on 24 December (item 24). Why each choice is acceptable is Carlos's to write (items 21, 73 and 140).

**How to read it.** "Checked" means seen in the Make configuration, a run record, the code or a permissions list.
"Not verified" means I could not see it. All stores, orders and test emails are fictional.

## 1 · Where the secrets are

| Secret | Where it is kept | Who can read it | Status |
|---|---|---|---|
| Four API secrets, one per automation group | App side: environment variables (`.env` on the laptop, never committed) | Whoever controls the laptop | Checked in `config.py` and `.gitignore` |
| The same four | Make side: team variables | Every team member and organisation admin | Checked |
| Session key and outbox secret | `.env` | As above | Checked: names only |
| Gmail, Google Sheets and AI access | Make connections, not in any scenario or file | Make holds them | Checked: four connections, all working |

- **Make does not encrypt team variables.** Its help page says "Variable values are not encrypted as they are stored
  in plain text" and that variables are not meant for secrets [1]. This is a known, accepted risk, not a solved one.
- The four secrets were changed on 13 December (item 138) and again on 24 December (item 24). After the second change each
  automation made one signed request from Make to a temporary copy of the app, and all four were accepted (200): A2
  `34e7b35ae1004ae5abe279e7f0a55ad0`, A4c `43b6a199d39347dab977c60999de262d`, A5 `95593b8e1a154d01a5af91884043fd4a`, A3
  `1af113d229cf48749b96f7b1a81c64bb`. The copy was set up with nothing to act on, so these runs prove the keys, not the
  other steps. A4 uses the same key as A4c and was not run.
- The signature is visible in Make's run history, but the secret itself is not in the request records read today.

## 2 · What each automation may do

Enforced by the app (`config.AUTOMATION_SCOPES`). A missing or wrong signature gets 401.

| Secret | May write | May read |
|---|---|---|
| Shop intake (A2) | Shop data | List of active clients |
| Alert (A3) | Alerts | Clients, figures and alert flags |
| Approval routing (A4, A4c) | Nothing | Clients, actions and pending reviews |
| Report draft (A5) | Report drafts | Clients and monthly figures |

A1 does not call the app, so it has no secret.

**Two weak points found:**

1. **A3 and A4 do not check who called them.** The app signs its announcements, but no step in either scenario
   verifies that signature. The web address is the only protection. A forged call carries ids only and Make then asks the
   app for the real state, so it cannot invent data. It could start an alert check, even for another client or an older
   month, or send an approval email again. **Accepted by Carlos on 20 December 2026 while the data is fictional (item
   127)**; before real data, both scenarios should check the signature.
2. **The Gmail permissions were not checked.** Earlier notes say the mailbox connection can send and read mail.

## 3 · Access to the Make account and the Sheets

| Item | Finding |
|---|---|
| Two-step login on Carlos's own Make account | On. It was off until 24 December, when Carlos turned it on; seen in Profile, tab 2FA [2] |
| Two-step login forced for members | Off (organisation setting) |
| Team members | Checked 24 December: Carlos is the only user of the organisation, and it has one team |
| Run log, A1 log and data feed (three Google Sheets) | Private: the only person with access is the owner |

## 4 · What data goes where

| Automation | Passes through Make | Sent to the AI | Sent by email | Kept in the Sheets |
|---|---|---|---|---|
| A1 Email sorting | The whole email: name, address, headers, text | Subject (not masked) and first 2,000 characters of the body, with addresses and phone numbers masked. **Names are not masked** | Reply to the sender. The team notice carries sender name, address and subject | Time, label, planned action or `reply sent`, run id |
| A2 Shop data | Order rows with a customer code such as `C-L04404`, dates, channel, revenue, costs | Nothing | Batch ids and the reason for a refusal | **Feed: the same order rows.** Log: batch id and result |
| A3 Alerts | Client, flag text, consultants' email addresses | Nothing | Client name, action title, link | Flag id |
| A4 and A4c Approvals | Names and email addresses of requester and reviewer, action title | Nothing | Names, action title, client name, decision note, link | Action id and status |
| A5 Report draft | Monthly totals, client name, titles of closed actions, texts of the month's alerts (they name actions and components) | The same. **No orders and no customer codes** | Notice that a draft is waiting | Client, month and result |

Three points that matter for section 6:

- **Masking has limits.** It covers the body only, and only text shaped like an email address or a phone number. A
  name, a postal address, a number written in words or anything in the subject still reaches the AI.
- **A customer code is still personal data** if someone can link it to a person. Here the customers are invented. With a
  real client, A2 would put customer-level rows in Make and in a Google Sheet.
- **The test staff addresses are aliases** (`name+alias@`) of Carlos's own mailbox, and test mail went to Carlos's inbox. No
  third party was emailed.

## 5 · The AI provider

| Question | Finding | Source |
|---|---|---|
| Who processes it? | Make's own AI provider. A1's model is labelled GPT-5 nano (OpenAI). A5 uses Make's "large" setting; **the model behind it is not shown** | Make configuration |
| Is OpenAI a declared subprocessor of Make? | Yes: "OpenAI OpCo, LLC", for customers using AI services, hosted in the United States | [3] |
| Where is A1's text processed? | In the **US**, even for an EU account. The page says all OpenAI models in Make's AI provider go to the US | [4] |
| Is there a data processing agreement? | Yes. Make's terms include it. It binds subprocessors to the same data protection duties | [5], [6] |
| How long does the AI provider keep the text? | **Not stated by Make.** OpenAI's general rule for its API is up to 30 days for abuse monitoring | [4], [7] |
| Is the text used for training? | **Not stated by Make for this feature.** OpenAI says API data is not used for training by default | [7] |

The OpenAI page describes OpenAI's own API customers. Here the customer is Make, so it is a good indication, **not proof
of Make's contract**. To close this, ask Make support: "For Make's AI provider, how long does OpenAI keep our prompts, and are
they used for training?"

## 6 · How long data is kept

| Place | Kept for | Status |
|---|---|---|
| Make run history (full content, including A1's whole emails) | 30 days on this plan | Checked |
| Make webhook logs | 3 days | Checked |
| Run log, A1 log and feed Sheets | 90 days, deleted by hand | Approved 1 January 2027 (item 172) |
| App: orders and test groups | The project period plus 24 months | Approved 1 January 2027 (item 172) |
| App: accepted shop batch | Only a row count is kept with the event; the orders themselves go to the app's tables | Checked |
| App: refused batch | The content received, up to 20,000 characters | Checked |
| App: events, actions, leavers | Events 90 days; actions the project period plus 24 months; leavers pseudonymised after 12 months | Approved 27 December (item 134); **not applied by the app**: manual procedure in `gdpr.md` (item 172) |
| Deletion | Nothing deletes old data automatically | Accepted as a known limit, with a manual procedure (item 172) |

## 7 · What the messages carry

The first version of `docs/design/gdpr.md` said messages carry "the action number and a link, never content"; the page
was corrected on 27 December 2026. **Today** A3, A4 and A4c send titles, client names and people's names, and A4 sends the decision note.
Item 126 accepted this for fictional data only.

**Proposed for real use:** send only the action number and the link, and let the person read the rest after signing in.

## 8 · Still open

- [x] Two-step login on the Make account and the list of team members (item 24, 24 December 2026).
- [x] Retention periods for events, actions and leavers (item 134, approved 27 December 2026).
- [x] Orders, test groups and the Google Sheets, and applying the periods by hand as a known limit (item 172, 1 January 2027).
- [ ] Make's answer on AI retention and training.
- [ ] The model behind the "large" setting.
- [x] Whether A3 and A4 should check the app's signature: not for this fictional demonstration; yes before real data
  (item 127, accepted 20 December 2026).
- [ ] ✍️ *Carlos: why this is acceptable, in your own words (items 21, 73, 140).*

## Sources (read 19 December 2026)

1. Make, Custom variables: https://help.make.com/custom-variables
2. Make, Two-factor authentication: https://help.make.com/two-factor-authentication
3. Make, List of sub-processors, in effect from 12 December 2025: https://cdn.make.com/cms/documents/make-sub-processors-november-2025.pdf
4. Make, AI providers and data zones: https://help.make.com/ai-providers-and-data-zones-in-make
5. Make, Terms and conditions: https://www.make.com/en/terms-and-conditions
6. Celonis Data Processing Agreement for Make, last modified 3 May 2024, section 6: https://cdn.make.com/cms/documents/data-processing-agreement.pdf
7. OpenAI, Data controls in the API platform: https://developers.openai.com/api/docs/guides/your-data
