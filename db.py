"""Database connections.

One connection per request, with foreign keys switched on every time: SQLite
leaves them off by default, and on 28 October a fresh connection let a project
be deleted and left its rows orphaned.
"""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import click
from flask import current_app, g

ROOT = Path(__file__).resolve().parent
# Applied in order to a new database. 002_v2.sql is never edited; a change is a
# new numbered file (AGENTS.md rule 2).
SCHEMA_FILES = (
    ROOT / "schema" / "002_v2.sql",
    ROOT / "schema" / "003_assignments_primary_key.sql",
    ROOT / "schema" / "004_rules_as_triggers.sql",
    ROOT / "schema" / "005_ad_delivery.sql",
    ROOT / "schema" / "006_login_limits.sql",
    ROOT / "schema" / "007_action_costs.sql",
)
TEMPLATES = ROOT / "data" / "plan_templates.json"


def connect(path: str, *, must_exist: bool = True) -> sqlite3.Connection:
    """Open a connection with foreign keys on and rows addressable by name."""
    if must_exist:
        resolved = Path(path).resolve()
        try:
            conn = sqlite3.connect(f"{resolved.as_uri()}?mode=rw", uri=True)
        except sqlite3.OperationalError as error:
            raise RuntimeError(
                f"No database at {resolved}. Create it with: flask --app app init-db"
            ) from error
    else:
        conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    for path in SCHEMA_FILES:
        conn.executescript(path.read_text(encoding="utf-8"))


def upgrade(conn: sqlite3.Connection) -> list[str]:
    """Apply the numbered files an older database is missing; returns their names.

    Each file from 003 on ends by setting PRAGMA user_version to its own number
    (003 -> 3), so a file already applied is skipped and a second run applies
    nothing.
    """
    applied = []
    for path in SCHEMA_FILES[1:]:
        number = int(path.name[:3])
        if conn.execute("PRAGMA user_version").fetchone()[0] < number:
            conn.executescript(path.read_text(encoding="utf-8"))
            applied.append(path.name)
    return applied


def load_plan_templates(conn: sqlite3.Connection) -> int:
    """Load the 72 plans and their tags from data/plan_templates.json.

    Reference data, never edited in the app, so loading again updates each plan
    to the file. Tags are checked against the metric vocabulary and the client
    fields' own values when loaded.
    """
    from lifecycle import METRICS

    allowed = {
        "moves": METRICS,
        "business_model": {"dtc", "b2c", "b2b", "marketplace", "subscription", "omnichannel"},
        "purchase_frequency": {"rare", "occasional", "monthly"},
    }
    data = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    for p in data["plans"]:
        conn.execute(
            """INSERT INTO plan_templates (id, discipline, title, summary, benefit_type,
                   lifecycle_stage, default_window_days, default_post_period_days,
                   default_hurdle_eur, setup_hours, data_fit, featured, source_file)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT (id) DO UPDATE SET
                   discipline = excluded.discipline, title = excluded.title,
                   summary = excluded.summary, benefit_type = excluded.benefit_type,
                   lifecycle_stage = excluded.lifecycle_stage,
                   default_window_days = excluded.default_window_days,
                   default_post_period_days = excluded.default_post_period_days,
                   default_hurdle_eur = excluded.default_hurdle_eur,
                   setup_hours = excluded.setup_hours, data_fit = excluded.data_fit,
                   featured = excluded.featured, source_file = excluded.source_file""",
            (
                p["id"],
                p["discipline"],
                p["title"],
                p["summary"],
                p["benefit_type"],
                p["lifecycle_stage"],
                p["default_window_days"],
                p["default_post_period_days"],
                p["default_hurdle_eur"],
                p["setup_hours"],
                p["data_fit"],
                int(p["featured"]),
                p["source_file"],
            ),
        )
        tags = [("moves", m) for m in p["moves"]] + [(f["kind"], f["value"]) for f in p["fits"]]
        conn.execute("DELETE FROM plan_template_tags WHERE plan_template_id = ?", (p["id"],))
        for kind, value in tags:
            if value not in allowed[kind]:
                raise ValueError(f"plan {p['id']}: '{value}' is not a valid {kind}")
            conn.execute(
                "INSERT INTO plan_template_tags (plan_template_id, kind, value) VALUES (?, ?, ?)",
                (p["id"], kind, value),
            )
    return len(data["plans"])


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(exception=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


@contextmanager
def transaction(conn: sqlite3.Connection):
    """All or nothing: commit on success, roll back on any error."""
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def init_app(app) -> None:
    app.teardown_appcontext(close_db)

    @app.cli.command("init-db")
    def init_db_command():
        """Create a new, empty v2 database. Refuses to overwrite an existing file."""
        path = Path(app.config["DATABASE"])
        if path.exists():
            raise click.ClickException(
                f"{path} already exists; nothing is deleted. Move it away first."
            )
        conn = connect(str(path), must_exist=False)
        with conn:
            create_schema(conn)
            count = load_plan_templates(conn)
        conn.close()
        click.echo(f"Database ready at {path} with {count} plan templates")

    @app.cli.command("upgrade-db")
    def upgrade_db_command():
        """Apply the numbered schema files an existing database is missing."""
        path = app.config["DATABASE"]
        conn = connect(path)
        applied = upgrade(conn)
        conn.close()
        click.echo(f"Applied to {path}: {', '.join(applied)}" if applied else "Nothing to apply")

    @app.cli.command("load-plans")
    def load_plans_command():
        """Bring an existing database's plan templates up to data/plan_templates.json."""
        conn = connect(app.config["DATABASE"])
        with transaction(conn):
            count = load_plan_templates(conn)
        conn.close()
        click.echo(f"{count} plan templates up to date in {app.config['DATABASE']}")
