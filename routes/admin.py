"""Set-up for agency operations: clients, people, roles and assignments.

Admin may read every client and set things up, but has no sign-off bypass and
never closes an action.
"""

import math
import sqlite3

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from auth import hash_password, role_required
from db import get_db, transaction

bp = Blueprint("admin", __name__, url_prefix="/admin")

PERSON_ROLES = ("consultant", "lead", "admin")
CLIENT_TEXT = (
    "name",
    "sector",
    "products",
    "audience",
    "main_channels",
    "purchase_frequency",
    "business_model",
)
CLIENT_NUMBERS = (
    "avg_order_value_eur",
    "contribution_margin",
    "monthly_budget_eur",
    "roi_target",
    "hourly_rate_eur",
)


# What to tell the person when the database refuses a row, by the words in its message.
REFUSALS = {
    "clients.name": "a client with this name already exists",
    "users.email": "a person with this email already exists",
    "avg_order_value_eur": "the average order must be above 0",
    "contribution_margin": "the contribution margin must be above 0 and at most 1",
    "monthly_budget_eur": "the monthly budget must be 0 or more",
    "roi_target": "the ROI target must be above 0",
    "hourly_rate_eur": "the hourly rate must be 0 or more",
    "FOREIGN KEY": "one of the people or clients chosen does not exist",
}


def why_refused(error: Exception) -> str:
    if not isinstance(error, sqlite3.IntegrityError):
        return str(error)
    return next((reason for words, reason in REFUSALS.items() if words in str(error)),
                "one of the values is not allowed")


@bp.route("/clients", methods=["GET", "POST"])
@role_required("admin")
def clients():
    conn, status = get_db(), 200
    if request.method == "POST":
        try:
            values = {k: request.form.get(k, "").strip() for k in CLIENT_TEXT}
            for k in CLIENT_TEXT:
                if not values[k]:
                    raise ValueError(f"{k.replace('_', ' ')} is required")
            for k in CLIENT_NUMBERS:
                # float() accepts "nan" and "inf"; the next line refuses them, as the
                # action form does (item 70, Semgrep S3; tests/test_admin_numbers.py).
                try:
                    values[k] = float(request.form.get(k, ""))  # nosemgrep: nan-injection
                except ValueError:
                    raise ValueError(f"{k.replace('_', ' ')} must be a number") from None
                if not math.isfinite(values[k]):
                    raise ValueError(f"{k.replace('_', ' ')} must be a finite number")
            team = [int(u) for u in request.form.getlist("team") if u.isdigit()]
            with transaction(conn):
                cur = conn.execute(
                    # Item 37: column names only from CLIENT_TEXT/CLIENT_NUMBERS; values via ?.
                    f"INSERT INTO clients ({', '.join(values)}) "  # noqa: S608  # nosec B608
                    f"VALUES ({', '.join('?' for _ in values)})",
                    tuple(values.values()),
                )
                # Only people assigned to a client can load its data and work on it.
                conn.executemany(
                    "INSERT INTO client_assignments (user_id, client_id) VALUES (?, ?)",
                    [(user_id, cur.lastrowid) for user_id in team])
        except (ValueError, sqlite3.IntegrityError) as error:
            flash(f"Not saved: {why_refused(error)}.", "error")
            status = 400
        else:
            flash("Client created.", "success")
            return redirect(url_for("admin.clients"))
    rows = conn.execute("SELECT * FROM clients ORDER BY is_active DESC, name").fetchall()
    people = conn.execute("""SELECT id, full_name FROM users
                             WHERE is_active = 1 AND is_service = 0
                             ORDER BY full_name""").fetchall()
    return render_template("admin_clients.html", clients=rows, people=people,
                           form=request.form), status


@bp.route("/clients/<int:client_id>/active", methods=["POST"])
@role_required("admin")
def client_active(client_id):
    """Deactivate or reactivate: a client is never deleted."""
    active = 1 if request.form.get("active") == "1" else 0
    conn = get_db()
    with transaction(conn):
        cur = conn.execute("UPDATE clients SET is_active = ? WHERE id = ?", (active, client_id))
    if cur.rowcount == 0:
        abort(404)
    flash("Client updated.", "success")
    return redirect(url_for("admin.clients"))


@bp.route("/users", methods=["GET", "POST"])
@role_required("admin")
def users():
    conn, status = get_db(), 200
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        name = request.form.get("full_name", "").strip()
        password = request.form.get("password", "")
        roles = [r for r in request.form.getlist("roles") if r in PERSON_ROLES]
        client_ids = [int(c) for c in request.form.getlist("clients") if c.isdigit()]
        if not email or not name or len(password) < 12 or not roles:
            flash(
                "Not saved: email, name, at least one role and a password of 12 or more "
                "characters are needed.",
                "error",
            )
            status = 400
        else:
            try:
                with transaction(conn):
                    cur = conn.execute(
                        "INSERT INTO users (email, full_name, password_hash) VALUES (?, ?, ?)",
                        (email, name, hash_password(password)),
                    )
                    for role in roles:
                        conn.execute(
                            "INSERT INTO user_roles (user_id, role) VALUES (?, ?)",
                            (cur.lastrowid, role),
                        )
                    for client_id in client_ids:
                        conn.execute(
                            "INSERT INTO client_assignments (user_id, client_id) VALUES (?, ?)",
                            (cur.lastrowid, client_id),
                        )
            except sqlite3.IntegrityError as error:
                flash(f"Not saved: {why_refused(error)}.", "error")
                status = 400
            else:
                flash("Person added.", "success")
                return redirect(url_for("admin.users"))
    people = conn.execute(
        """SELECT u.*, GROUP_CONCAT(DISTINCT r.role) AS roles,
                  (SELECT GROUP_CONCAT(c.name, ', ') FROM client_assignments a
                   JOIN clients c ON c.id = a.client_id WHERE a.user_id = u.id) AS client_names
           FROM users u LEFT JOIN user_roles r ON r.user_id = u.id
           GROUP BY u.id ORDER BY u.is_service, u.full_name"""
    ).fetchall()
    clients = conn.execute(
        "SELECT id, name FROM clients WHERE is_active = 1 ORDER BY name"
    ).fetchall()
    return render_template("admin_users.html", people=people, clients=clients,
                           roles=PERSON_ROLES, form=request.form), status
