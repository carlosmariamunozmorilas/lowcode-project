"""The action plan, its estimate, and loading a store's data from files."""

import io
import sys
from datetime import date
from pathlib import Path

import pytest
from conftest import CONSULTANT, LEAD_A, LUNA, OTHER, add_order, login, post

import action_plan
import measure
import shop_import

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

ORDERS = ",".join(shop_import.ORDER_COLUMNS) + "\n"
DAILY = ",".join(shop_import.DAILY_COLUMNS) + "\n"


def _rating(metric, current, baseline, level):
    return measure.Rating(metric, current, baseline,
                          change=(current - baseline) / baseline * 100, level=level)


def _client(conn, client_id=LUNA):
    return conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()


def _drop(conn):
    """Three months of 20 orders with 400 visits a day, then 10 orders: conversion halves."""
    for month, n in (("2026-07", 20), ("2026-08", 20), ("2026-09", 20), ("2026-10", 10)):
        for day in range(1, n + 1):
            add_order(conn, f"{month}-{day:02d}", f"{month}-{day}")
        for day in range(1, measure.days_between(*measure.month_range(month)) + 1):
            conn.execute("INSERT INTO sessions (client_id, date, channel, sessions) "
                         "VALUES (?, ?, 'organic', 400)", (LUNA, f"{month}-{day:02d}"))
    conn.commit()


# --- 52 the plan ---------------------------------------------------------------

def test_52_the_plan_starts_with_the_cause_and_never_repeats_a_plan(conn):
    _drop(conn)
    plan = action_plan.build(conn, _client(conn), "2026-10")
    assert "conversion, not traffic" in plan["diagnosis"][0]
    assert plan["steps"][0].ratings[0].metric == "conversion"
    assert plan["steps"][0].plan["featured"]
    covered = [r.metric for s in plan["steps"] for r in s.ratings]
    assert "orders" not in covered                  # covered by its cause
    ids = [s.plan["id"] for s in plan["steps"]]
    assert len(ids) == len(set(ids))


def test_52b_no_weak_metric_gives_no_steps(conn):
    for month in ("2026-07", "2026-08", "2026-09", "2026-10"):
        for day in range(1, 21):
            add_order(conn, f"{month}-{day:02d}", f"{month}-{day}")
    add_order(conn, "2026-10-31", "last")
    conn.commit()
    plan = action_plan.build(conn, _client(conn), "2026-10")
    assert len(plan["ratings"]) == 10
    assert plan["steps"] == [] and plan["total"] == 0


# --- 53 the estimate -----------------------------------------------------------

def test_53_the_estimate_is_the_lost_orders_at_what_an_order_leaves(conn):
    _drop(conn)
    ratings = {r.metric: r for r in measure.ratings(conn, LUNA, "2026-10")}
    per_order = action_plan.order_value(conn, LUNA, "2026-10")
    value = action_plan.monthly_values(conn, LUNA, "2026-10", ratings)["conversion"]
    before = (20 / 12400 + 20 / 12400 + 20 / 12000) / 3     # conversion, July to September
    assert value == pytest.approx((before - 10 / 12400) * 12400 * per_order)


def test_53b_the_same_lost_orders_are_counted_once():
    values = {"orders": 900, "conversion": 1000, "new_customers": 600, "cac": 300,
              "average_order_value": 50, "margin_pct": 70, "refund_rate": 40}
    assert action_plan.total(values) == 1000 + 50 + 70


def test_53c_the_conservative_scenario_fills_in_the_prediction(client, app_conn):
    _drop(app_conn)
    plan = action_plan.build(app_conn, _client(app_conn), "2026-10")
    step = plan["steps"][0]
    assert step.expected_in_test == pytest.approx(
        step.monthly * 0.25 * step.plan["default_window_days"] / 30)
    login(client, CONSULTANT)
    page = client.get("/clients/1/action-plan?month=2026-10").data.decode()
    assert step.plan["title"] in page and "conservative" in page and "not a promise" in page
    form = client.get(f"/clients/1/actions/new?plan={step.plan['id']}&month=2026-10")
    assert f'value="{round(step.expected_in_test, 2)}"' in form.data.decode()


def test_53d_an_order_that_leaves_nothing_has_no_estimate(conn):
    _drop(conn)
    conn.execute("UPDATE orders SET product_cost_eur = net_revenue_eur")
    conn.commit()
    assert action_plan.order_value(conn, LUNA, "2026-10") is None
    assert action_plan.build(conn, _client(conn), "2026-10")["steps"]   # the plan is still there


def test_54_the_plan_page_without_data_and_for_another_team(client):
    login(client, CONSULTANT)
    assert "No shop data yet" in client.get("/clients/1/action-plan").data.decode()
    assert client.get("/clients/999/action-plan").status_code == 404


# --- 55 loading files ----------------------------------------------------------

def _order(number="1", day="2026-06-01", customer="C-1", new="yes", revenue="80", cost="36",
           refund=",,"):
    return f"{number},{day},{customer},{new},meta,{revenue},0,{cost},5,1.37,{refund}\n"


def _load(client, orders, daily, step="load", client_id=LUNA):
    return post(client, f"/clients/{client_id}/import", {
        "step": step, "orders": (io.BytesIO(orders.encode()), "orders.csv"),
        "daily": (io.BytesIO(daily.encode()), "daily.csv")})


def test_55_the_templates_on_screen_load_as_they_are(conn):
    static = Path(__file__).resolve().parent.parent / "static"
    result = shop_import.write(conn, LUNA, (static / "orders-template.csv").read_bytes(),
                               (static / "daily-template.csv").read_bytes(), date(2026, 11, 2))
    assert result["orders"] == 2 and result["refunds"] == 1


def test_55b_check_only_writes_nothing_and_load_does(client, app_conn):
    login(client, CONSULTANT)
    files = ORDERS + _order(), DAILY + "2026-06-01,meta,640,75.5\n"
    assert "nothing is loaded yet" in _load(client, *files, step="check").data.decode()
    assert app_conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0
    assert _load(client, *files).status_code == 302
    assert app_conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 1
    assert _load(client, *files).status_code == 400         # the same days twice


@pytest.mark.parametrize("line, reason", [
    (_order(customer="ana@example.com"), "never an email"),
    (_order(revenue="-5"), "net_revenue must be a number"),
    (_order(revenue="nan"), "net_revenue must be a number"),
    (_order(revenue=""), "net_revenue is empty"),
    (_order(day="June 1"), "date must look like"),
    (_order(new="maybe"), "yes or no"),
    (_order(refund="2026-05-01,80,0"), "before the order"),
    (_order() + _order(), "is repeated"),
    (_order(day="2026-06-02"), "no row for that day"),
])
def test_55c_a_bad_line_is_explained_and_nothing_is_loaded(client, app_conn, line, reason):
    login(client, CONSULTANT)
    r = _load(client, ORDERS + _order("0") + line, DAILY + "2026-06-01,meta,640,75.5\n")
    assert r.status_code == 400 and reason in r.data.decode()
    assert app_conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0


def test_55d_a_missing_day_a_missing_column_and_a_file_that_is_not_csv(client):
    login(client, CONSULTANT)
    gap = DAILY + "2026-06-01,meta,1,0\n2026-06-03,meta,1,0\n"
    assert "no row for 2026-06-02" in _load(client, ORDERS + _order(), gap).data.decode()
    assert "missing column" in _load(client, "a,b\n1,2\n", gap).data.decode()
    assert _load(client, "\x00\x01\x02", "\x00").status_code == 400


def test_55e_an_empty_cost_stays_missing(conn):
    shop_import.write(conn, LUNA, (ORDERS + _order(cost="")).encode(),
                      (DAILY + "2026-06-01,meta,640,75.5\n").encode(), date(2026, 11, 2))
    assert conn.execute("SELECT product_cost_eur FROM orders").fetchone()[0] is None


def test_55f_files_from_a_spanish_excel(conn):
    orders = (ORDERS + "1,01/06/2026,C-1,sí,Meta Ads,1.234|50,0,36|10,5,1|37,,,\n")
    daily = DAILY + "01/06/2026,Meta Ads,640,75|5\n"
    raw = [t.replace(",", ";").replace("|", ",").encode("cp1252") for t in (orders, daily)]
    shop_import.write(conn, LUNA, *raw, date(2026, 11, 2))
    row = conn.execute("SELECT net_revenue_eur, is_new_customer, channel FROM orders").fetchone()
    assert tuple(row) == (1234.5, 1, "meta_ads")


def test_55g_two_stores_may_use_the_same_order_number(conn):
    for client_id in (LUNA, OTHER):
        shop_import.write(conn, client_id, (ORDERS + _order()).encode(),
                          (DAILY + "2026-06-01,meta,640,75.5\n").encode(), date(2026, 11, 2))
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 2


def test_55h_only_the_assigned_team_loads_data(client):
    login(client, CONSULTANT)
    assert _load(client, ORDERS + _order(), DAILY, client_id=OTHER).status_code in (403, 404)


def test_55i_a_new_client_gets_its_team(client, app_conn):
    login(client, 1)
    post(client, "/admin/clients", dict(name="New store", sector="Shoes", products="Shoes",
         audience="Adults", main_channels="meta", purchase_frequency="occasional",
         business_model="b2c", avg_order_value_eur="80", contribution_margin="0.4",
         monthly_budget_eur="1000", roi_target="0.2", hourly_rate_eur="35", team=str(LEAD_A)))
    new = app_conn.execute("SELECT id FROM clients WHERE name = 'New store'").fetchone()[0]
    login(client, LEAD_A)
    assert client.get(f"/clients/{new}/import").status_code == 200


def test_56_every_example_store_shows_the_story_it_was_given(conn):
    """Four very different stores: the app finds the problem that is in the files."""
    import csv

    from example_stores import EXAMPLES, build
    expected = {"shoes": ("conversion", 10), "coffee": ("sessions", 8),
                "bicycles": ("cac", 10), "toys": (None, 10)}
    for seed, example in enumerate(EXAMPLES, 7):
        files = []
        for columns, rows in zip((shop_import.ORDER_COLUMNS, shop_import.DAILY_COLUMNS),
                                 build(example, seed), strict=True):
            out = io.StringIO()
            csv.writer(out).writerows([columns, *rows])
            files.append(out.getvalue().encode())
        s = example.store
        client_id = conn.execute(
            """INSERT INTO clients (name, sector, products, audience, main_channels,
                   avg_order_value_eur, contribution_margin, purchase_frequency,
                   monthly_budget_eur, roi_target, business_model)
               VALUES (?, 'x', 'x', 'x', 'x', ?, ?, ?, ?, 0.2, ?)""",
            (s.name, s.aov, s.margin, s.frequency, s.budget, s.business_model)).lastrowid
        shop_import.write(conn, client_id, *files, date(2026, 12, 18))
        plan = action_plan.build(conn, _client(conn, client_id), "2026-11")
        first, rated = expected[example.file]
        assert sum(r.level is not None for r in plan["ratings"]) == rated, example.file
        assert (plan["steps"][0].ratings[0].metric if plan["steps"] else None) == first
        assert bool(plan["total"]) == bool(first)


# --- 57 the client report ------------------------------------------------------

REPORT = "/clients/1/action-plan/report?month=2026-10"


def _step(monthly, cost, level="very weak", low=False):
    plan = {"id": 65, "default_window_days": 90, "default_hurdle_eur": 500, "setup_hours": 80,
            "default_post_period_days": 44}
    rating = measure.Rating("conversion", 0.01, 0.02, -50, level, low_confidence=low)
    return action_plan.Step(plan, [rating], cost, monthly)


def test_57_the_parts_of_the_loss_add_up_to_the_total():
    values = {"orders": 7274, "conversion": 7061, "refund_rate": 864, "margin_pct": 0}
    parts = action_plan.breakdown(values)
    assert parts == {"Orders missed": 7274, "More refunds": 864}
    assert sum(parts.values()) == action_plan.total(values)


@pytest.mark.parametrize("monthly, cost, low, expected", [
    (4400, 2800, False, "Start now"),           # 4,400 x 25% x 3 months - 2,800 = 500
    (4399, 2800, False, "Worth testing"),       # just below in the test, above in six months
    (4400, 2800, True, "Worth testing"),        # thin data never starts at once
    (2200, 2800, False, "Worth testing"),       # 2,200 x 25% x 6 - 2,800 = 500
    (2199, 2800, False, "Wait"),
    (None, 2800, False, "Not sized"),
])
def test_57b_when_to_start_follows_the_net_benefit(monthly, cost, low, expected):
    assert _step(monthly, cost, low=low).priority == expected


def test_57c_the_roadmap_runs_one_test_at_a_time_and_leaves_out_what_waits():
    steps = [_step(9000, 2800), _step(100, 2800), _step(9000, 2800)]
    first, second = action_plan.roadmap(steps, {65: 35})
    assert (first["start"], first["end"], first["result"]) == (35, 125, 169)
    assert (second["number"], second["prepare"], second["start"]) == (3, 90, 125)


def test_57d_the_channels_say_where_conversion_fell(conn):
    _drop(conn)
    conn.execute("UPDATE orders SET channel = 'organic'")
    rows = action_plan.channels(conn, LUNA, "2026-10")
    assert [r["channel"] for r in rows] == ["organic"]
    assert rows[0]["conversion"] == pytest.approx(10 / 12400)
    weak = [_rating("conversion", 0.01, 0.02, "very weak")]
    down, same = ({"channel": c, "conversion_change": x} for c, x in (("meta", -30), ("email", 1)))
    assert "every channel" in action_plan.channel_reading([down, down], weak)
    assert "only in: meta" in action_plan.channel_reading([down, same], weak)
    assert action_plan.channel_reading([down, same], []) is None


def test_57e_the_report_shows_the_same_plan_as_the_screen(client, app_conn):
    _drop(app_conn)
    plan = action_plan.build(app_conn, _client(app_conn), "2026-10")
    login(client, CONSULTANT)
    page = client.get(REPORT).data.decode()
    assert "Fictional store and data" in page and "Not applicable: no ad spend" in page
    assert f"€{plan['total']:,.0f}" in page and plan["steps"][0].priority in page
    assert "Executive summary" in page and "Possible causes, still to be confirmed" in page
    assert "action-plan/report" in client.get("/clients/1/action-plan?month=2026-10").data.decode()


def test_57f_only_the_assigned_team_opens_it(client, app_conn):
    _drop(app_conn)
    assert client.get(REPORT).status_code == 302                # not signed in
    login(client, 1)                                            # admin, not in the team
    assert client.get(REPORT).status_code == 404
    login(client, CONSULTANT)
    assert client.get(f"/clients/{OTHER}/action-plan/report").status_code == 404
    unrated = client.get("/clients/1/action-plan/report?month=2026-07")
    assert unrated.status_code == 302 and "/action-plan" in unrated.location


def test_57g_a_store_with_nothing_weak_gets_no_actions(client, app_conn):
    for month in ("2026-07", "2026-08", "2026-09", "2026-10"):
        for day in range(1, 21):
            add_order(app_conn, f"{month}-{day:02d}", f"{month}-{day}")
    add_order(app_conn, "2026-10-31", "last")
    app_conn.commit()
    login(client, CONSULTANT)
    page = client.get(REPORT).data.decode()
    assert "proposes no corrective actions" in page and "Prioritised action plan" not in page


def test_57h_an_adopted_action_is_not_proposed_again(conn):
    _drop(conn)
    first = action_plan.build(conn, _client(conn), "2026-10")["steps"][0].plan
    conn.execute(
        """INSERT INTO actions (client_id, plan_template_id, discipline, title, benefit_type,
               requester_id, status, decision)
           VALUES (?, ?, ?, 'Already here', 'contribution', ?, 'closed', 'adopt')""",
        (LUNA, first["id"], first["discipline"], CONSULTANT))
    steps = action_plan.build(conn, _client(conn), "2026-10")["steps"]
    assert first["id"] not in [s.plan["id"] for s in steps if s.plan]
    assert steps[0].running == ["Already here"]


def test_57i_every_plan_that_can_start_has_its_report_text(conn):
    import json

    from routes.clients import REPORT_TEXTS
    texts = json.loads(REPORT_TEXTS.read_text(encoding="utf-8"))
    ready = {str(r[0]) for r in conn.execute("SELECT id FROM plan_templates WHERE featured = 1")}
    assert set(texts["plans"]) == ready and set(texts["metrics"]) == set(measure.LIMITS)
    assert len({tuple(sorted(p)) for p in texts["plans"].values()}) == 1


def test_57j_a_client_name_cannot_break_out_of_the_page_style(client, app_conn):
    _drop(app_conn)
    app_conn.execute("UPDATE clients SET name = ? WHERE id = 1", ('A"}</style><b>x',))
    app_conn.commit()
    login(client, CONSULTANT)
    page = client.get(REPORT).data.decode()
    assert page.count("</style>") == 1 and "<b>x" not in page
