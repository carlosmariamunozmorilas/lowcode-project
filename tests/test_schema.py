"""What the schema itself refuses: spec v2 §11 tests 16, 23, 24."""

import sqlite3

import pytest
from conftest import CONSULTANT, LEAD_A, LUNA, add_action


def test_16_history_and_months_refuse_update_and_delete(conn):
    action = add_action(conn)
    conn.execute(
        """INSERT INTO action_history (action_id, to_status, actor_id)
                    VALUES (?, 'submitted', ?)""",
        (action, CONSULTANT),
    )
    for statement in ("UPDATE action_history SET note = 'changed'", "DELETE FROM action_history"):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute(statement)
    conn.execute(
        """INSERT INTO components (id, client_id, name, discipline, lifecycle_stage,
                        benefit_type, measurement, started_on)
                    VALUES (1, ?, 'C', 'automations', 'conversion', 'contribution',
                            'holdout_kept', '2026-07-01')""",
        (LUNA,),
    )
    conn.execute(
        """INSERT INTO component_months (component_id, client_id, month, recorded_by)
                    VALUES (1, ?, '2026-08', ?)""",
        (LUNA, CONSULTANT),
    )
    for statement in (
        "UPDATE component_months SET operating_cost_eur = 1",
        "DELETE FROM component_months",
    ):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute(statement)


@pytest.mark.parametrize(
    "is_service, hashed, automation",
    [
        (0, None, None),  # a person without a password
        (1, "hash", "shop_intake_2"),  # an automation with one
        (1, None, None),  # an automation without a name
        (0, "hash", "named"),  # a person with an automation name
    ],
)
def test_23_schema_refuses_mismatched_accounts(conn, is_service, hashed, automation):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            """INSERT INTO users (email, full_name, password_hash, is_service,
                            automation_name) VALUES ('x@test.example', 'X', ?, ?, ?)""",
            (hashed, is_service, automation),
        )


def test_24_foreign_keys_on_and_nothing_is_deleted(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    add_action(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM clients WHERE id = ?", (LUNA,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM users WHERE id = ?", (CONSULTANT,))


def test_44_a_month_row_must_carry_its_components_client(conn):
    conn.execute(
        """INSERT INTO components (id, client_id, name, discipline, lifecycle_stage,
                        benefit_type, measurement, started_on)
                    VALUES (1, ?, 'C', 'automations', 'conversion', 'contribution',
                            'holdout_kept', '2026-07-01')""",
        (LUNA,),
    )
    with pytest.raises(sqlite3.IntegrityError, match="must match"):
        conn.execute(
            """INSERT INTO component_months (component_id, client_id, month, recorded_by)
                        VALUES (1, 2, '2026-08', ?)""",
            (CONSULTANT,),
        )
    conn.execute(
        """INSERT INTO component_months (component_id, client_id, month, recorded_by)
                    VALUES (1, ?, '2026-08', ?)""",
        (LUNA, CONSULTANT),
    )


def test_reviewer_is_never_requester_or_owner_in_the_schema(conn):
    with pytest.raises(sqlite3.IntegrityError):
        add_action(conn, owner_id=LEAD_A, reviewer_id=LEAD_A)


def test_comparison_must_match_benefit_type_in_the_schema(conn):
    with pytest.raises(sqlite3.IntegrityError):
        add_action(conn, benefit_type="avoided_cost", comparison="holdout")


def test_72_plan_templates_loaded_with_valid_tags(conn):
    assert conn.execute("SELECT COUNT(*) FROM plan_templates").fetchone()[0] == 72
    assert conn.execute("SELECT COUNT(*) FROM plan_templates WHERE featured = 1").fetchone()[0] == 6
    featured = {r[0] for r in conn.execute("SELECT id FROM plan_templates WHERE featured = 1")}
    assert featured == {3, 20, 30, 43, 50, 65}


def _primary_key(conn, table):
    rows = conn.execute(
        "SELECT name FROM pragma_table_info(?) WHERE pk > 0 ORDER BY pk", (table,)
    ).fetchall()
    return [r[0] for r in rows]


def _assign(conn, action_id, customer_ref):
    conn.execute(
        """INSERT INTO assignments (action_id, customer_ref, "group", assigned_at)
           VALUES (?, ?, 'test', '2026-11-01T00:00:00Z')""",
        (action_id, customer_ref),
    )


def test_34_assignments_has_a_declared_primary_key(conn):
    assert _primary_key(conn, "assignments") == ["action_id", "customer_ref"]
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 3
    action_id = add_action(conn)
    _assign(conn, action_id, "C-1")
    with pytest.raises(sqlite3.IntegrityError):
        _assign(conn, action_id, "C-1")


def test_34_migration_003_keeps_the_rows_of_an_older_database(tmp_path, password_hash, monkeypatch):
    from conftest import build

    import db

    old = db.connect(str(tmp_path / "old.db"), must_exist=False)
    monkeypatch.setattr(db, "SCHEMA_FILES", db.SCHEMA_FILES[:1])  # 002 only, as before item 34
    build(old, password_hash)
    monkeypatch.undo()
    action_id = add_action(old)
    _assign(old, action_id, "C-1")
    _assign(old, action_id, "C-2")
    old.commit()
    assert _primary_key(old, "assignments") == []

    assert db.upgrade(old) == ["003_assignments_primary_key.sql"]
    assert _primary_key(old, "assignments") == ["action_id", "customer_ref"]
    rows = old.execute("SELECT customer_ref FROM assignments ORDER BY customer_ref").fetchall()
    assert [r[0] for r in rows] == ["C-1", "C-2"]
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []
    assert db.upgrade(old) == []  # running it again changes nothing
    old.close()
