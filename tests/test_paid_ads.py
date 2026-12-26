"""58: the paid ads check. A warning by channel; ROAS never decides an action."""

import pytest
from conftest import CONSULTANT, LUNA, add_order, login
from test_action_plan import _drop

import measure

MONTH = "2026-10"
PAGE = f"/clients/1/action-plan?month={MONTH}"


def _ads(conn, channel, spend, orders=10, **cost):
    """`orders` orders of €100 that leave €53 each, and what the channel spent."""
    for n in range(orders):
        add_order(conn, f"{MONTH}-05", f"{channel}-{n}", channel=channel, **cost)
    conn.execute("INSERT INTO ad_spend (client_id, date, channel, spend_eur) VALUES (?, ?, ?, ?)",
                 (LUNA, f"{MONTH}-05", channel, spend))
    conn.commit()


def _channel(conn):
    return measure.channel_metrics(conn, LUNA, MONTH)[0]


@pytest.mark.parametrize("spend, left", [(600, -70), (530, 0), (200, 330)])
def test_58_roas_reaches_break_even_exactly_when_the_channel_pays_for_its_ads(conn, spend, left):
    _ads(conn, "meta", spend)
    ch = _channel(conn)
    assert ch["left_after_ads"] == pytest.approx(left)
    assert ch["break_even_roas"] == pytest.approx(1000 / 530)
    assert (round(ch["roas"], 6) >= round(ch["break_even_roas"], 6)) == (left >= 0)


def test_58b_a_missing_cost_is_incomplete_never_zero(conn):
    _ads(conn, "meta", 200, product=None)
    ch = _channel(conn)
    assert ch["left_after_ads"] is None and ch["break_even_roas"] is None
    assert ch["roas"] == pytest.approx(5)


def test_58c_sales_that_leave_nothing_have_no_break_even(conn):
    _ads(conn, "meta", 200, product=100.0)
    ch = _channel(conn)
    assert ch["break_even_roas"] is None and ch["left_after_ads"] == pytest.approx(-270)


def test_58d_ads_without_a_single_order_lose_all_their_cost(conn):
    _ads(conn, "meta", 200, orders=0)
    ch = _channel(conn)
    assert ch["break_even_roas"] is None and ch["left_after_ads"] == -200


def test_58e_the_page_names_only_the_channels_that_lose(client, app_conn):
    _drop(app_conn)
    _ads(app_conn, "google_search", 60, orders=1)
    _ads(app_conn, "pinterest", 20, orders=1)
    _ads(app_conn, "tiktok", 20, orders=1, product=None)
    login(client, CONSULTANT)
    page = client.get(PAGE).data.decode()
    assert "2 · Paid ads check" in page and "3 · What to do, in this order" in page
    assert "4 · What it could be worth" in page
    warning = page.split('<p class="flag-text"><strong>')[1].split("</strong>")[0]
    assert "oogle" in warning
    assert "interest" not in warning and "iktok" not in warning.lower()
    assert "covers its ads" in page and "incomplete" in page


def test_58f_a_store_without_ads_has_no_check(client, app_conn):
    _drop(app_conn)
    _ads(app_conn, "meta", 0, orders=0)
    login(client, CONSULTANT)
    page = client.get(PAGE).data.decode()
    assert "Paid ads check" not in page and "2 · What to do, in this order" in page


def test_58g_details_says_where_its_roas_comes_from(client, app_conn):
    _drop(app_conn)
    login(client, CONSULTANT)
    page = client.get(f"/clients/1/details?month={MONTH}").data.decode()
    assert "platform-attributed" not in page and "store's own orders" in page
