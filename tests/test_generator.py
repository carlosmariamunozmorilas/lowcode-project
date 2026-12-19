"""The fictional-data generator: spec v2 §11 test 22, and that its history obeys the app's rules."""

import importlib.util
from pathlib import Path

import pytest

import db
import lifecycle
import measure
import roi

ROOT = Path(__file__).resolve().parent.parent
SHOP_TABLES = ("orders", "refunds", "sessions", "ad_spend", "assignments")


def load_generator():
    spec = importlib.util.spec_from_file_location(
        "generate_shop_data", ROOT / "scripts" / "generate_shop_data.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    generator = load_generator()
    paths = []
    for name in ("one.db", "two.db"):
        path = tmp_path_factory.mktemp("gen") / name
        conn = db.connect(str(path), must_exist=False)
        db.create_schema(conn)
        with db.transaction(conn):
            generator.generate(conn)
        conn.close()
        paths.append(path)
    connections = [db.connect(str(p)) for p in paths]
    yield connections
    for c in connections:
        c.close()


def test_22_same_seed_same_data(demo):
    one, two = demo
    for table in SHOP_TABLES:
        # Item 37: table names from SHOP_TABLES, written in the tests; no input.
        rows_one = one.execute(
            f"SELECT * FROM {table} ORDER BY id"  # noqa: S608  # nosec B608
            if table != "assignments"
            else "SELECT * FROM assignments ORDER BY action_id, customer_ref"
        ).fetchall()
        rows_two = two.execute(
            f"SELECT * FROM {table} ORDER BY id"  # noqa: S608  # nosec B608
            if table != "assignments"
            else "SELECT * FROM assignments ORDER BY action_id, customer_ref"
        ).fetchall()
        assert [tuple(r) for r in rows_one] == [tuple(r) for r in rows_two], table
        assert rows_one, table


def test_every_client_is_fictional(demo):
    conn = demo[0]
    assert conn.execute("SELECT COUNT(*) FROM clients WHERE is_fictional = 0").fetchone()[0] == 0


def test_seeded_history_obeys_the_closing_rules(demo):
    """The demo must not break the app's own rules: every closed action could have
    been closed through lifecycle.check_close with the figures the app measures."""
    conn = demo[0]
    for row in conn.execute("""SELECT a.*, c.hourly_rate_eur FROM actions a
                               JOIN clients c ON c.id = a.client_id WHERE a.status = 'closed'"""):
        invested = roi.action_investment(
            row["setup_cost_eur"],
            row["setup_hours"],
            row["operating_cost_eur"],
            row["operating_hours"],
            row["hourly_rate_eur"],
        )
        breached = any(
            g.breached
            for g in measure.window_guardrail_breach(
                conn, row["client_id"], row["window_start"], row["window_end"]
            )
        )
        closed_on = conn.execute(
            """SELECT substr(created_at, 1, 10) FROM action_history
               WHERE action_id = ? AND to_status = 'closed'""",
            (row["id"],),
        ).fetchone()[0]
        names = lifecycle.Action.__dataclass_fields__
        action = lifecycle.Action(**{k: row[k] for k in names if k in row.keys()})
        ctx = lifecycle.Context(
            today=__import__("datetime").date.fromisoformat(closed_on),
            net_benefit_eur=row["measured_benefit_eur"] - invested,
            guardrail_breached=breached,
        )
        lifecycle.check_close(action, ctx)


def test_130_demo_ad_spend_carries_delivery_figures_by_the_catalogue_rule(demo):
    """E2 in docs/metric-templates.md: clicks = the channel's paid sessions x 1.15."""
    conn = demo[0]
    rows = conn.execute(
        """SELECT a.*, s.sessions FROM ad_spend a JOIN sessions s
           ON s.client_id = a.client_id AND s.date = a.date AND s.channel = a.channel"""
    ).fetchall()
    assert len(rows) == conn.execute("SELECT COUNT(*) FROM ad_spend").fetchone()[0]
    for r in rows:
        assert r["clicks"] == round(r["sessions"] * 1.15)
        assert r["impressions"] >= r["clicks"]
        assert r["platform_purchases"] is not None and r["platform_revenue_eur"] is not None


def test_50_returning_orders_go_to_recent_customers_and_the_repeat_rate_holds(demo):
    """Spec v2 §9: nobody returns more than 90 days after their first order,
    and October's repeat rate is close to July's."""
    conn = demo[0]
    late = conn.execute(
        """SELECT COUNT(*) FROM orders o JOIN orders f ON f.client_id = o.client_id
               AND f.customer_ref = o.customer_ref AND f.is_new_customer = 1
           WHERE o.is_new_customer = 0
             AND julianday(substr(o.ordered_at, 1, 10)) - julianday(substr(f.ordered_at, 1, 10))
                 NOT BETWEEN 0 AND 90""").fetchone()[0]
    assert late == 0
    rates = {(c, m): measure.store_metrics(conn, c, m)["repeat_rate"]
             for c in (1, 2) for m in ("2026-07", "2026-10")}
    for client in (1, 2):
        assert rates[client, "2026-10"] == pytest.approx(rates[client, "2026-07"], rel=0.2)


def test_50b_the_past_tests_keep_the_results_they_had_before_the_spread(demo):
    benefits = {r["id"]: round(r["measured_benefit_eur"], 2) for r in demo[0].execute(
        "SELECT id, measured_benefit_eur FROM actions WHERE status = 'closed'")}
    assert benefits == {1: 2702.33, 2: -2478.86, 3: 1950.0, 4: 416.21, 5: 1212.39}
