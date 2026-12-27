"""The client portfolio, each client's growth-system dashboard, and the plans."""

import json
from datetime import date
from pathlib import Path

from flask import Blueprint, g, redirect, render_template, request, url_for

import action_plan
import lifecycle
import measure
import roi
from auth import assigned_client_ids, get_client, login_required, today
from db import get_db

bp = Blueprint("clients", __name__)

REPORT_TEXTS = Path(__file__).resolve().parent.parent / "data" / "report_texts.json"
SEASON_NOTE = {
    "11": "November includes Black Friday. Offers, visits and advertising prices are not typical, "
          "so check the month's promotions before deciding.",
    **dict.fromkeys(("12", "01", "02"), "The comparison months include November and Black Friday, "
                    "so part of the change may be seasonal.")}
STATUS_TEXT = {"submitted": "Proposed", "assigned": "Assigned", "in_review": "In review",
               "approved": "Approved"}
DECISION_TEXT = {"adopt": "Adopted", "revise": "Tested: to revise", "reject": "Tested: rejected",
                 "inconclusive": "Tested: inconclusive"}


def latest_month(client_id: int) -> str | None:
    row = (
        get_db()
        .execute(
            "SELECT MAX(substr(ordered_at, 1, 7)) FROM orders WHERE client_id = ?", (client_id,)
        )
        .fetchone()
    )
    return row[0]


def chosen_month(client_id: int) -> str | None:
    months = available_months(client_id)
    wanted = request.args.get("month")
    return wanted if wanted in months else (months[-1] if months else None)


def available_months(client_id: int) -> list[str]:
    return [
        r[0]
        for r in get_db().execute(
            """SELECT DISTINCT substr(ordered_at, 1, 7) FROM orders WHERE client_id = ?
           ORDER BY 1""",
            (client_id,),
        )
    ]


def refresh_review_due(client_id: int) -> None:
    """A pilot-estimate component is due for re-testing six months after it started."""
    conn = get_db()
    for c in conn.execute(
        "SELECT * FROM components WHERE client_id = ? AND status = 'running'", (client_id,)
    ):
        if lifecycle.component_review_due(c["measurement"], c["started_on"], today()):
            conn.execute("UPDATE components SET status = 'review_due' WHERE id = ?", (c["id"],))
    conn.commit()


@bp.route("/")
@login_required
def portfolio():
    conn = get_db()
    if "admin" in g.roles:
        rows = conn.execute("SELECT * FROM clients WHERE is_active = 1 ORDER BY name").fetchall()
    else:
        ids = assigned_client_ids()
        rows = [
            c
            for c in conn.execute("SELECT * FROM clients WHERE is_active = 1 ORDER BY name")
            if c["id"] in ids
        ]
    cards = []
    for c in rows:
        month = latest_month(c["id"])
        system = measure.system_month(conn, c, month) if month else None
        cards.append({"client": c, "month": month, "system": system})
    return render_template("portfolio.html", cards=cards)


@bp.route("/clients/<int:client_id>")
@login_required
def dashboard(client_id):
    client = get_client(client_id)
    conn = get_db()
    refresh_review_due(client_id)
    month = chosen_month(client_id)
    if month is None:
        return render_template("dashboard.html", client=client, month=None)
    pnl = measure.growth_pnl(conn, client_id, month)
    current = measure.store_metrics(conn, client_id, month)
    baseline = measure.baseline_metrics(conn, client_id, month)
    system = measure.system_month(conn, client, month)
    history = [
        {"month": m, "system": measure.system_month(conn, client, m)}
        for m in available_months(client_id)
    ]
    rate = client["hourly_rate_eur"]
    component_rows = measure.latest_component_months(conn, client_id, month)
    by_component = {r["component_id"]: r for r in component_rows}
    components = []
    for c in conn.execute(
        "SELECT * FROM components WHERE client_id = ? ORDER BY started_on", (client_id,)
    ):
        row = by_component.get(c["id"])
        cost = (
            roi.component_month_cost(row["operating_cost_eur"], row["operating_hours"], rate)
            if row
            else None
        )
        benefit = row["measured_benefit_eur"] if row else None
        components.append(
            {
                "c": c,
                "row": row,
                "cost": cost,
                "benefit": benefit,
                "roi": roi.continuation_roi(benefit, cost) if row else None,
            }
        )
    pilots = conn.execute(
        """SELECT * FROM actions WHERE client_id = ? AND status IN
           ('submitted', 'assigned', 'in_review', 'approved') ORDER BY created_at DESC""",
        (client_id,),
    ).fetchall()
    return render_template(
        "dashboard.html",
        client=client,
        month=month,
        months=available_months(client_id),
        pnl=pnl,
        delivery=measure.ad_delivery(conn, client_id, *measure.month_range(month)),
        system=system,
        history=history,
        payback=measure.setup_payback_for(conn, client, month),
        guardrails=measure.guardrails(current, baseline),
        ratings=measure.ratings(conn, client_id, month),
        not_rated=measure.why_not_rated(conn, client_id, month),
        limits=measure.LIMITS, point_metrics=measure.POINT_TOLERANCE,
        sector_conversion=measure.SECTOR_CONVERSION.get(client["sector"]),
        grow=measure.where_to_grow(conn, client, month),
        components=components,
        pilots=pilots,
    )


@bp.route("/clients/<int:client_id>/action-plan")
@login_required
def plan(client_id):
    """The diagnosis, the ten ratings, what to do first and what it could be worth."""
    client = get_client(client_id)
    conn = get_db()
    months = available_months(client_id)
    month = request.args.get("month")
    if month not in months:         # the latest month that can be rated, or just the latest
        rated = [m for m in months if not measure.why_not_rated(conn, client_id, m)]
        month = (rated or months or [None])[-1]
    if month is None:
        return render_template("action_plan.html", client=client, month=None)
    return render_template(
        "action_plan.html", client=client, month=month, months=months,
        not_rated=measure.why_not_rated(conn, client_id, month),
        scenarios=action_plan.SCENARIOS, conservative=action_plan.CONSERVATIVE,
        point_metrics=measure.POINT_TOLERANCE, can_write=client_id in assigned_client_ids(),
        ads=[c for c in measure.channel_metrics(conn, client_id, month) if c["spend"]],
        **action_plan.build(conn, client, month))


@bp.route("/clients/<int:client_id>/action-plan/report")
@login_required
def client_report(client_id):
    """The same plan as a document for the client, saved as PDF from the browser."""
    client = get_client(client_id, write=True)
    conn = get_db()
    month = request.args.get("month")
    if (month not in available_months(client_id)
            or measure.why_not_rated(conn, client_id, month)):
        return redirect(url_for("clients.plan", client_id=client_id, month=month))
    texts = json.loads(REPORT_TEXTS.read_text(encoding="utf-8"))
    plan = action_plan.build(conn, client, month)
    rows = action_plan.channels(conn, client_id, month)
    statuses = {r["plan_template_id"]: STATUS_TEXT.get(r["status"]) or DECISION_TEXT[r["decision"]]
                for r in conn.execute(
        """SELECT plan_template_id, status, decision FROM actions
           WHERE client_id = ? AND plan_template_id IS NOT NULL
             AND status NOT IN ('rejected', 'cancelled') ORDER BY id""", (client_id,))}
    return render_template(
        "client_report.html", client=client, month=month, texts=texts, statuses=statuses,
        month_text=f"{date.fromisoformat(month + '-01'):%B %Y}",
        date_text=f"{today().day} {today():%B %Y}",
        reference=f"GAP-{client_id:03d}-{month}-{today():%Y%m%d}",
        season=SEASON_NOTE.get(month[5:]), horizon=action_plan.HORIZON_MONTHS,
        scenarios=action_plan.SCENARIOS, conservative=action_plan.CONSERVATIVE,
        point_metrics=measure.POINT_TOLERANCE,
        channels=rows, reading=action_plan.channel_reading(rows, plan["ratings"]),
        trend=action_plan.trend(conn, client_id, month),
        roadmap=action_plan.roadmap(
            plan["steps"], {int(i): p["prep_days"] for i, p in texts["plans"].items()}),
        **plan)


@bp.route("/clients/<int:client_id>/details")
@login_required
def details(client_id):
    client = get_client(client_id)
    conn = get_db()
    month = chosen_month(client_id)
    if month is None:
        return render_template("details.html", client=client, month=None)
    current = measure.store_metrics(conn, client_id, month)
    baseline = measure.baseline_metrics(conn, client_id, month)
    return render_template(
        "details.html",
        client=client,
        month=month,
        months=available_months(client_id),
        current=current,
        baseline=baseline,
        channels=measure.channel_metrics(conn, client_id, month),
        quality=measure.quality_metrics(conn, client_id, month),
        stages=measure.stage_summary(conn, client, month),
    )


def plans_for(client) -> list:
    """All the plans, those that suit this client first (`suits`)."""
    return get_db().execute(
        """
        SELECT p.*,
          (SELECT GROUP_CONCAT(value, ', ') FROM plan_template_tags t
            WHERE t.plan_template_id = p.id AND t.kind = 'moves') AS moves,
          (NOT EXISTS (SELECT 1 FROM plan_template_tags b WHERE b.plan_template_id = p.id
                       AND b.kind = 'business_model')
           OR EXISTS (SELECT 1 FROM plan_template_tags b WHERE b.plan_template_id = p.id
                      AND b.kind = 'business_model' AND b.value = :model))
          AND (NOT EXISTS (SELECT 1 FROM plan_template_tags f WHERE f.plan_template_id = p.id
                           AND f.kind = 'purchase_frequency')
               OR EXISTS (SELECT 1 FROM plan_template_tags f WHERE f.plan_template_id = p.id
                          AND f.kind = 'purchase_frequency' AND f.value = :frequency)) AS suits
        FROM plan_templates p
        ORDER BY suits DESC, featured DESC, data_fit = 'no', id
        """,
        {"model": client["business_model"], "frequency": client["purchase_frequency"]},
    ).fetchall()


@bp.route("/clients/<int:client_id>/plans")
@login_required
def plans(client_id):
    client = get_client(client_id)
    return render_template("plans.html", client=client, plans=plans_for(client))


@bp.route("/plans")
@login_required
def library():
    """Every plan, and the stores of the signed-in person where each can start."""
    conn = get_db()
    ids = assigned_client_ids()
    stores = {}
    for c in conn.execute("SELECT * FROM clients WHERE is_active = 1 ORDER BY name").fetchall():
        if c["id"] in ids:
            for p in plans_for(c):
                if p["featured"] and p["suits"]:
                    stores.setdefault(p["id"], []).append(c)
    rows = conn.execute("SELECT * FROM plan_templates ORDER BY id").fetchall()
    return render_template("plan_library.html", plans=rows, stores=stores)


@bp.route("/help")
@login_required
def help_page():
    """How an action works and a glossary; the limits come from the code that applies them."""
    return render_template(
        "help.html",
        margin_points=measure.MARGIN_TOLERANCE_POINTS,
        refund_points=measure.REFUND_TOLERANCE_POINTS,
        review_months=lifecycle.COMPONENT_REVIEW_AFTER_MONTHS,
    )
