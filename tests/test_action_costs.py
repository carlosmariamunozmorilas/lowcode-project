"""Item 163: an action's costs by kind. Empty means "not known", 0 means "no cost"."""

import re
import sqlite3

import pytest
from conftest import CONSULTANT, LEAD_A, LUNA, add_action, build, login, post, ready_action

import db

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
