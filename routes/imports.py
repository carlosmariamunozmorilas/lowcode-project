"""Loading a store's data from the two CSV templates."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

import measure
import shop_import
from auth import get_client, login_required, today
from db import get_db, transaction
from routes.clients import available_months

bp = Blueprint("imports", __name__)


class CheckOnly(Exception):
    """Undoes the rows written to check the files."""


@bp.route("/clients/<int:client_id>/import", methods=["GET", "POST"])
@login_required
def upload(client_id):
    client = get_client(client_id, write=True)
    if request.method == "GET":
        return render_template("import.html", client=client)
    files = [request.files.get(name) for name in ("orders", "daily")]
    if not all(f and f.filename for f in files):
        flash("Choose both files.", "error")
        return render_template("import.html", client=client), 400
    conn = get_db()
    result, months = {}, []
    try:
        with transaction(conn):
            result = shop_import.write(conn, client_id, *(f.read() for f in files), today())
            # Rated inside the transaction, so a check shows exactly what a load would give.
            for month in available_months(client_id):
                reason = measure.why_not_rated(conn, client_id, month)
                rated = measure.ratings(conn, client_id, month)
                months.append({"month": month, "reason": reason,
                               "rated": sum(r.level is not None for r in rated),
                               "thin": [r for r in rated if r.low_confidence],
                               "missing": [r for r in rated if r.level is None]})
            if request.form.get("step") != "load":
                raise CheckOnly
    except CheckOnly:
        return render_template("import.html", client=client, result=result, checked=months)
    except shop_import.ImportProblem as error:
        return render_template("import.html", client=client, problems=error.problems), 400
    flash(f"Loaded {result['orders']:,} orders, from {result['first']} to {result['last']}.",
          "success")
    return redirect(url_for("clients.plan", client_id=client_id))
