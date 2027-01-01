"""Faults found by the audit of 27 December 2026 against the rules in AGENTS.md:
an empty cost is never zero, bad input never ends in a 500, and a refused form says
why in plain words and keeps what was typed."""

import pytest
from conftest import ADMIN, LEAD_A, LUNA, SECRETS, add_action, login, post, ready_action, signed
from test_admin_numbers import GOOD

import measure

HUGE = "9" * 25


@pytest.fixture
def component(app_conn):
    new_id = app_conn.execute(
        """INSERT INTO components (client_id, name, discipline, lifecycle_stage, benefit_type,
               started_on) VALUES (?, 'Alerts', 'automations', 'operations', 'enabler',
               '2026-05-01')""",
        (LUNA,),
    ).lastrowid
    app_conn.commit()
    return new_id


def record(client, component, **changes):
    form = {"month": "2026-06", "operating_cost_eur": "10", "operating_hours": "1", **changes}
    page = post(client, f"/components/{component}/months", form, follow_redirects=True)
    return page.get_data(as_text=True)


def months(conn):
    return conn.execute("SELECT COUNT(*) FROM component_months").fetchone()[0]


# An empty cost is never zero ------------------------------------------------------


@pytest.mark.parametrize("field", ["operating_cost_eur", "operating_hours"])
def test_a_month_with_an_empty_cost_is_refused_and_not_saved_as_zero(
    client, app_conn, component, field
):
    login(client, LEAD_A)
    assert "write 0 only if there was none" in record(client, component, **{field: ""})
    assert months(app_conn) == 0


def test_a_month_with_a_zero_cost_is_saved(client, app_conn, component):
    login(client, LEAD_A)
    record(client, component, operating_cost_eur="0", operating_hours="0")
    assert months(app_conn) == 1


def test_the_cost_per_draft_leaves_out_a_draft_with_no_known_cost(conn):
    for month, cost in (("2026-05", 0.04), ("2026-06", None)):
        conn.execute(
            """INSERT INTO client_reports (client_id, month, draft_text, generation_cost_eur)
               VALUES (?, ?, 'x', ?)""",
            (LUNA, month, cost),
        )
    quality = measure.report_quality(conn, LUNA)
    assert quality["cost_per_draft"] == 0.04
    assert quality["drafts_without_cost"] == 1


# Bad input never ends in a 500 ------------------------------------------------------


@pytest.mark.parametrize("path", ["clients", "actions", "components"])
def test_an_id_too_large_for_the_database_is_not_found(client, path):
    login(client, LEAD_A)
    assert client.get(f"/{path}/{HUGE}").status_code == 404


def test_a_number_too_large_in_a_form_is_refused(client):
    login(client, ADMIN)
    form = {**GOOD, "name": "Huge", "team": HUGE}
    assert post(client, "/admin/clients", form).status_code == 400


@pytest.mark.parametrize(
    "field, value",
    [
        ("post_period_days", HUGE),
        ("post_period_days", "99999999"),
        ("window_end", "9999-12-31"),
        ("window_start", "0001-01-01"),
    ],
)
def test_a_period_no_calendar_can_hold_is_refused(client, app_conn, field, value):
    action = ready_action(app_conn)
    app_conn.commit()
    login(client, LEAD_A)
    assert post(client, f"/actions/{action}/edit", {field: value}).status_code == 400
    assert client.get(f"/actions/{action}").status_code == 200


def test_a_form_token_with_an_accent_is_refused(client):
    login(client, LEAD_A)
    assert client.post("/logout", data={"csrf_token": "é"}).status_code == 400


def test_a_signature_with_an_accent_is_refused(client):
    headers = {"X-Automation": "shop_intake", "X-Signature": "\xe9"}
    assert client.get("/api/clients", headers=headers).status_code == 401


@pytest.mark.parametrize("path", ["metrics", "alerts"])
@pytest.mark.parametrize("month", ["2026-13", "2026-00", "abcdefg", "0001-01"])
def test_the_api_refuses_a_month_that_does_not_exist(client, path, month):
    url = f"/api/{path}?client_id={LUNA}&month={month}"
    assert signed(client, url, {}, "below_target_alert", method="get").status_code == 400


def test_the_api_refuses_a_client_id_too_large(client):
    url = f"/api/alerts?client_id={HUGE}"
    answer = signed(client, url, {}, "below_target_alert", method="get")
    assert (answer.status_code, answer.get_json()["status"]) == (400, "refused")
    event = {"event_type": "shop_data", "external_id": "a", "client_id": int(HUGE)}
    assert signed(client, "/api/events", event, secret=SECRETS["shop_intake"]).status_code == 400


# A refused form says why and keeps what was typed -------------------------------------


@pytest.mark.parametrize(
    "changes, reason",
    [
        ({"name": "Luna Test"}, "a client with this name already exists"),
        ({"name": "   "}, "name is required"),
        ({"contribution_margin": "5"}, "the contribution margin must be above 0 and at most 1"),
        ({"roi_target": "0"}, "the ROI target must be above 0"),
        ({"hourly_rate_eur": "abc"}, "hourly rate eur must be a number"),
    ],
)
def test_a_refused_client_is_explained_and_stays_in_the_form(client, app_conn, changes, reason):
    before = app_conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
    login(client, ADMIN)
    form = {**GOOD, "name": "New", "sector": "Kites and toys", "team": str(LEAD_A), **changes}
    page = post(client, "/admin/clients", form)
    text = page.get_data(as_text=True)
    assert page.status_code == 400
    assert reason in text and "constraint failed" not in text
    assert 'value="Kites and toys"' in text and f'value="{LEAD_A}" checked' in text
    assert app_conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0] == before


def test_a_refused_person_is_explained_and_the_password_is_not_sent_back(client):
    login(client, ADMIN)
    form = {"email": "user4@test.example", "full_name": "Copy Person", "roles": "lead",
            "password": "fixture-only-secret"}
    page = post(client, "/admin/users", form)
    text = page.get_data(as_text=True)
    assert page.status_code == 400
    assert "a person with this email already exists" in text and "constraint failed" not in text
    assert 'value="Copy Person"' in text and 'value="lead" checked' in text
    assert "fixture-only-secret" not in text


def test_changing_a_client_that_does_not_exist_is_not_found(client):
    login(client, ADMIN)
    assert post(client, "/admin/clients/999/active", {"active": "1"}).status_code == 404


@pytest.mark.parametrize("field", ["runs", "failed_runs"])
@pytest.mark.parametrize("value", ["-1", "abc", "1.5", HUGE])
def test_a_bad_count_of_runs_is_named(client, app_conn, component, field, value):
    login(client, LEAD_A)
    page = record(client, component, **{field: value})
    assert f"{field.replace('_', ' ')} must be a whole number" in page
    assert months(app_conn) == 0


def test_a_cost_that_is_not_a_number_is_explained(client, component):
    login(client, LEAD_A)
    page = record(client, component, operating_cost_eur="abc")
    assert "operating cost eur must be a number of zero or more" in page


@pytest.mark.parametrize("value", ["nan", "inf"])
def test_an_avoided_cost_must_be_a_real_amount(client, app_conn, value):
    action = add_action(
        app_conn, benefit_type="avoided_cost", comparison="invoice", status="approved",
        reviewer_id=LEAD_A, window_start="2026-06-01", window_end="2026-06-28",
        post_period_days=0, primary_metric="avoided_cost", hypothesis="x",
    )
    app_conn.commit()
    login(client, LEAD_A)
    form = {"measured_benefit_eur": value, "decision": "reject", "evidence_note": "Invoice 1",
            "decision_note": "x"}
    post(client, f"/actions/{action}/close", form)
    row = app_conn.execute("SELECT status FROM actions WHERE id = ?", (action,)).fetchone()
    assert row["status"] == "approved"


@pytest.mark.parametrize(
    "changes, reason",
    [
        ({"operating_cost_eur": ""}, "write 0 only if there was none"),
        ({"month": "June"}, "the month must look like 2026-10"),
        ({"runs": "-1"}, "runs must be a whole number of zero or more"),
    ],
)
def test_a_refused_month_is_explained_and_stays_in_the_form(
    client, app_conn, component, changes, reason
):
    login(client, LEAD_A)
    form = {"month": "2026-06", "operating_cost_eur": "12.5", "operating_hours": "3",
            "runs": "40", "failed_runs": "2", "hours_freed": "6.5", "supersedes_id": "7",
            **changes}
    page = post(client, f"/components/{component}/months", form)
    text = page.get_data(as_text=True)
    assert page.status_code == 400
    assert reason in text
    for name, value in form.items():
        box = text.split(f'name="{name}"')[1].split(">")[0]
        assert f'value="{value}"' in box
    assert months(app_conn) == 0
