"""Week 7: the blank New action form proposes the defaults the app intends.

Found on 2 December by the Week 6 acceptance check (creating an action in the
browser). Written from what the app is meant to do, not from what it does:
- an action with no plan template starts with the €500 hurdle (spec v2 §4:
  "default from the template (often €500)"; the form's own fallback is 500);
- its benefit type starts as "contribution", the route's default for a blank form.
"""

import re

import pytest
from conftest import LEAD_A, LUNA, add_action, login, post, ready_action

NEW = f"/clients/{LUNA}/actions/new"


def blank_form_defaults(html: str) -> dict:
    """What a browser sends from the untouched form, for the two fields under test."""
    hurdle_input = r'id="hurdle_eur" name="hurdle_eur" value="([^"]*)"'
    hurdle = re.search(hurdle_input, html).group(1)
    selected = re.search(r'<select id="benefit_type".*?</select>', html, re.S).group(0)
    chosen = re.search(r'<option value="(\w+)" selected', selected)
    # with no option marked "selected", a browser sends the first one
    first = re.search(r'<option value="(\w+)"', selected)
    return {"hurdle_eur": hurdle, "benefit_type": (chosen or first).group(1)}


def test_blank_form_proposes_the_500_hurdle(client):
    # Arrange: a lead opens a new action with no plan template
    login(client, LEAD_A)
    # Act
    html = client.get(NEW).get_data(as_text=True)
    # Assert
    assert blank_form_defaults(html)["hurdle_eur"] == "500"


def test_blank_form_preselects_contribution(client):
    login(client, LEAD_A)
    html = client.get(NEW).get_data(as_text=True)
    assert blank_form_defaults(html)["benefit_type"] == "contribution"


def test_action_saved_from_the_untouched_form_keeps_those_defaults(client, app_conn):
    # Arrange: everything the untouched form would send, plus a title and a hypothesis
    login(client, LEAD_A)
    defaults = blank_form_defaults(client.get(NEW).get_data(as_text=True))
    # Act
    response = post(client, NEW, {"title": "Defaults check", "hypothesis": "If x", **defaults})
    # Assert
    assert response.status_code == 302
    row = app_conn.execute(
        "SELECT hurdle_eur, benefit_type FROM actions WHERE title = ?", ("Defaults check",)
    ).fetchone()
    assert row["hurdle_eur"] == 500
    assert row["benefit_type"] == "contribution"


REQUIRED = {"title": "New", "hypothesis": "If x", "hurdle_eur": "500"}


@pytest.mark.parametrize("field", list(REQUIRED))
def test_an_action_is_not_created_without_a_required_field(client, app_conn, field):
    login(client, LEAD_A)
    before = app_conn.execute("SELECT COUNT(*) FROM actions").fetchone()[0]
    response = post(client, NEW, {**REQUIRED, field: " "})
    assert response.status_code == 400
    assert b"Not saved" in response.data
    assert app_conn.execute("SELECT COUNT(*) FROM actions").fetchone()[0] == before


def test_the_required_fields_alone_create_an_action(client):
    login(client, LEAD_A)
    assert post(client, NEW, REQUIRED).status_code == 302


def test_the_form_marks_required_fields_explains_the_hurdle_and_offers_a_calendar(client):
    login(client, LEAD_A)
    html = client.get(NEW).get_data(as_text=True)
    fields = re.findall(r"<(?:input|textarea|select)[^>]*>", html)
    required = {re.search(r'name="(\w+)"', f)[1] for f in fields if " required" in f}
    assert required == {"title", "hypothesis", "discipline", "benefit_type", "hurdle_eur"}
    assert 'aria-describedby="hurdle_help"' in html and 'id="hurdle_help"' in html
    for name in ("window_start", "window_end"):
        assert f'<input type="date" id="{name}"' in html


def test_the_action_page_lists_what_review_still_needs(client, app_conn):
    bare = add_action(app_conn, status="submitted", hypothesis="If x")
    ready = ready_action(app_conn)
    app_conn.commit()
    login(client, LEAD_A)
    page = client.get(f"/actions/{bare}").get_data(as_text=True)
    assert "Before review, this action still needs:" in page
    assert "expected benefit" in page.split("still needs:")[1].split("</p>")[0]
    assert "still needs:" not in client.get(f"/actions/{ready}").get_data(as_text=True)


@pytest.mark.parametrize("field, value, message", [
    ("title", " ", "an action needs a title"),
    ("hypothesis", " ", "an action needs a hypothesis"),
    ("hurdle_eur", "", "an action needs a hurdle"),
    ("setup_hours", "-1", "setup hours cannot be negative"),
    ("window_start", "banana", "window start must be a real date"),
])
def test_the_field_that_fails_is_marked_with_its_message(client, app_conn, field, value, message):
    action = ready_action(app_conn, status="assigned")
    app_conn.commit()
    login(client, LEAD_A)
    for url in (NEW, f"/actions/{action}/edit"):
        html = post(client, url, {**REQUIRED, field: value}).get_data(as_text=True)
        invalid = re.findall(r'<[^>]*aria-invalid="true"[^>]*>', html)
        assert len(invalid) == 1 and f'name="{field}"' in invalid[0]
        assert html.count(" autofocus") == 1 and " autofocus" in invalid[0]
        assert f"{field}_error" in re.search(r'aria-describedby="([^"]*)"', invalid[0])[1].split()
        assert message in re.search(rf'<p class="field-error" id="{field}_error">([^<]*)', html)[1]


def test_a_channel_with_the_wrong_comparison_marks_the_comparison(client, app_conn):
    app_conn.execute("INSERT INTO ad_spend (client_id, date, channel, spend_eur) "
                     "VALUES (?, '2026-10-01', 'google_search', 10)", (LUNA,))
    app_conn.commit()
    login(client, LEAD_A)
    html = post(client, NEW, {**REQUIRED, "benefit_type": "contribution", "comparison": "holdout",
                              "scope_channel": "google_search"}).get_data(as_text=True)
    assert re.findall(r'<select id="(\w+)"[^>]*aria-invalid="true"', html) == ["comparison"]
    assert "to measure one channel, choose the before/after comparison" in html
