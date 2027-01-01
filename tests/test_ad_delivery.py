"""E2 — ad delivery (to-do item 130): impressions, clicks and what the ad platform
claims, per channel and day, and the four figures the app derives from them.

CPC, CPM and CTR describe the ad platform's delivery. The over-count is what the
platform claims as purchases divided by the store's own orders from that
channel: it shows why platform-reported revenue never counts as a result.
"""

import json
import sqlite3
import sys
from datetime import date
from pathlib import Path

import pytest
from conftest import LEAD_A, LUNA, add_order, login, signed
from test_api import batch, count
from test_api_bad_input import send

import db
import measure

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import export_shop_feed  # noqa: E402

DELIVERY = ("impressions", "clicks", "platform_purchases", "platform_revenue_eur")


def _spend(conn, day, channel="meta", spend=50.0, **delivery):
    columns = ["client_id", "date", "channel", "spend_eur", *delivery]
    marks = ", ".join("?" for _ in columns)
    # Column names come from the calls in this file; values go in through ? placeholders.
    conn.execute(
        f"INSERT INTO ad_spend ({', '.join(columns)}) VALUES ({marks})",  # noqa: S608  # nosec B608
        (LUNA, day, channel, spend, *delivery.values()),
    )


# --- the database ------------------------------------------------------------------


@pytest.mark.parametrize("column", DELIVERY)
def test_130_a_negative_delivery_figure_is_rejected(conn, column):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        _spend(conn, "2026-10-01", **{column: -1})


def test_130_delivery_figures_may_be_missing(conn):
    _spend(conn, "2026-10-01")
    row = conn.execute("SELECT * FROM ad_spend").fetchone()
    assert all(row[c] is None for c in DELIVERY)


def test_005_upgrades_an_older_database_once(tmp_path, password_hash, monkeypatch):
    from conftest import build

    old = db.connect(str(tmp_path / "old.db"), must_exist=False)
    monkeypatch.setattr(db, "SCHEMA_FILES", db.SCHEMA_FILES[:3])  # 002 to 004
    build(old, password_hash)
    old.execute(
        "INSERT INTO ad_spend (client_id, date, channel, spend_eur) "
        "VALUES (?, '2026-10-01', 'meta', 20)",
        (LUNA,),
    )
    old.commit()
    monkeypatch.undo()
    assert db.upgrade(old)[0] == "005_ad_delivery.sql"  # then 006 and later files
    assert old.execute("PRAGMA user_version").fetchone()[0] >= 5
    kept = old.execute("SELECT spend_eur, clicks FROM ad_spend").fetchone()
    assert tuple(kept) == (20, None)  # the old row stays, its new figures missing
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        old.execute("UPDATE ad_spend SET clicks = -5")
    assert db.upgrade(old) == []
    old.close()


# --- the intake API ------------------------------------------------------------------


def _with_spend(**row):
    event = batch()
    event["ad_spend"] = [{"date": "2026-10-01", "channel": "meta", "spend_eur": 40.0, **row}]
    return event


def test_130_the_intake_stores_delivery_figures(client, app_conn):
    figures = {
        "impressions": 12000,
        "clicks": 130,
        "platform_purchases": 3,
        "platform_revenue_eur": 195.5,
    }
    assert signed(client, "/api/events", _with_spend(**figures)).status_code == 201
    row = app_conn.execute("SELECT * FROM ad_spend").fetchone()
    assert {c: row[c] for c in DELIVERY} == figures


def test_130_the_intake_keeps_missing_figures_missing(client, app_conn):
    assert signed(client, "/api/events", _with_spend(clicks=None)).status_code == 201
    row = app_conn.execute("SELECT * FROM ad_spend").fetchone()
    assert row["spend_eur"] == 40.0 and all(row[c] is None for c in DELIVERY)


BAD_DELIVERY = {
    "negative clicks": {"clicks": -1},
    "impressions as text": {"impressions": "12000"},
    "impressions as true": {"impressions": True},
    "clicks with a fraction": {"clicks": 1.5},
    "impressions over the limit": {"impressions": 10**12 + 1},
    "impressions far beyond SQLite": {"impressions": 10**30},
    "negative platform revenue": {"platform_revenue_eur": -0.01},
    "platform revenue as text": {"platform_revenue_eur": "195"},
}


@pytest.mark.parametrize("row", BAD_DELIVERY.values(), ids=BAD_DELIVERY.keys())
def test_130_bad_delivery_figures_are_refused_without_a_crash(client, app_conn, row):
    response = send(client, json.dumps(_with_spend(**row)).encode())
    assert 400 <= response.status_code < 500, (response.status_code, response.get_data()[:200])
    assert response.get_json().get("reason")
    assert count(app_conn, "ad_spend") == 0 and count(app_conn, "orders") == 0


# --- the four figures --------------------------------------------------------------


def test_130_cpc_cpm_ctr_and_over_count(conn):
    _spend(conn, "2026-10-01", spend=60, impressions=8000, clicks=80, platform_purchases=4)
    _spend(conn, "2026-10-02", spend=40, impressions=12000, clicks=120, platform_purchases=2)
    _spend(conn, "2026-11-01", spend=999, impressions=1, clicks=1, platform_purchases=99)
    for day in ("2026-10-01", "2026-10-02", "2026-10-02", "2026-10-03"):
        add_order(conn, day, f"C-{day}", channel="meta")
    add_order(conn, "2026-10-02", "C-x", channel="google_search")  # another channel
    meta = measure.ad_delivery(conn, LUNA, "2026-10-01", "2026-10-31")["meta"]
    assert meta["spend_eur"] == pytest.approx(100)
    assert meta["cpc"] == pytest.approx(100 / 200)
    assert meta["cpm"] == pytest.approx(100 / 20000 * 1000)
    assert meta["ctr"] == pytest.approx(200 / 20000)
    assert meta["over_count"] == pytest.approx(6 / 4)


def test_130_a_missing_figure_leaves_its_metric_empty_never_zero(conn):
    _spend(conn, "2026-10-01", impressions=8000, clicks=80, platform_purchases=4)
    _spend(conn, "2026-10-02", impressions=5000)  # clicks and purchases not reported
    meta = measure.ad_delivery(conn, LUNA, "2026-10-01", "2026-10-31")["meta"]
    assert meta["cpm"] == pytest.approx(100 / 13000 * 1000)
    assert meta["cpc"] is None and meta["ctr"] is None
    assert meta["over_count"] is None  # no purchases figure, and no store orders either


def test_130_no_store_orders_means_no_over_count(conn):
    _spend(conn, "2026-10-01", impressions=100, clicks=0, platform_purchases=2)
    meta = measure.ad_delivery(conn, LUNA, "2026-10-01", "2026-10-31")["meta"]
    assert meta["over_count"] is None and meta["cpc"] is None  # nothing to divide by
    assert meta["ctr"] == 0


# --- the demo data and the feed --------------------------------------------------------


def test_130_feed_rows_carry_delivery_figures(conn):
    rows = export_shop_feed.build_feed(conn, date(2026, 11, 1), date(2026, 11, 2))
    spend = [a for r in rows for a in json.loads(r["ad_spend_json"])]
    assert spend and all(set(DELIVERY) <= a.keys() for a in spend)
    assert all(a["clicks"] <= a["impressions"] for a in spend)


def test_130_the_client_page_shows_ad_delivery(client, app_conn):
    _spend(app_conn, "2026-10-01", impressions=8000, clicks=80, platform_purchases=4)
    add_order(app_conn, "2026-10-01", "C-1", channel="meta")
    app_conn.commit()
    login(client, LEAD_A)
    page = client.get("/clients/1?month=2026-10").get_data(as_text=True)
    assert "Ad delivery" in page and "meta" in page
    assert "never counts as a result" in page
