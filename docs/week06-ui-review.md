# Week 6: UI and accessibility review

*Session 6, UX/UI design principles. Checks run on 2 December 2026 against the local demo
(fictional data, `scripts/generate_shop_data.py`). Branch `feature/week06-accessibility`.*

> **Who wrote what.** The check results, the fixes and the facts in this file were produced with
> Claude Code. The parts marked ✍️ are design judgement and are Carlos's to write: the heuristic
> scores and "what I could not fix and why".

## 1. Heuristic scores (before any change) ✍️

Score each heuristic from 0 (no problem) to 4 (usability catastrophe), with one line of evidence
from the "before" screenshots in `docs/portfolio/img/week06-before/` (desktop) and
`week06-before/phone/` (375 px wide).

| # | Nielsen heuristic | Score | Evidence (one line) |
|---|---|---|---|
| 1 | Visibility of system status | ✍️ | ✍️ |
| 2 | Match between system and the real world | ✍️ | ✍️ |
| 3 | User control and freedom | ✍️ | ✍️ |
| 4 | Consistency and standards | ✍️ | ✍️ |
| 5 | Error prevention | ✍️ | ✍️ |
| 6 | Recognition rather than recall | ✍️ | ✍️ |
| 7 | Flexibility and efficiency of use | ✍️ | ✍️ |
| 8 | Aesthetic and minimalist design | ✍️ | ✍️ |
| 9 | Help users recognise, diagnose and recover from errors | ✍️ | ✍️ |
| 10 | Help and documentation | ✍️ | ✍️ |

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
| Phone (375 px) | No page scrolls sideways; wide tables scroll inside themselves. | Unchanged. |
| Colour alone | Status pills and badges always show a word ("closed", "running", "fictional"); colour is never the only signal. | Unchanged. |

## 3. What was fixed

| Fix | Files | Proof |
|---|---|---|
| Skip link to the main content on every page | `templates/base.html`, `static/style.css` | First Tab focuses it; Enter moves focus to `<main id="main">` |
| Empty table headers given a name | `templates/plans.html:8`, `templates/admin_clients.html:7` | `emptyTh` = 0 on all 14 pages |
| Links and buttons named in context ("start an action from plan 03, Discounts", "Deactivate Luna Home") | same two templates | text hidden visually, read by screen readers |
| Email column wraps at 200% zoom | `templates/admin_users.html`, `static/style.css` | no page wider than the window at 683 px |

The full test suite still passes (158 tests) and lint is clean. Creating an action is covered by
the existing tests; the markup of the new-action form was not changed.

Screenshots: `docs/portfolio/img/week06-before/` and `week06-before/phone/` (before),
`docs/portfolio/img/week06-after/` and `week06-after/phone/` (after).

## 4. Found but not changed (facts)

- **Tables have no `<caption>`** (15 tables): each sits under an `<h2>` that names it, which
  screen readers can use, but the table itself is not named.
- **On phones, tables are switched to `display: block`** so they can scroll sideways. Some screen
  readers stop treating a table restyled this way as a table. Not tested with a real screen reader.
- **The focus ring is the browser's default**, with no `:focus-visible` style in the stylesheet.
  It is visible in Chrome; other browsers were not tested.
- **No real screen reader was used** (NVDA, Narrator or VoiceOver); all checks above are automated
  or keyboard-only.
- **The Lab 1 redesign was not done.** The lab asks to regenerate the templates with Tailwind; the
  app keeps its own stylesheet until that decision is made.

## 5. What I could not fix and why ✍️

✍️ *Carlos to write: which of the items in section 4 (or others you found) you are leaving, and
why, in your own words.*
