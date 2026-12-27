# Week 6: UI and accessibility review

*Session 6, UX/UI design principles. Checks run on 2 December 2026 against the local demo
(fictional data, `scripts/generate_shop_data.py`). Branch `feature/week06-accessibility`.*

> **Who wrote what.** The check results, the fixes and the facts in this file were produced with
> Claude Code. The parts marked ✍️ are design judgement and are Carlos's: the heuristic
> scores and "what I could not fix and why".

## 1. Heuristic scores (before any change) ✍️

Score each heuristic **from 1 to 5**, as the Session 6 brief and solution sheet ask, with one
line of evidence from the "before" screenshots in `docs/portfolio/img/week06-before/` (desktop) and
`week06-before/phone/` (375 px wide). The brief does not say which end is best. **Decided
13 December (Carlos): the direction of Nielsen's severity rating, so a higher score is a worse
problem:** 1 = no usability problem, 2 = cosmetic, 3 = minor, 4 = major, 5 = catastrophe
(Nielsen's 0–4 severity scale moved up by one, to keep the brief's 1 to 5). The "what to check"
column is the brief's own question for each heuristic.

| # | Nielsen heuristic | What to check (from the brief) | Severity /5 | Evidence (one line) |
|---|---|---|---|---|
| 1 | Visibility of system status | Does anything confirm a task was saved? | 1 | The app responds to what I do: it confirms that the action was created as I intended (`week06-after/12-create-still-works-result.jpg`). |
| 2 | Match between system and the real world | Is the language yours or the database's? | 1 | The app is in English, the language its users work in, and people in an agency understand terms such as *holdout* and *hurdle*. |
| 3 | User control and freedom | Can you undo, or cancel out of a form? | 3 | The action form had no Cancel button (`07-new-action-form.jpg`). The only ways out were the menu or the browser's back arrow, so you had to know the interface already. |
| 4 | Consistency and standards | Do buttons look and behave alike? | 2 | The buttons worked, but they all looked the same: only their appearance needed to change. |
| 5 | Error prevention | Can you submit an empty form? | 3 | An action could be created with only a title. Mistakes happen, but you see them and correct them. |
| 6 | Recognition rather than recall | Do you have to remember ids? | 1 | Almost everything is chosen from lists with names, so there is little to remember (`07-new-action-form.jpg`). |
| 7 | Flexibility and efficiency of use | Any shortcut for frequent actions? | 1 | It does its job correctly. The app has these shortcuts: *start an action*, *Review queue*, *New action*, plans in order of fit with the store, and the month selector. |
| 8 | Aesthetic and minimalist design | Anything on screen earning no keep? | 2 | It worked, but it looked ugly and empty: a plain background, with nothing to separate tables or paragraphs (`03-dashboard-growth-system.jpg`). |
| 9 | Help users recognise, diagnose and recover from errors | Is the error message actionable? | 1 | The error message appears when it should and does its job. |
| 10 | Help and documentation | Is any needed? | 2 | There was no help page or glossary. |

*Scored by Carlos on 27 December, one heuristic at a time, looking at screenshots of the app before the changes,
from 17 November and 2 December. The scores are Carlos's. Claude Code translated and tidied the reasons, added the file names
and proposed the reason in row 6, which Carlos accepted. What changed afterwards is in section 3.*

*Stretch (from the brief):* re-score after the changes. Did anything get worse?

## 2. What the accessibility checks found

**Method.** The four Lab 2 checks were run on 14 pages: 11 as a lead (*Marta Gil*), the two
admin pages as the admin (*Ana Ruiz*), and the sign-in page signed out. Each page was opened in
headless Chrome and checked by a script (`docs/evidence/session06/a11y-check.js`, AI-generated),
at three widths: desktop (1366 px), **200% zoom** (683 px, the same layout width as 1366 px at
200%) and phone (375 px). Keyboard use was tested by sending real Tab and Enter key presses.
The raw results are in `docs/evidence/session06/checks-before-*.txt` and `checks-after-*.txt`.

| Check | Before | After |
|---|---|---|
| **1. Keyboard only** | Every link, button and field is reachable with Tab, in reading order; no positive `tabindex`, no clickable `<div>`. The browser's default focus ring shows on every control (screenshot `10-skip-link-on-first-tab.png` shows it on the dark header). **But no skip link:** a keyboard user tabs through the whole header (4 to 6 stops, depending on the role) on every page. | First Tab lands on **"Skip to main content"**; Enter moves focus to `<main>` and the next Tab goes to the first control of the page. |
| **2. Contrast** (4.5:1 body text, 3:1 large text) | No text below the threshold on any page. Main pairs: body text 13.9:1, muted text 4.9:1 (5.2:1 on white), header links 14.8:1, status pills 11.9:1, error message 6.9:1, success message 5.6:1. | Unchanged (no colours changed). |
| **3. Labels and landmarks** | Every input, select and textarea has a `<label for>` (no placeholder-only fields); one `<main>`, one `<h1>` per page, no skipped heading levels, `lang="en"`, active tab marked with `aria-current="page"`, messages announced with `role="status"`. **Failures:** an **empty table header** (`<th></th>`) on *Plans* and *Admin: clients*; repeated control names: six links called just "start an action" on *Plans* and one "Deactivate" button per client, which a screen-reader user hears out of context. | Both headers have text (hidden visually: "Use", "Change status"); each link and button now names its plan or client to screen readers. |
| **4. Zoom to 200%** | No page scrolls sideways, except **Admin: people**, 14 px too wide at 683 px (long email addresses). | Fixed: the email column may wrap. |
| Phone (375 px) | No page scrolls sideways; wide tables scroll inside themselves. | *Corrected 26 December:* after these fixes, the hidden text added to *Plans* and *Admin: clients* made both pages scroll sideways (526 and 480 px). Fixed that day, see §3. |
| Colour alone | Status pills and badges always show a word ("closed", "running", "fictional"); colour is never the only signal. | Unchanged. |

## 3. What was fixed

| Fix | Files | Proof |
|---|---|---|
| Skip link to the main content on every page | `templates/base.html`, `static/style.css` | First Tab focuses it; Enter moves focus to `<main id="main">` |
| Empty table headers given a name | `templates/plans.html:8`, `templates/admin_clients.html:7` | `emptyTh` = 0 on all 14 pages |
| Links and buttons named in context ("start an action from plan 03, Discounts", "Deactivate Luna Home") | same two templates | text hidden visually, read by screen readers |
| Email column wraps at 200% zoom | `templates/admin_users.html`, `static/style.css` | no page wider than the window at 683 px |

The full test suite still passes (158 tests) and lint is clean.

**Second round, 26 and 27 December 2026.** Carlos kept the app's own CSS (§4) and chose blue for the
main button from three options shown on the real review screen.

| Fix | Files | Proof |
|---|---|---|
| The main action of each screen is a blue button; reject and cancel are white with a red border; the rest are white with a grey border | `static/style.css`, five templates | tests 59b and 59c; `week06-after/13-buttons-2026-12-26.png`. White on blue 6.7:1, red on white 8.2:1 |
| Every table has its own name (`<caption>`, hidden visually), in the client report too | eleven templates | test 59 reads every template; `tablesNoCaption` = 0 |
| A visible focus outline of our own: blue on the page, white on the dark header | `static/style.css` | `:focus-visible` rule, seen on a button and on a header link |
| *Plans* and *Admin: clients* no longer scroll sideways on a phone | `static/style.css` | no page wider than the window at 375 px |
| The action form has a **Cancel** button: back to the store, or to the action when editing, without saving (Carlos's request while scoring heuristic 3) | `templates/action_form.html`, `static/style.css` | test 59d |
| *New action* is a blue button apart from the tabs, *start an action* is an outlined button, and each action status has its own colour next to its word (Carlos found the buttons and colours monotonous while scoring heuristic 4) | `static/style.css`, five templates | tests 59e and 59f; `week06-after/14-plans-2026-12-26.png` |
| White panels with a border, a shadow and a blue top line on a tinted page; blue table headers, alternate rows shaded (Carlos: the page looked poor and empty, with nothing to mark off tables or paragraphs; he chose this from two mockups) | `static/style.css` | contrast and width checks below; `week06-after/15-dashboard-panels-2026-12-27.png` |
| The action form is in three groups: five fields required to create it, those needed before review, and the optional ones. Dates open a calendar and the hurdle is explained | `templates/action_form.html`, `routes/actions.py` | `tests/test_action_form_defaults.py`; `week06-after/16-form-groups-2026-12-27.png` |
| The action page lists what is still missing before review, instead of saying it only when the review is refused | `lifecycle.py`, `templates/action.html` | `tests/test_lifecycle.py`; `week06-after/17-missing-before-review-2026-12-27.png` |
| A **Plan library** in the top bar, the store's menu kept on action and component pages, and the current section marked | `templates/plan_library.html`, `templates/_client_tabs.html`, `templates/base.html`, `routes/clients.py` | `tests/test_interface.py` 61a to 61d; `week06-after/18-plan-library-2026-12-27.png` |
| When the action form is refused, the field that fails is marked in red with the message beside it, not only at the top | `templates/action_form.html`, `routes/actions.py` | `tests/test_action_form_defaults.py`; `week06-after/19-field-error-2026-12-27.png` |
| After a refused action form, the cursor goes to the field that fails, so a screen reader says the error at once (found with NVDA) | `templates/action_form.html` | `tests/test_action_form_defaults.py`; NVDA says "invalid entry" and the message |
| A **Help** page in the top bar: how an action works in seven steps, a glossary, and what the app does not cover | `templates/help.html`, `routes/clients.py` | `tests/test_interface.py` 63, 64; `week06-after/20-help-2026-12-27.png` |
| Three empty headers in the client report (added after the first round) have text | `templates/client_report.html` | `emptyTh` = 0 |

The same script was run again on 21 pages at the three widths (two of them, an unfinished action and a form with an error, made for the check in a scratch copy of the database): no failure in labels, headings,
empty headers, table names, contrast or width, and wide tables still scroll on a phone (`docs/evidence/session06/checks-2026-12-26-*.txt`).
Tab and Enter were not pressed again; the one control added, Cancel, is an ordinary link, and *New action* now comes last in its menu.

**Creating still works (the brief's acceptance check).** After the fixes, an action was created
through the browser on a scratch copy of the demo database, signed in as the fictional lead:
the form (`week06-after/11-create-still-works-form.jpg`) saved, and the app showed "Action
created." with the new action (`12-create-still-works-result.jpg`).

Screenshots: `docs/portfolio/img/week06-before/` and `week06-before/phone/` (before),
`docs/portfolio/img/week06-after/` and `week06-after/phone/` (after).

## 4. Found but not changed (facts)

- **Tables had no `<caption>`** (15 tables on 2 December). **Fixed on 26 December**, see §3.
- **On phones, tables are switched to `display: block`** so they can scroll sideways. A table
  restyled this way may stop being announced as a table. **Checked on 27 December in Chrome 159:** at
  phone width it still hands all 33 tables on the 21 pages to a screen reader as named tables, with every row,
  heading and cell (`docs/evidence/session06/table-tree-2026-12-27.txt`). NVDA, a real
  screen reader, announces the store dashboard's tables word for word the same at 375 px as on a desktop.
  Not checked in Safari (iPhone).
- **The focus ring was the browser's default. Fixed on 26 December**, see §3. Seen in Chrome
  only; other browsers were not tested.
- **Two form defaults are wrong (found by the create check, not caused by the fixes):** on a
  blank *New action* form the **Hurdle** box is empty instead of showing €500, so an action created
  without a plan is saved with a **€0 hurdle**. In `templates/action_form.html:37`, `action.hurdle_eur
  is not none` is true when the value is missing altogether, so the `else 500` never applies. And
  **Benefit type** shows "avoided cost" first (the options are sorted alphabetically), although the
  route's own default for a blank form is "contribution". Recorded in `docs/week07-bugs.md`
  (rows 24–25) and **fixed in PR #41**, with tests.
- **A real screen reader was used on 27 December:** Claude Code ran NVDA 2026.3.3 on six pages in Chrome and
  read its record of what it said (`docs/evidence/session06/screen-reader-nvda-2026-12-27.txt`). Tables, headings,
  fields and menus were announced properly. It found one fault the automated checks had missed: after a
  refused action form, nothing said that it had failed. **Fixed the same day**, see §3. **Still not done:** no person
  has listened to it, no blind user has tried it, and VoiceOver (iPhone, Mac) was not used.
- **The Lab 1 redesign was not done.** The lab asks to regenerate the templates with Tailwind.
  **Decided 26 December (Carlos): the app keeps its own stylesheet.** His
  reason: the application is already well developed. Adding Tailwind would mean going back over
  every screen, a change too broad and too deep for what the interface needs, which is not much.
  Small improvements can be made in the CSS the app already has. *(Carlos's words, translated from
  Spanish and tidied with Claude Code.)*

## 5. What I could not fix and why ✍️

**I did not redo the design with Tailwind.** The application is already well developed. Adding Tailwind
would mean going back over every screen, a change too broad and too deep for what the interface needs,
which is not much. I improved the CSS the app already has instead.

**I did not test the app on an iPhone, in other browsers or with a blind person.** I ran out of time. The
app was tested with a real screen reader, NVDA, but only in Chrome on Windows, and by reading what it
said, not by listening to it.

*(Carlos's reasons, 26 and 27 December, translated from Spanish and tidied with Claude Code, which also
ran the NVDA test.)*
