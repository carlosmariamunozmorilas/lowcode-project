# Platform comparison: Flask (this app) against Bubble, Glide and Power Apps

*Facts gathered on 2 December 2026 for CA2's stack justification (scalability, lock-in, total
cost of ownership, maintainability). Compiled by Claude Code from the platforms' own pricing pages,
read that day, and from the sources listed at the end. Prices are in US dollars as the pages show
them and change often; recheck before submitting.*

> **Facts only.** Which platform fits better, and why this project uses Flask, is design judgement
> and is Carlos's to write (section 3, ✍️). Figures marked *(third party)* come from blogs or
> comparison sites, not the vendor, and disagree with each other; treat them as indications.

## 1. What each platform charges and includes

| | **Flask + SQLite (this app)** | **Bubble** | **Glide** (GlideOS) | **Power Apps** |
|---|---|---|---|---|
| Free tier | Everything is free and open source (Flask, SQLite, pytest, Ruff); the app is MIT-licensed | Free plan, 50K workload units a month; no custom domain | Free plan: 2 team members, **0 published apps** | Developer Plan, free |
| Paid entry | Hosting only, from Week 10 (AWS Lightsail, Render, Fly.io or Railway; cost not chosen yet) | Starter $32/month billed annually (175K workload units) | Basic $25/month (publishing allowed, 100 credits, unlimited guests) | Premium $20 per user per month, paid yearly ($12 at 2,000+ seats) |
| Higher tiers | — | Growth $119 (250K WU, 2 editors), Team $349 (500K WU, 5 editors), Enterprise on request; all billed annually, "save up to 20% annually" | Plus $50, Pro $125 (5 members, 500 credits), Enterprise on request; "annual plans are coming soon" | Dataverse database capacity add-on $40 per GB per month |
| What the meter counts | Server resources at the host | **Workload units**: the work the live app does. Overage is paid "as you go" on Starter to Team (no unit price on the page) | **Credits** (extra credits on paid plans only, price not on the page) | **Users**: each person who uses the app needs a licence |
| Data included | Limited only by the server's disk | File storage extra at $3 per 100 GB a month | Row limits not on the page; 25,000 / 50,000 / 100,000 rows by tier *(third party, Glide Classic)* | 250 MB database and 2 GB files per Premium user, pooled across the organisation |
| Announced change | — | — | GlideOS is separate from "Glide Classic", which keeps its own pricing | Premium to $22 (and $14 at 2,000+ seats) from 1 January 2027 *(third party; not on Microsoft's page)* |

## 2. Lock-in, scale and maintenance

| | **Flask + SQLite** | **Bubble** | **Glide** | **Power Apps** |
|---|---|---|---|---|
| Can the app's logic leave the platform? | Yes: it is ordinary Python in a Git repository | **No code export** *(third-party guides)*. Bubble's own ownership page says its source code would be released only if Bubble shut down | Not stated on the pricing page | Not stated on the pricing page |
| Can the data leave? | Yes: one SQLite file, standard SQL | Yes: CSV, JSON or NDJSON export, and a generated REST API | Spreadsheets can be a data source; export not stated on the pricing page | Dataverse is Microsoft's database; export not covered here |
| Testing | 758 automated tests on 1 January 2027, run by hand before each merge (`python -m pytest`) | Not covered here | Not covered here | Not covered here |
| Version history and review | Git commits and pull requests (38 so far), readable by the marker | Not covered here | Not covered here | Not covered here |
| Who can maintain it | Anyone who reads Python and SQL | Bubble editors on the plan (2 on Growth, 5 on Team) | Team members on the plan | People with Power Apps licences in the organisation |
| What scaling costs | A bigger server; SQLite allows one writer at a time, so heavy concurrent use would need PostgreSQL (the course's planned path) | More workload units: a higher tier or pay-as-you-go | More credits or a higher tier | One licence per additional user |

"Not covered here" means this comparison did not check it; it is not a claim that the platform
lacks it.

## 3. Which fits this project, and why ✍️

✍️ *Carlos to write, against the CA2 criteria: scalability, lock-in, total cost of ownership,
maintainability. For example: what the per-user pricing of Power Apps would cost for a five-person
agency team; what workload units mean for an app that loads daily shop data; what the marker can
read in a repository that a visual builder does not show; and what the Flask path costs you
instead (hosting, security, your own time).*

## Sources (read on 2 December 2026)

- Bubble pricing: <https://bubble.io/pricing>
- Bubble, exporting data: <https://bubble.io/support/en/articles/10630310-exporting-data>
- Bubble, exporting your app: <https://bubble.io/support/en/articles/18337497-exporting-your-bubble-app>
- Bubble, application and data ownership: <https://manual.bubble.io/account-and-marketplace/application-and-data-ownership>
- Glide pricing (GlideOS): <https://www.glideapps.com/pricing>
- Glide row limits *(third party)*: <https://www.softr.io/blog/glide-pricing>
- Power Apps pricing: <https://www.microsoft.com/en-us/power-platform/products/power-apps/pricing>
- Power Apps 2027 price change *(third party)*: <https://www.alphabold.com/power-apps-pricing/>, <https://praviminds.com/power-apps-licensing-cost-guide/>
- No code export *(third party)*: <https://www.weweb.io/blog/bubble-alternatives-without-vendor-lock-in>
