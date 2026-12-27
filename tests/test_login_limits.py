"""Sign-in hardening: password storage at the OWASP minimum (to-do item 132) and a
limit on failed sign-ins (item 125, STRIDE T9)."""

import sqlite3

import pytest
from conftest import ADMIN, CONSULTANT, PASSWORD, login, post
from werkzeug.security import check_password_hash

import auth
import db

EMAIL = f"user{CONSULTANT}@test.example"


def sign_in(client, password):
    client.get("/login")
    with client.session_transaction() as s:
        token = s["csrf"]
    return client.post("/login", data={"csrf_token": token, "email": EMAIL, "password": password})


def counters(app_conn):
    row = app_conn.execute(
        "SELECT failed_logins, locked_until FROM users WHERE id = ?", (CONSULTANT,)
    ).fetchone()
    return row["failed_logins"], row["locked_until"]


# --- item 132: password storage -----------------------------------------------------


def test_new_passwords_use_the_owasp_minimum_for_scrypt():
    # OWASP Password Storage Cheat Sheet: N = 2^17, r = 8, p = 1.
    hashed = auth.hash_password("a-new-password-only-for-this-test")
    assert hashed.startswith("scrypt:131072:8:1$")
    assert check_password_hash(hashed, "a-new-password-only-for-this-test")


def test_a_person_added_by_the_admin_gets_the_owasp_setting(client, app_conn):
    login(client, ADMIN)
    post(
        client,
        "/admin/users",
        {
            "email": "new.person@test.example",
            "full_name": "New Person",
            "password": "twelve-or-more-characters",
            "roles": "consultant",
        },
    )
    row = app_conn.execute(
        "SELECT password_hash FROM users WHERE email = 'new.person@test.example'"
    ).fetchone()
    assert row["password_hash"].startswith("scrypt:131072:8:1$")


# --- item 125: limit on failed sign-ins ---------------------------------------------


def test_five_wrong_passwords_lock_the_account_even_for_the_right_one(client, app_conn):
    for _ in range(auth.MAX_FAILED_LOGINS):
        assert sign_in(client, "wrong").status_code == 401
    assert counters(app_conn)[1] is not None  # locked
    refused = sign_in(client, PASSWORD)
    assert refused.status_code == 429
    assert b"Too many failed sign-ins" in refused.data


def test_the_lock_ends_and_a_right_password_clears_it(client, app_conn):
    for _ in range(auth.MAX_FAILED_LOGINS):
        sign_in(client, "wrong")
    # As if the 15 minutes had passed.
    app_conn.execute(
        "UPDATE users SET locked_until = '2000-01-01T00:00:00Z' WHERE id = ?", (CONSULTANT,)
    )
    app_conn.commit()
    assert sign_in(client, PASSWORD).status_code == 302
    assert counters(app_conn) == (0, None)


def test_a_right_password_resets_the_count(client, app_conn):
    for _ in range(auth.MAX_FAILED_LOGINS - 1):
        sign_in(client, "wrong")
    assert counters(app_conn) == (auth.MAX_FAILED_LOGINS - 1, None)
    assert sign_in(client, PASSWORD).status_code == 302
    assert counters(app_conn) == (0, None)
    assert sign_in(client, "wrong").status_code == 401  # counting starts again, not locked
    assert counters(app_conn) == (1, None)


def test_an_unknown_email_is_refused_without_a_crash(client):
    client.get("/login")
    with client.session_transaction() as s:
        token = s["csrf"]
    response = client.post(
        "/login", data={"csrf_token": token, "email": "nobody@test.example", "password": "x"}
    )
    assert response.status_code == 401


def test_the_database_refuses_a_negative_count(app_conn):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        app_conn.execute("UPDATE users SET failed_logins = -1 WHERE id = ?", (CONSULTANT,))


def test_006_upgrades_an_older_database_once(tmp_path, password_hash, monkeypatch):
    from conftest import build

    old = db.connect(str(tmp_path / "old.db"), must_exist=False)
    monkeypatch.setattr(db, "SCHEMA_FILES", db.SCHEMA_FILES[:4])  # 002 to 005
    build(old, password_hash)
    old.commit()
    monkeypatch.undo()
    assert db.upgrade(old)[0] == "006_login_limits.sql"
    assert old.execute("PRAGMA user_version").fetchone()[0] >= 6
    row = old.execute("SELECT failed_logins, locked_until FROM users WHERE id = 1").fetchone()
    assert tuple(row) == (0, None)  # existing people start with no failures
    assert db.upgrade(old) == []
    old.close()
