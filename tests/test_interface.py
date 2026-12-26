"""59: the interface rules of the Week 6 review: named tables and distinct buttons."""

import re
from pathlib import Path

import pytest
from conftest import CONSULTANT, LEAD_A, LUNA, add_action, login, ready_action

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"


@pytest.mark.parametrize("path", sorted(TEMPLATES.glob("*.html")), ids=lambda p: p.name)
def test_59_every_table_has_a_caption_of_its_own(path):
    html = path.read_text(encoding="utf-8")
    captions = re.findall(r"<table[^>]*>\s*<caption[^>]*>(.+?)</caption>", html)
    assert len(captions) == len(re.findall(r"<table", html))
    assert len(set(captions)) == len(captions)
    assert "<th></th>" not in html


def _buttons(page):
    return {text.strip(): attributes for attributes, text in
            re.findall(r"<button([^>]*)>([^<]+)</button>", page)}


def test_59b_only_approve_is_the_main_button_of_a_review(client, app_conn):
    action = ready_action(app_conn, status="in_review")
    app_conn.commit()
    login(client, LEAD_A)
    buttons = _buttons(client.get(f"/actions/{action}").data.decode())
    assert "class" not in buttons["Approve"]
    assert 'class="danger"' in buttons["Reject"]
    assert 'class="danger"' in buttons["Cancel the action"]


def test_59c_assigning_again_is_secondary_once_the_action_can_be_sent(client, app_conn):
    action = ready_action(app_conn, status="assigned")
    app_conn.commit()
    login(client, CONSULTANT)
    buttons = _buttons(client.get(f"/actions/{action}").data.decode())
    assert 'class="quiet"' in buttons["Assign"]
    assert "class" not in buttons["Send to the named reviewer"]


def test_59d_the_action_form_can_be_left_without_saving(client, app_conn):
    action = ready_action(app_conn, status="assigned")
    client_id = app_conn.execute(
        "SELECT client_id FROM actions WHERE id = ?", (action,)).fetchone()[0]
    app_conn.commit()
    login(client, CONSULTANT)
    before = app_conn.execute("SELECT COUNT(*) FROM actions").fetchone()[0]
    for form, back in ((f"/clients/{client_id}/actions/new", f"/clients/{client_id}"),
                       (f"/actions/{action}/edit", f"/actions/{action}")):
        page = client.get(form).data.decode()
        assert f'<a class="button quiet" href="{back}">Cancel</a>' in page
        assert client.get(back).status_code == 200
    assert app_conn.execute("SELECT COUNT(*) FROM actions").fetchone()[0] == before


def test_59e_starting_an_action_looks_like_a_button_not_a_tab(client):
    login(client, CONSULTANT)
    page = client.get(f"/clients/{LUNA}/plans").data.decode()
    assert re.search(r'<a class="button" href="[^"]*/actions/new">New action</a>\s*</nav>', page)
    starts = re.findall(r"<a[^>]*actions/new\?plan=[^>]*>", page)
    assert starts and all('class="button outline"' in link for link in starts)


@pytest.mark.parametrize("status", ["in_review", "approved", "closed", "rejected", "cancelled"])
def test_59f_each_status_has_a_colour_and_its_word(client, app_conn, status):
    action = add_action(app_conn, reviewer_id=LEAD_A, status=status)
    app_conn.commit()
    login(client, LEAD_A)
    page = client.get(f"/actions/{action}").data.decode()
    assert f'<span class="status is-{status}">{status.replace("_", " ")}</span>' in page
    assert f".is-{status} {{" in (TEMPLATES.parent / "static" / "style.css").read_text("utf-8")
