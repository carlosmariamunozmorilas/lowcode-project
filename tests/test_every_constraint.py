"""Every rule in the database refuses bad data (AGENTS.md: "for every constraint, write a test").

Each test takes a row the database accepts (GOOD) and breaks one thing in it. The required
fields and the relationships are read from the schema; the values a CHECK refuses and the
duplicates are written by hand below. test_no_rule_is_left_out fails when a migration adds
or removes a rule, so that this file is brought up to date with it.

The triggers are taken out first, so that each rule answers for itself: some triggers refuse
the row before the rule is reached. They have their own tests in test_schema.py.
"""

import re
import sqlite3

import pytest
from conftest import ADMIN, CONSULTANT, LEAD_A, LUNA, build

import db

NOBODY = 999_999

# One accepted row per table. ACTION, COMPONENT and ORDER are created by the fixture.
ACTION, COMPONENT, ORDER = 501, 502, 503
GOOD = {
    "users": {"email": "new@test.example", "full_name": "New", "password_hash": "x",
              "is_service": 0, "is_active": 1, "failed_logins": 0, "created_at": "2026-06-01"},
    "user_roles": {"user_id": ADMIN, "role": "lead"},
    "clients": {"name": "Kite Shop", "sector": "Toys", "products": "Kites",
                "audience": "Parents", "main_channels": "Meta", "avg_order_value_eur": 40,
                "contribution_margin": 0.4, "purchase_frequency": "rare",
                "monthly_budget_eur": 1000, "roi_target": 0.2, "hourly_rate_eur": 35,
                "business_model": "dtc", "is_fictional": 1, "is_active": 1,
                "created_at": "2026-06-01"},
    "client_assignments": {"user_id": ADMIN, "client_id": LUNA},
    "plan_templates": {"id": 72, "discipline": "ecommerce", "title": "Plan", "summary": "x",
                       "benefit_type": "contribution", "lifecycle_stage": "conversion",
                       "default_window_days": 28, "default_post_period_days": 14,
                       "default_hurdle_eur": 500, "setup_hours": 8, "data_fit": "yes",
                       "featured": 0, "source_file": "x.pdf"},
    "plan_template_tags": {"plan_template_id": 1, "kind": "moves", "value": "test-value"},
    "actions": {"client_id": LUNA, "discipline": "ecommerce", "title": "Test",
                "benefit_type": "contribution", "hurdle_eur": 500, "status": "submitted",
                "requester_id": CONSULTANT, "created_at": "2026-06-01"},
    "action_history": {"action_id": ACTION, "to_status": "submitted", "actor_id": CONSULTANT,
                       "created_at": "2026-06-01"},
    "assignments": {"action_id": ACTION, "customer_ref": "C-1", "group": "test",
                    "assigned_at": "2026-06-01"},
    "components": {"client_id": LUNA, "name": "Emails", "discipline": "automations",
                   "lifecycle_stage": "retention", "benefit_type": "contribution",
                   "measurement": "pilot_estimate", "status": "running",
                   "started_on": "2026-06-01"},
    "component_months": {"component_id": COMPONENT, "client_id": LUNA, "month": "2026-06",
                         "operating_cost_eur": 10, "operating_hours": 1,
                         "recorded_by": CONSULTANT, "created_at": "2026-07-01"},
    "client_reports": {"client_id": LUNA, "month": "2026-06", "draft_text": "x",
                       "status": "draft", "was_corrected": 0, "created_at": "2026-07-01"},
    "orders": {"client_id": LUNA, "external_id": "O-new", "ordered_at": "2026-06-01",
               "customer_ref": "C-1", "is_new_customer": 1, "channel": "meta",
               "net_revenue_eur": 50, "discount_eur": 0},
    "refunds": {"order_id": ORDER, "external_id": "R-new", "refunded_at": "2026-06-02",
                "amount_eur": 5, "restocked_cost_eur": 0},
    "sessions": {"client_id": LUNA, "date": "2026-06-01", "channel": "meta", "sessions": 9},
    "ad_spend": {"client_id": LUNA, "date": "2026-06-01", "channel": "meta", "spend_eur": 9},
    "automation_events": {"source": "shop_intake", "client_id": LUNA,
                          "event_type": "shop_data", "external_id": "E-1", "payload": "{}",
                          "status": "accepted", "received_at": "2026-06-01"},
    "outbound_events": {"event_type": "data.loaded", "client_id": LUNA,
                        "created_at": "2026-06-01"},
}


def one_by_one(table, value, *columns):
    return [(table, {column: value}) for column in columns]


# What each CHECK must refuse.
BAD_VALUES = [
    *one_by_one("users", 2, "is_service", "is_active"),
    ("users", {"failed_logins": -1}),
    ("users", {"password_hash": None}),  # a person without a password
    ("users", {"automation_name": "robot"}),  # a person named as an automation
    ("user_roles", {"role": "owner"}),
    ("clients", {"avg_order_value_eur": 0}),
    ("clients", {"contribution_margin": 1.5}),
    ("clients", {"purchase_frequency": "weekly"}),
    ("clients", {"business_model": "shop"}),
    *one_by_one("clients", -1, "monthly_budget_eur", "hourly_rate_eur"),
    *one_by_one("clients", 2, "is_fictional", "is_active"),
    ("plan_templates", {"id": 73}),
    *one_by_one("plan_templates", "other", "discipline", "benefit_type", "data_fit"),
    ("plan_templates", {"default_window_days": 0}),
    *one_by_one("plan_templates", -1, "default_post_period_days", "default_hurdle_eur",
                "setup_hours"),
    ("plan_templates", {"featured": 2}),
    ("plan_template_tags", {"kind": "colour"}),
    *one_by_one("actions", "other", "discipline", "lifecycle_stage", "primary_metric",
                "benefit_type", "comparison", "status", "confidence", "decision",
                "early_stop_reason"),
    *one_by_one("actions", -1, "hurdle_eur", "post_period_days", "setup_tools_eur",
                "setup_ads_eur", "setup_suppliers_eur", "setup_other_eur", "pilot_tools_eur",
                "pilot_ads_eur", "pilot_suppliers_eur", "pilot_other_eur", "setup_hours",
                "operating_hours"),
    ("actions", {"reviewer_id": CONSULTANT}),  # the reviewer is the requester
    ("actions", {"comparison": "invoice"}),  # invoices do not prove a contribution
    ("actions", {"comparison": "holdout", "scope_channel": "meta"}),
    ("actions", {"window_start": "2026-06-10", "window_end": "2026-06-01"}),
    ("assignments", {"group": "both"}),
    *one_by_one("components", "other", "benefit_type", "measurement", "status"),
    ("components", {"measurement": None}),  # a benefit nobody measures
    ("component_months", {"month": "June"}),
    ("component_months", {"confidence": "sure"}),
    *one_by_one("component_months", -1, "operating_cost_eur", "operating_hours", "runs",
                "failed_runs", "hours_freed"),
    ("client_reports", {"status": "lost"}),
    ("client_reports", {"was_corrected": 2}),
    ("client_reports", {"generation_cost_eur": -1}),
    ("client_reports", {"status": "rejected", "reviewed_by": LEAD_A}),  # with no reason
    ("client_reports", {"status": "sent"}),  # with no reviewer
    ("orders", {"is_new_customer": 2}),
    *one_by_one("orders", -1, "net_revenue_eur", "discount_eur", "product_cost_eur",
                "shipping_cost_eur", "payment_fee_eur"),
    *one_by_one("refunds", -1, "amount_eur", "restocked_cost_eur"),
    ("sessions", {"sessions": -1}),
    *one_by_one("ad_spend", -1, "spend_eur", "impressions", "clicks", "platform_purchases",
                "platform_revenue_eur"),
    ("automation_events", {"status": "waiting"}),
]

ROBOT = {"is_service": 1, "password_hash": None, "automation_name": "robot"}
MEASURED = {"measured_benefit_eur": 5, "benefit_key": "emails"}

# What may not repeat: the columns, then what else differs in the second row.
DUPLICATES = [
    ("users", ("email",), {}, {"full_name": "Someone else"}),
    ("users", ("automation_name",), ROBOT, {"email": "other@test.example"}),
    ("user_roles", ("user_id", "role"), {}, {}),
    ("clients", ("name",), {}, {"sector": "Sport"}),
    ("client_assignments", ("user_id", "client_id"), {}, {}),
    ("plan_template_tags", ("plan_template_id", "kind", "value"), {}, {}),
    ("assignments", ("action_id", "customer_ref"), {}, {"group": "control"}),
    ("component_months", ("client_id", "month", "benefit_key"), MEASURED,
     {"measured_benefit_eur": 7}),
    ("client_reports", ("client_id", "month"), {}, {"draft_text": "another"}),
    ("orders", ("external_id",), {}, {"customer_ref": "C-2"}),
    ("refunds", ("external_id",), {}, {"amount_eur": 6}),
    ("sessions", ("client_id", "date", "channel"), {}, {"sessions": 10}),
    ("ad_spend", ("client_id", "date", "channel"), {}, {"spend_eur": 10}),
    ("automation_events", ("source", "external_id"), {}, {"payload": "[]"}),
]


def read_schema():
    """The required fields, CHECKs, unique keys and relationships of the final schema."""
    conn = db.connect(":memory:", must_exist=False)
    db.create_schema(conn)
    required, checks, unique, links = [], [], [], []
    for table, sql in conn.execute(
        "SELECT name, sql FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall():
        for column in conn.execute("SELECT * FROM pragma_table_info(?)", (table,)):
            if column["notnull"]:
                required.append((table, column["name"]))
        for link in conn.execute("SELECT * FROM pragma_foreign_key_list(?)", (table,)):
            links.append((table, link["from"], link["table"]))
        for index in conn.execute(
            """SELECT name FROM pragma_index_list(?) WHERE "unique" = 1""", (table,)
        ).fetchall():
            columns = conn.execute("SELECT name FROM pragma_index_info(?)", (index[0],))
            unique.append((table, tuple(c[0] for c in columns)))
        checks += [(table, text) for text in check_texts(sql)]
    conn.close()
    return required, checks, unique, links


def check_texts(sql):
    """The text inside each CHECK (...), as SQLite repeats it when the CHECK fails."""
    sql, found = re.sub(r"--[^\n]*", "", sql), []
    for start in re.finditer(r"CHECK\s*\(", sql):
        end, depth = start.end(), 1
        while depth:
            depth += {"(": 1, ")": -1}.get(sql[end], 0)
            end += 1
        text = " ".join(sql[start.end():end - 1].split())
        # When a CHECK starts with a quoted name, SQLite repeats only that name.
        found.append(text.split('"')[1] if text.startswith('"') else text)
    return found


REQUIRED, CHECKS, UNIQUE, LINKS = read_schema()


@pytest.fixture(scope="module")
def shared(password_hash):
    conn = db.connect(":memory:", must_exist=False)
    build(conn, password_hash)
    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'").fetchall():
        # Trigger names come from the schema itself.
        conn.execute(f'DROP TRIGGER "{name}"')
    # Plan ids go from 1 to 72 and all are taken: leave one free.
    conn.execute("DELETE FROM plan_template_tags WHERE plan_template_id = 72")
    conn.execute("DELETE FROM plan_templates WHERE id = 72")
    insert(conn, "actions", id=ACTION)
    insert(conn, "components", id=COMPONENT)
    insert(conn, "orders", id=ORDER, external_id="O-fixture")
    conn.commit()
    yield conn
    conn.close()


@pytest.fixture
def conn(shared):
    """One database for the whole file; what each test does is undone."""
    yield shared
    shared.rollback()


def insert(conn, table, **changes):
    row = {**GOOD[table], **changes}
    columns = ", ".join(f'"{column}"' for column in row)
    marks = ", ".join("?" for _ in row)
    return conn.execute(
        # Table and column names come from the lists in this file and from the schema.
        f'INSERT INTO "{table}" ({columns}) VALUES ({marks})',  # noqa: S608  # nosec B608
        tuple(row.values()),
    ).lastrowid


def refusal(conn, table, changes):
    with pytest.raises(sqlite3.IntegrityError) as error:
        insert(conn, table, **changes)
    return " ".join(str(error.value).split())


@pytest.mark.parametrize("table", GOOD)
def test_the_good_row_is_accepted(conn, table):
    """Without this, the tests below could pass for the wrong reason."""
    insert(conn, table)


@pytest.mark.parametrize("table, column", REQUIRED)
def test_a_required_field_cannot_be_empty(conn, table, column):
    assert refusal(conn, table, {column: None}) == f"NOT NULL constraint failed: {table}.{column}"


@pytest.mark.parametrize("table, changes", BAD_VALUES)
def test_a_value_outside_the_rules_is_refused(conn, table, changes):
    assert refusal(conn, table, changes).startswith("CHECK constraint failed: ")


@pytest.mark.parametrize("table, key, first, second", DUPLICATES)
def test_a_duplicate_is_refused(conn, table, key, first, second):
    insert(conn, table, **first)
    repeated = ", ".join(f"{table}.{column}" for column in key)
    answer = refusal(conn, table, {**first, **second})
    assert answer == f"UNIQUE constraint failed: {repeated}"


@pytest.mark.parametrize("table, column, parent", LINKS)
def test_a_row_cannot_point_at_nothing(conn, table, column, parent):
    assert refusal(conn, table, {column: NOBODY}) == "FOREIGN KEY constraint failed"


@pytest.mark.parametrize("table, column, parent", LINKS)
def test_a_row_that_others_point_at_cannot_be_deleted(conn, table, column, parent):
    # A new parent, so that nothing but this one relationship holds it.
    new = {"external_id": "O-parent"} if parent == "orders" else {}
    parent_id = insert(conn, parent, **new)
    insert(conn, table, **{column: parent_id})
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
        # The table name comes from the schema.
        conn.execute(f'DELETE FROM "{parent}" WHERE id = ?', (parent_id,))  # noqa: S608  # nosec B608


def test_no_rule_is_left_out(conn):
    """If a migration changes these numbers on purpose, change them here too."""
    assert (len(REQUIRED), len(CHECKS), len(UNIQUE), len(LINKS)) == (105, 81, 14, 26)
    assert {table for table, _ in REQUIRED} == set(GOOD)
    assert {(table, key) for table, key, _, _ in DUPLICATES} == set(UNIQUE)
    tried = [(table, refusal(conn, table, changes).removeprefix("CHECK constraint failed: "))
             for table, changes in BAD_VALUES]
    assert sorted(tried) == sorted(CHECKS)
