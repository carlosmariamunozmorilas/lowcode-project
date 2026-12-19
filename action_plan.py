"""The action plan: what went wrong, where to start, and what recovering it is worth.

Written rules, not an AI: the same data always gives the same plan. The app
proposes; a consultant decides, and every action still goes through approval.

The estimate is not a promise. It values what the store has lost against its own
average of the previous three months, and assumes an action wins back a share of
it. The shares are the project's own scenarios, not a standard; the plan uses the
conservative one. Once an action closes, its measured result sits next to it.
"""

import math
import sqlite3
from dataclasses import dataclass, field

import measure

SCENARIOS = (25, 50, 100)       # % of the loss recovered
CONSERVATIVE = SCENARIOS[0]
HORIZON_MONTHS = 6              # the client report also looks beyond the test window
# Causes before consequences: CAC and CPA rise when sales fall and spend does not.
CAUSES = ("conversion", "sessions", "orders", "average_order_value", "repeat_rate",
          "new_customers")
CONSEQUENCES = ("margin_pct", "cac", "cpa", "refund_rate")
# These are views of the same lost orders, so their values are never added up.
SAME_ORDERS = ("orders", "conversion", "sessions", "new_customers", "repeat_rate", "cac", "cpa")
LOSS_NAMES = {**dict.fromkeys(SAME_ORDERS[:5], "Orders missed"),
              "cac": "Higher advertising cost per sale", "cpa": "Higher advertising cost per sale",
              "average_order_value": "Smaller orders",
              "margin_pct": "Lower margin, refunds included",
              "refund_rate": "More refunds"}


@dataclass
class Step:
    """One proposed action and the weak metrics it works on."""

    plan: dict | None                   # None: the catalogue has nothing for this metric
    ratings: list[measure.Rating] = field(default_factory=list)
    cost: float | None = None           # preparation only: hours x the client's rate
    monthly: float | None = None        # € a month if all of the loss came back
    orders_to_pay: int | None = None    # extra orders that cover the preparation
    months_to_pay: float | None = None  # in the conservative scenario
    running: list[str] = field(default_factory=list)    # adopted before, for the same metrics

    @property
    def low_confidence(self) -> bool:
        return all(r.low_confidence for r in self.ratings)

    @property
    def expected_in_test(self) -> float | None:
        """The conservative estimate for the plan's own test window."""
        if self.monthly is None or not self.plan["default_window_days"]:
            return None
        return self.monthly * CONSERVATIVE / 100 * self.plan["default_window_days"] / 30

    @property
    def net_in_test(self) -> float | None:
        if self.expected_in_test is None or self.cost is None:
            return None
        return self.expected_in_test - self.cost

    @property
    def net_later(self) -> float | None:
        """After HORIZON_MONTHS of the conservative gain, if it lasts."""
        if self.monthly is None or self.cost is None:
            return None
        return self.monthly * CONSERVATIVE / 100 * HORIZON_MONTHS - self.cost

    @property
    def priority(self) -> str:
        """When to start, by the same net benefit the app asks for when an action closes."""
        if self.net_in_test is None:
            return "Not sized"
        if self.net_later < self.plan["default_hurdle_eur"]:
            return "Wait"
        if self.net_in_test < self.plan["default_hurdle_eur"] or self.low_confidence:
            return "Worth testing"
        return "Start now"

    @property
    def evidence(self) -> str:
        """How clear the problem is in the data, not how likely the action is to work."""
        if self.low_confidence:
            return "Low"
        return "High" if any(r.level == "very weak" for r in self.ratings) else "Medium"

    @property
    def effort(self) -> str:
        hours = self.plan["setup_hours"]
        return "Low" if hours <= 16 else "Medium" if hours <= 40 else "High"

    def impact(self, total: float) -> str:
        """The share of the month's whole loss that this action works on."""
        if not self.monthly or not total:
            return "Not sized"
        share = self.monthly / total
        return "High" if share >= 0.5 else "Medium" if share >= 0.2 else "Low"


def is_weak(rating: measure.Rating | None) -> bool:
    return rating is not None and rating.level in ("weak", "very weak")


def build(conn: sqlite3.Connection, client: sqlite3.Row, month: str) -> dict:
    """The whole plan for one complete month; `ratings` is empty when it cannot be rated."""
    ratings = {r.metric: r for r in measure.ratings(conn, client["id"], month)}
    values = monthly_values(conn, client["id"], month, ratings)
    steps = choose(conn, client, month, ratings)
    per_order = order_value(conn, client["id"], month)
    for step in steps:
        known = [values[r.metric] for r in step.ratings if values.get(r.metric)]
        step.monthly = max(known) if known else None
        if step.plan is None or not step.plan["featured"]:
            continue        # the other plans hold the app's defaults, not their own values
        step.cost = step.plan["setup_hours"] * client["hourly_rate_eur"]
        if step.monthly:
            step.months_to_pay = step.cost / (step.monthly * CONSERVATIVE / 100)
            if per_order and step.ratings[0].metric in CAUSES[:3] + CAUSES[4:]:
                step.orders_to_pay = math.ceil(step.cost / per_order)
    return {"ratings": list(ratings.values()), "steps": steps, "total": total(values),
            "losses": breakdown(values),
            "diagnosis": diagnosis(ratings), "per_order": per_order,
            "cost": sum(s.cost or 0 for s in steps)}


def order_value(conn: sqlite3.Connection, client_id: int, month: str) -> float | None:
    """What an order leaves before marketing, or None when it leaves nothing."""
    value = measure.known_cost_figures(conn, client_id, month)["per_order"]
    return value if value and value > 0 else None


def monthly_values(conn: sqlite3.Connection, client_id: int, month: str,
                   ratings: dict[str, measure.Rating]) -> dict[str, float]:
    """€ a month that each weak metric's whole loss is worth, from the store's own data."""
    per_order = order_value(conn, client_id, month)
    now = {m: r.current for m, r in ratings.items()}
    lost = {m: abs(r.baseline - r.current) for m, r in ratings.items() if is_weak(r)}
    out = {}
    if per_order:
        orders_lost = {
            "orders": lost.get("orders", 0),
            "conversion": lost.get("conversion", 0) * (now.get("sessions") or 0),
            "sessions": lost.get("sessions", 0) * (now.get("conversion") or 0),
            "new_customers": lost.get("new_customers", 0),
        }
        if "repeat_rate" in lost:
            orders_lost["repeat_rate"] = returning_orders_lost(conn, client_id, month)
        out = {m: n * per_order for m, n in orders_lost.items()}
    costs = measure.known_cost_figures(conn, client_id, month)
    if "average_order_value" in lost and (costs["margin_pct"] or 0) > 0:
        out["average_order_value"] = (lost["average_order_value"] * now["orders"]
                                      * costs["margin_pct"] / 100)
    if "margin_pct" in lost:
        out["margin_pct"] = lost["margin_pct"] / 100 * costs["base"]
    if "refund_rate" in lost:
        out["refund_rate"] = (lost["refund_rate"] / 100 * now["orders"]
                              * refund_cost(conn, client_id, month))
    if "cac" in lost:
        out["cac"] = lost["cac"] * now["new_customers"]
    if "cpa" in lost:
        out["cpa"] = max(0, now["cpa"] - ratings["cpa"].baseline) * now["orders"]
    return {m: v for m, v in out.items() if v > 0}


def returning_orders_lost(conn: sqlite3.Connection, client_id: int, month: str) -> float:
    """Orders from returning customers below the average of the three earlier months."""
    def count(m: str) -> int:
        start, end = measure.month_range(m)
        return conn.execute(
            """SELECT COUNT(*) FROM orders WHERE client_id = ? AND is_new_customer = 0
               AND substr(ordered_at, 1, 10) BETWEEN ? AND ?""",
            (client_id, start, end)).fetchone()[0]

    earlier = measure.previous_months(month, measure.BASELINE_MONTHS)
    return max(0, sum(count(m) for m in earlier) / len(earlier) - count(month))


def refund_cost(conn: sqlite3.Connection, client_id: int, month: str) -> float:
    """What an average refund of the month costs after the restocked product."""
    start, end = measure.month_range(month)
    return conn.execute(
        """SELECT COALESCE(AVG(r.amount_eur - r.restocked_cost_eur), 0)
           FROM refunds r JOIN orders o ON o.id = r.order_id
           WHERE o.client_id = ? AND substr(r.refunded_at, 1, 10) BETWEEN ? AND ?""",
        (client_id, start, end)).fetchone()[0]


def total(values: dict[str, float]) -> float:
    """All the loss, counted once: lost orders are one loss seen from several metrics,
    and refunds are already inside the margin."""
    return sum(breakdown(values).values())


def breakdown(values: dict[str, float]) -> dict[str, float]:
    """The parts of the total: the largest view of the same loss stands for the others."""
    out = {}
    for group in (SAME_ORDERS, ("average_order_value",), ("margin_pct", "refund_rate")):
        metric = max(group, key=lambda m: values.get(m, 0))
        if values.get(metric):
            out[LOSS_NAMES[metric]] = values[metric]
    return out


def choose(conn: sqlite3.Connection, client: sqlite3.Row, month: str,
           ratings: dict[str, measure.Rating]) -> list[Step]:
    """One main plan per problem, never twice, in the order to start them."""
    plans = {w["metric"]: w["plans"] for w in measure.where_to_grow(conn, client, month)}
    if is_weak(ratings.get("conversion")) or is_weak(ratings.get("sessions")):
        plans.pop("orders", None)       # orders = sessions x conversion: covered by its cause
    elif "orders" in plans:             # both fell a little: work on the one that fell more
        driver = min(("sessions", "conversion"), key=lambda m: ratings[m].change)
        plans["orders"] = [p for p in plans["orders"] if p["moves"] == driver]

    def urgency(metric: str) -> tuple:
        rating = ratings[metric]
        return (rating.low_confidence, metric in CONSEQUENCES, rating.level != "very weak",
                (CAUSES + CONSEQUENCES).index(metric))

    # An action this client has already adopted is running: proposing it again is no help.
    adopted = {r[0]: r[1] for r in conn.execute(
        "SELECT plan_template_id, title FROM actions WHERE client_id = ? AND decision = 'adopt'",
        (client["id"],))}
    running = {m: [adopted[p["id"]] for p in found if p["id"] in adopted]
               for m, found in plans.items()}
    plans = {m: [p for p in found if p["id"] not in adopted] for m, found in plans.items()}

    steps: list[Step] = []
    for metric in sorted(plans, key=urgency):
        ids = {p["id"] for p in plans[metric]}
        same = next((s for s in steps if s.plan and s.plan["id"] in ids), None)
        if same:
            same.ratings.append(ratings[metric])
            same.running += [t for t in running[metric] if t not in same.running]
            continue
        # A plan that can start an action comes first; then the quickest to prepare.
        best = min(plans[metric], default=None,
                   key=lambda p: (not p["featured"], p["setup_hours"] or math.inf, p["id"]))
        steps.append(Step(best, [ratings[metric]], running=running[metric]))
    return steps


def diagnosis(ratings: dict[str, measure.Rating]) -> list[str]:
    """What the pattern of ratings says, in plain sentences."""
    if not ratings:
        return []
    weak = {m for m, r in ratings.items() if is_weak(r)}
    out = []
    if "conversion" in weak and "sessions" in weak:
        out.append("Fewer people visit the store, and fewer of them buy.")
    elif "conversion" in weak:
        out.append("People still visit the store, but fewer of them buy: the problem is "
                   "conversion, not traffic.")
    elif "sessions" in weak:
        out.append("Fewer people visit the store; those who do buy about as often as before: "
                   "the problem is traffic, not conversion.")
    elif "orders" in weak:
        out.append("Orders fell because visits and conversion both slipped a little.")
    if "cpa" in weak and ratings["cpa"].note:       # the absolute rule, even if it improved
        out.append("Winning an order costs more than the order contributes before marketing.")
    elif weak & {"cac", "cpa"}:
        spend = (ratings["cpa"].current * ratings["orders"].current
                 - ratings["cpa"].baseline * ratings["orders"].baseline)
        before = ratings["cpa"].baseline * ratings["orders"].baseline
        if ratings["orders"].change < 0 and spend <= before * 0.10:
            out.append("Each sale costs more mainly because there are fewer sales: ad spend "
                       "did not grow much.")
        else:
            out.append("Each sale or new customer costs more in ads than before.")
    if "average_order_value" in weak:
        out.append("Customers spend less per order.")
    if "repeat_rate" in weak:
        out.append("Fewer customers come back to buy again.")
    if "new_customers" in weak and not weak & {"conversion", "sessions", "orders"}:
        out.append("The store wins fewer new customers.")
    if "margin_pct" in weak:
        out.append("Each euro sold leaves less profit.")
    if "refund_rate" in weak:
        out.append("More orders are being refunded.")
    return out or ["No rated metric is weak: there is no loss to win back this month."]


# --- for the client report -------------------------------------------------------

def channels(conn: sqlite3.Connection, client_id: int, month: str) -> list[dict]:
    """Visits and conversion by channel, against the average of the three earlier months."""
    def figures(channel: str, m: str) -> tuple[int, int]:
        key = (client_id, channel, *measure.month_range(m))
        visits = conn.execute(
            """SELECT COALESCE(SUM(sessions), 0) FROM sessions
               WHERE client_id = ? AND channel = ? AND date BETWEEN ? AND ?""", key).fetchone()[0]
        orders = conn.execute(
            """SELECT COUNT(*) FROM orders WHERE client_id = ? AND channel = ?
               AND substr(ordered_at, 1, 10) BETWEEN ? AND ?""", key).fetchone()[0]
        return visits, orders

    out = []
    for channel in measure.client_channels(conn, client_id):
        now, *before = (figures(channel, m) for m in
                        (month, *measure.previous_months(month, measure.BASELINE_MONTHS)))
        if not now[0] or not all(visits for visits, _ in before):
            continue                    # nothing to compare
        row = {"channel": channel, "sessions": now[0], "conversion": now[1] / now[0],
               "sessions_before": sum(v for v, _ in before) / len(before),
               "conversion_before": sum(n / v for v, n in before) / len(before)}
        for metric in ("sessions", "conversion"):
            base = row[f"{metric}_before"]
            row[f"{metric}_change"] = (row[metric] / base - 1) * 100 if base else None
        out.append(row)
    return out


def channel_reading(rows: list[dict], ratings: list[measure.Rating]) -> str | None:
    """Whether a fall in conversion, or else in visits, is spread or in one channel."""
    weak = {r.metric for r in ratings if is_weak(r)}
    metric = next((m for m in ("conversion", "sessions") if m in weak), None)
    if metric is None or len(rows) < 2:
        return None
    name = {"conversion": "Conversion", "sessions": "The number of visits"}[metric]
    limit = measure.LIMITS[metric][0]
    down = [r["channel"].replace("_", " ") for r in rows
            if r[f"{metric}_change"] is not None and r[f"{metric}_change"] < -limit]
    if len(down) == len(rows):
        return (f"{name} fell in every channel. That points to something shared by the whole "
                "store more than to one campaign.")
    if down:
        return f"{name} fell by more than {limit}% only in: {', '.join(down)}. Look there first."
    return f"{name} did not fall by more than {limit}% in any single channel: the fall is spread."


def trend(conn: sqlite3.Connection, client_id: int, month: str, n: int = 6) -> list[dict]:
    """The metrics of the last complete months. The repeat rate is left out: it looks
    back 90 days, so it is not a monthly figure."""
    first = measure._data_days(conn, client_id)[0]
    months = [m for m in [*reversed(measure.previous_months(month, n - 1)), month]
              if measure.month_range(m)[0] >= first]
    out = []
    for m in months:
        row = {"month": m, **measure.store_metrics(conn, client_id, m)}
        row["margin_pct"] = measure.known_cost_figures(conn, client_id, m)["margin_pct"]
        out.append(row)
    return out


def roadmap(steps: list[Step], prep_days: dict[int, int]) -> list[dict]:
    """Days from approval: one test at a time, each prepared while the previous one runs.
    Actions that should wait, or that the app cannot start yet, are left out."""
    out, free = [], 0
    for number, step in enumerate(steps, 1):
        if step.priority not in ("Start now", "Worth testing"):
            continue
        prep = prep_days[step.plan["id"]]
        start = max(free, prep)
        free = start + step.plan["default_window_days"]
        out.append({"number": number, "prepare": start - prep, "start": start, "end": free,
                    "result": free + step.plan["default_post_period_days"]})
    return out
