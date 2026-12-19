"""What the schema itself refuses: spec v2 §11 tests 16, 23, 24."""

import sqlite3

import pytest

import measure
from conftest import CONSULTANT, LEAD_A, LUNA, add_action


def test_16_history_and_months_refuse_update_and_delete(conn):
    action = add_action(conn)
    conn.execute("""INSERT INTO action_history (action_id, to_status, actor_id)
                    VALUES (?, 'submitted', ?)""", (action, CONSULTANT))
    for statement in ("UPDATE action_history SET note = 'changed'", "DELETE FROM action_history"):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute(statement)
    conn.execute("""INSERT INTO components (id, client_id, name, discipline, lifecycle_stage,
                        benefit_type, measurement, started_on)
                    VALUES (1, ?, 'C', 'automations', 'conversion', 'contribution',
                            'holdout_kept', '2026-07-01')""", (LUNA,))
    conn.execute("""INSERT INTO component_months (component_id, client_id, month, recorded_by)
                    VALUES (1, ?, '2026-08', ?)""", (LUNA, CONSULTANT))
    for statement in ("UPDATE component_months SET operating_cost_eur = 1",
                      "DELETE FROM component_months"):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute(statement)


@pytest.mark.parametrize("is_service, hashed, automation", [
    (0, None, None),               # a person without a password
    (1, "hash", "shop_intake_2"),  # an automation with one
    (1, None, None),               # an automation without a name
    (0, "hash", "named"),          # a person with an automation name
])
def test_23_schema_refuses_mismatched_accounts(conn, is_service, hashed, automation):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("""INSERT INTO users (email, full_name, password_hash, is_service,
                            automation_name) VALUES ('x@test.example', 'X', ?, ?, ?)""",
                     (hashed, is_service, automation))


def test_24_foreign_keys_on_and_nothing_is_deleted(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    add_action(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM clients WHERE id = ?", (LUNA,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM users WHERE id = ?", (CONSULTANT,))


def test_44_a_month_row_must_carry_its_components_client(conn):
    conn.execute("""INSERT INTO components (id, client_id, name, discipline, lifecycle_stage,
                        benefit_type, measurement, started_on)
                    VALUES (1, ?, 'C', 'automations', 'conversion', 'contribution',
                            'holdout_kept', '2026-07-01')""", (LUNA,))
    with pytest.raises(sqlite3.IntegrityError, match="must match"):
        conn.execute("""INSERT INTO component_months (component_id, client_id, month, recorded_by)
                        VALUES (1, 2, '2026-08', ?)""", (CONSULTANT,))
    conn.execute("""INSERT INTO component_months (component_id, client_id, month, recorded_by)
                    VALUES (1, ?, '2026-08', ?)""", (LUNA, CONSULTANT))


def test_reviewer_is_never_requester_or_owner_in_the_schema(conn):
    with pytest.raises(sqlite3.IntegrityError):
        add_action(conn, owner_id=LEAD_A, reviewer_id=LEAD_A)


def test_comparison_must_match_benefit_type_in_the_schema(conn):
    with pytest.raises(sqlite3.IntegrityError):
        add_action(conn, benefit_type="avoided_cost", comparison="holdout")


def test_72_plan_templates_loaded_with_valid_tags(conn):
    assert conn.execute("SELECT COUNT(*) FROM plan_templates").fetchone()[0] == 72
    featured = {r[0] for r in conn.execute("SELECT id FROM plan_templates WHERE featured = 1")}
    assert featured == {3, 12, 17, 20, 28, 30, 39, 43, 50, 65}


def test_the_plans_added_on_18_december_carry_their_own_values(conn):
    """Window, post-period and setup hours read in each PDF, not the 28/14/24 defaults."""
    rows = conn.execute("""SELECT id, default_window_days, default_post_period_days, setup_hours
                           FROM plan_templates WHERE id IN (12, 17, 28, 39) ORDER BY id""")
    assert [tuple(r) for r in rows] == [
        (12, 14, 56, 24), (17, 84, 44, 40), (28, 42, 30, 28), (39, 28, 58, 40)]


def test_every_metric_but_orders_has_a_plan_that_can_start(conn):
    startable = {r[0] for r in conn.execute(
        """SELECT t.value FROM plan_template_tags t JOIN plan_templates p ON p.id = t.plan_template_id
           WHERE p.featured = 1 AND t.kind = 'moves'""")}
    assert set(measure.HIGHER_IS_BETTER) - startable == {"orders"}


def test_load_plans_updates_an_existing_database_and_keeps_its_actions(app, app_conn):
    """A database made before a plan changed gets the new values; nothing else moves."""
    action = add_action(app_conn, plan_template_id=12)
    app_conn.execute("UPDATE plan_templates SET featured = 0, setup_hours = 1 WHERE id = 12")
    app_conn.execute("DELETE FROM plan_template_tags WHERE plan_template_id = 12")
    app_conn.commit()
    tags = "SELECT COUNT(*) FROM plan_template_tags"
    before = app_conn.execute(tags).fetchone()[0]
    for _ in range(2):      # running it twice changes nothing more
        result = app.test_cli_runner().invoke(args=["load-plans"])
        assert result.exit_code == 0, result.output
        assert tuple(app_conn.execute(
            "SELECT featured, setup_hours FROM plan_templates WHERE id = 12").fetchone()) == (1, 24)
        assert app_conn.execute(tags).fetchone()[0] == before + 1
    assert app_conn.execute("SELECT plan_template_id FROM actions WHERE id = ?",
                            (action,)).fetchone()[0] == 12
