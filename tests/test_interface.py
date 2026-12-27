"""59: the interface rules of the Week 6 review: named tables and distinct buttons."""

import re
from pathlib import Path

import pytest
from conftest import CONSULTANT, LEAD_A, LUNA, OTHER, add_action, login, ready_action
from markupsafe import escape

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


def test_61a_the_plan_library_offers_only_the_stores_i_work_with_and_that_suit(client, app_conn):
    plan = app_conn.execute(
        "SELECT id FROM plan_templates WHERE featured = 1 ORDER BY id").fetchone()[0]
    app_conn.execute("DELETE FROM plan_template_tags WHERE plan_template_id = ?", (plan,))
    app_conn.commit()
    link = f'href="/clients/{LUNA}/actions/new?plan={plan}"'
    login(client, CONSULTANT)
    page = client.get("/plans").data.decode()
    assert link in page
    assert f"/clients/{OTHER}/" not in page
    assert client.get(f"/clients/{LUNA}/actions/new?plan={plan}").status_code == 200
    app_conn.execute(
        "INSERT INTO plan_template_tags (plan_template_id, kind, value) "
        "SELECT ?, 'business_model', CASE business_model WHEN 'dtc' THEN 'b2b' ELSE 'dtc' END "
        "FROM clients WHERE id = ?", (plan, LUNA))
    app_conn.commit()
    assert link not in client.get("/plans").data.decode()


def test_61b_the_plan_library_needs_a_sign_in_and_lists_every_plan(client, app_conn):
    assert client.get("/plans").status_code == 302
    login(client, CONSULTANT)
    page = client.get("/plans").data.decode()
    titles = [r[0] for r in app_conn.execute("SELECT title FROM plan_templates")]
    assert titles and all(str(escape(title)) in page for title in titles)


def test_61c_the_store_menu_stays_on_action_and_component_pages(client, app_conn):
    action = ready_action(app_conn, status="assigned")
    component = app_conn.execute(
        """INSERT INTO components (client_id, name, discipline, lifecycle_stage, benefit_type,
               measurement, started_on) VALUES (?, 'Comp', 'automations', 'conversion',
               'contribution', 'holdout_kept', '2026-07-01')""", (LUNA,)).lastrowid
    app_conn.commit()
    login(client, CONSULTANT)
    for url in (f"/actions/{action}", f"/actions/{action}/edit", f"/components/{component}",
                f"/clients/{LUNA}/actions/new"):
        page = client.get(url).data.decode()
        assert f'<a href="/clients/{LUNA}/plans"' in page, url
        assert page.count("<h1") == 1


def test_61d_the_top_bar_marks_the_section(client):
    login(client, LEAD_A)
    for url, name in (("/", "Clients"), (f"/clients/{LUNA}/plans", "Clients"),
                      ("/plans", "Plan library"), ("/review", "Review queue"),
                      ("/help", "Help")):
        bar = client.get(url).data.decode().split("</header>")[0]
        assert re.findall(r'aria-current="true">([^<]+)<', bar) == [name], url


def test_63_the_help_page_explains_the_words_the_app_uses(client):
    assert client.get("/help").status_code == 302
    login(client, CONSULTANT)
    page = client.get("/help").data.decode()
    explained = {term.lower() for term in re.findall(r"<dt>([^<]+)</dt>", page)}
    for term in ("hurdle", "holdout", "guardrails", "enabler", "benefit key", "post-period",
                 "contribution", "component", "system roi", "roas", "cac", "cpa", "incomplete"):
        assert term in explained, term
    assert "more than 2 points" in page and "more than 1 point" in page
    assert '<a href="/help">Help</a>' in client.get("/").data.decode()


def test_64_the_help_page_says_what_the_app_does_not_cover(client):
    login(client, CONSULTANT)
    page = client.get("/help").data.decode()
    section = page[page.index("What Scaling does not cover"):]
    for gap in ("Stock", "Single products", "Customer service", "Delivery times"):
        assert f"<dt>{gap}" in section, gap
    assert "data fit" in section
