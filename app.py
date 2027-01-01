"""Scaling v2 — a growth consultancy tool for online stores.

Flask application factory. The rules live in lifecycle.py (workflow), roi.py
(economics) and measure.py (figures from the shop data); the routes only load
data, check access and call them.

    flask --app app init-db          # empty database with the 72 plan templates
    flask --app app load-plans       # existing database: update its plan templates
    python scripts/generate_shop_data.py   # or: the fictional demo database
    flask --app app run
    flask --app app send-announcements   # resend announcements Make has not accepted yet
"""

import os

import click
from flask import Flask, g, render_template
from werkzeug.routing import IntegerConverter

import auth
import config
import db
import outbox
from routes import actions, admin, api, clients, components, imports, reports, review


class RowId(IntegerConverter):
    """A row id in an address. One too large for SQLite cannot exist, so it is a 404."""

    def __init__(self, url_map):
        super().__init__(url_map, max=2**63 - 1)


def create_app(overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    settings = config.load(overrides)
    app.config.from_mapping(settings)
    if settings.get("SECRET_KEY_IS_RANDOM"):
        app.logger.warning("SECRET_KEY is not set; using a random key for this run")

    app.url_map.converters["int"] = RowId
    db.init_app(app)
    auth.init_app(app)
    for module in (clients, imports, actions, review, components, reports, admin, api):
        app.register_blueprint(module.bp)

    app.jinja_env.filters.update(eur=fmt_eur, pct=fmt_pct, num=fmt_num, label=fmt_label,
                                 css_text=fmt_css_text, zip=zip)

    def send_announcements() -> int:
        return outbox.dispatch(
            db.get_db(), app.config["MAKE_WEBHOOKS"], app.config["OUTBOX_SECRET"]
        )

    @app.after_request
    def announce(response):
        # A request that wrote an announcement rings Make's doorbell once its
        # transaction is committed. A failure here never spoils the response:
        # the row stays in the outbox for the next send.
        if g.pop("announce", False) and app.config["MAKE_WEBHOOKS"]:
            try:
                send_announcements()
            except Exception:  # noqa: BLE001 — logged; the outbox keeps the row
                app.logger.exception("could not send announcements to Make")
        return response

    @app.cli.command("send-announcements")
    def send_announcements_command():
        """Send the announcements Make has not accepted yet."""
        with app.app_context():
            click.echo(f"{send_announcements()} announcement(s) delivered")

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="Not found."), 404

    @app.errorhandler(OverflowError)
    def number_too_large(error):
        app.logger.warning("refused a number or date out of range", exc_info=error)
        return render_template("error.html", code=400,
                               message="A number or date in the request is out of range."), 400

    @app.errorhandler(413)
    def too_large(error):
        return render_template("error.html", code=413,
                               message="Those files are too large: 10 MB at most."), 413

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            "error.html", code=403, message=getattr(error, "description", "Not allowed.")
        ), 403

    return app


def fmt_eur(value, decimals: int = 0) -> str:
    if value is None:
        return "—"
    sign = "−" if value < 0 else ""
    return f"{sign}€{abs(value):,.{decimals}f}"


def fmt_pct(value, decimals: int = 1, ratio: bool = True) -> str:
    """A ratio (0.0183) or a percentage (31.2) shown as a percentage."""
    if value is None:
        return "—"
    return f"{value * 100 if ratio else value:.{decimals}f}%"


def fmt_num(value, decimals: int = 0) -> str:
    if value is None:
        return "—"
    return f"{value:,.{decimals}f}"


def fmt_css_text(value: str) -> str:
    """Text for a CSS string: every other character is escaped, so a client's name
    can never end the string or the style block."""
    return "".join(c if c.isalnum() or c == " " else f"\\{ord(c):x} " for c in value)


def fmt_label(value) -> str:
    return "—" if value is None else str(value).replace("_", " ")


if __name__ == "__main__":
    create_app().run(debug=os.environ.get("FLASK_DEBUG") == "1")
