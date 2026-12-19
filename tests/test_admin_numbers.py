"""The admin's new-client form refuses `nan` and `inf` (to-do item 70, Semgrep finding S3).

Before this fix, `inf` was saved in four of the five number fields."""

import pytest
from conftest import ADMIN, login, post

GOOD = {
    "sector": "Homeware",
    "products": "Lamps",
    "audience": "Buyers",
    "main_channels": "Meta",
    "purchase_frequency": "occasional",
    "business_model": "dtc",
    "avg_order_value_eur": "65",
    "contribution_margin": "0.35",
    "monthly_budget_eur": "5000",
    "roi_target": "0.2",
    "hourly_rate_eur": "35",
}
NUMBERS = (
    "avg_order_value_eur",
    "contribution_margin",
    "monthly_budget_eur",
    "roi_target",
    "hourly_rate_eur",
)


def create(client, **changes):
    return post(client, "/admin/clients", {**GOOD, **changes}, follow_redirects=True)


@pytest.mark.parametrize("field", NUMBERS)
@pytest.mark.parametrize("value", ["inf", "-inf", "nan", "Infinity"])
def test_a_client_number_must_be_finite(client, app_conn, field, value):
    login(client, ADMIN)
    page = create(client, name=f"Probe {field} {value}", **{field: value})
    assert page.status_code == 200
    assert "must be a finite number" in page.get_data(as_text=True)
    saved = app_conn.execute(
        "SELECT COUNT(*) FROM clients WHERE name = ?", (f"Probe {field} {value}",)
    ).fetchone()[0]
    assert saved == 0


def test_a_normal_client_is_still_created(client, app_conn):
    login(client, ADMIN)
    create(client, name="Normal Store")
    row = app_conn.execute(
        "SELECT monthly_budget_eur FROM clients WHERE name = 'Normal Store'"
    ).fetchone()
    assert row["monthly_budget_eur"] == 5000
