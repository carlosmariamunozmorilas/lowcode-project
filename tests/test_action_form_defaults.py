"""Week 7: the blank New action form proposes the defaults the app intends.

Found on 2 December by the Week 6 acceptance check (creating an action in the
browser). Written from what the app is meant to do, not from what it does:
- an action with no plan template starts with the €500 hurdle (spec v2 §4:
  "default from the template (often €500)"; the form's own fallback is 500);
- its benefit type starts as "contribution", the route's default for a blank form.
"""

import re

from conftest import LEAD_A, LUNA, login, post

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
    # Arrange: everything the untouched form would send, plus a title
    login(client, LEAD_A)
    defaults = blank_form_defaults(client.get(NEW).get_data(as_text=True))
    # Act
    response = post(client, NEW, {"title": "Defaults check", **defaults})
    # Assert
    assert response.status_code == 302
    row = app_conn.execute(
        "SELECT hurdle_eur, benefit_type FROM actions WHERE title = ?",
        ("Defaults check",)).fetchone()
    assert row["hurdle_eur"] == 500
    assert row["benefit_type"] == "contribution"
