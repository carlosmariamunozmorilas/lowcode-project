"""Item 163: an action's costs by kind. Empty means "not known", 0 means "no cost"."""

import re
import sqlite3

import pytest
from conftest import CONSULTANT, LEAD_A, LUNA, add_action, build, login, post, ready_action

import db
import lifecycle
import measure
import roi

KINDS = ("tools", "ads", "suppliers", "other")
COSTS = [f"{phase}_{kind}_eur" for phase in ("setup", "pilot") for kind in KINDS]
HOURS = ["setup_hours", "operating_hours"]
ZEROS = dict.fromkeys(COSTS + HOURS, 0)


def cost_row(conn, action_id):
    return conn.execute("SELECT * FROM actions WHERE id = ?", (action_id,)).fetchone()


# The database ---------------------------------------------------------------------


def test_the_database_adds_up_the_four_kinds(conn):
    row = cost_row(conn, add_action(conn, setup_tools_eur=10, setup_ads_eur=20,
                                    setup_suppliers_eur=30, setup_other_eur=40,
                                    pilot_tools_eur=1, pilot_ads_eur=2,
                                    pilot_suppliers_eur=3, pilot_other_eur=4))
    assert (row["setup_cost_eur"], row["operating_cost_eur"]) == (100, 10)


@pytest.mark.parametrize("empty", COSTS)
def test_one_empty_cost_leaves_the_total_unknown_not_smaller(conn, empty):
    row = cost_row(conn, add_action(conn, **{**ZEROS, empty: None}))
    total = "setup_cost_eur" if empty.startswith("setup") else "operating_cost_eur"
    assert row[total] is None


@pytest.mark.parametrize("field", COSTS + HOURS)
def test_the_database_refuses_a_negative_cost(conn, field):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        add_action(conn, **{field: -1})


@pytest.mark.parametrize("field", ["setup_ads_eur", "pilot_ads_eur"])
def test_the_database_refuses_advertising_on_a_one_channel_action(conn, field):
    scope = {"comparison": "before_after", "scope_channel": "google_search"}
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        add_action(conn, **scope, **{field: 50})
    # left empty it is not missing: the channel's result already has it taken out
    row = cost_row(conn, add_action(conn, **scope, **{
        **ZEROS, "setup_ads_eur": None, "pilot_ads_eur": None, "pilot_other_eur": 7}))
    assert (row["setup_cost_eur"], row["operating_cost_eur"]) == (0, 7)


def test_007_moves_the_old_amounts_to_other_once(tmp_path, password_hash, monkeypatch):
    old = db.connect(str(tmp_path / "old.db"), must_exist=False)
    monkeypatch.setattr(db, "SCHEMA_FILES", db.SCHEMA_FILES[:5])  # 002 to 006
    build(old, password_hash)
    paid = {"setup_cost_eur": 300, "setup_hours": 16, "operating_cost_eur": 120,
            "operating_hours": 6}
    closed = add_action(old, status="closed", **paid)
    closed_free = add_action(old, status="closed")
    draft = add_action(old, status="assigned", **{**paid, "operating_cost_eur": 0,
                                                  "operating_hours": 0})
    old.commit()
    monkeypatch.undo()

    assert db.upgrade(old) == ["007_action_costs.sql"]
    row = cost_row(old, closed)
    assert {k: row[k] for k in paid} == paid  # the totals do not change
    assert (row["setup_other_eur"], row["pilot_other_eur"], row["setup_tools_eur"]) == (300, 120, 0)
    row = cost_row(old, closed_free)
    assert [row[k] for k in paid] == [0, 0, 0, 0]
    row = cost_row(old, draft)  # in a draft, an old 0 may have been an empty box
    assert [row[k] for k in paid] == [300, 16, None, None]
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []
    assert db.upgrade(old) == []
    old.close()


# The rules and the sums -----------------------------------------------------------


def test_an_unknown_cost_makes_the_investment_unknown_never_zero():
    for unknown in range(4):
        amounts = [300, 16, 120, 6]
        amounts[unknown] = None
        invested = roi.action_investment(*amounts, 35.0)
        assert invested is None
        assert roi.action_net_benefit(2000, invested) is None
        assert roi.action_roi(2000, invested) is None


@pytest.mark.parametrize("field", COSTS + HOURS)
def test_review_is_refused_while_a_cost_is_empty_and_names_it(client, app_conn, field):
    action = ready_action(app_conn, **{field: None})
    app_conn.commit()
    login(client, CONSULTANT)
    name = lifecycle.COSTS[field]
    assert name in client.get(f"/actions/{action}").get_data(as_text=True)
    refused = post(client, f"/actions/{action}/review", follow_redirects=True)
    assert f"{name} is empty" in refused.get_data(as_text=True)
    assert cost_row(app_conn, action)["status"] == "assigned"


def test_zero_means_no_cost_and_goes_to_review(client, app_conn):
    action = ready_action(app_conn)  # every cost and hour at 0
    app_conn.commit()
    login(client, CONSULTANT)
    post(client, f"/actions/{action}/review")
    assert cost_row(app_conn, action)["status"] == "in_review"


def test_a_one_channel_action_needs_no_advertising_to_enter_review(client, app_conn):
    action = ready_action(app_conn, comparison="before_after", scope_channel="google_search",
                          setup_ads_eur=None, pilot_ads_eur=None)
    app_conn.commit()
    login(client, CONSULTANT)
    post(client, f"/actions/{action}/review")
    assert cost_row(app_conn, action)["status"] == "in_review"


def test_setup_payback_is_unknown_when_a_setup_cost_is_unknown(conn):
    client = conn.execute("SELECT * FROM clients WHERE id = ?", (LUNA,)).fetchone()
    for costs in (ZEROS | {"setup_other_eur": 100}, ZEROS | {"setup_tools_eur": None}):
        conn.execute(
            """INSERT INTO components (client_id, origin_action_id, name, discipline,
                   lifecycle_stage, benefit_type, started_on)
               VALUES (?, ?, 'C', 'ecommerce', 'conversion', 'enabler', '2026-06-01')""",
            (LUNA, add_action(conn, **costs)))
    payback = measure.setup_payback_for(conn, client, "2026-06")
    assert payback["setup_eur"] is None and payback["share"] is None
