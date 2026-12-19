"""Load the fictional stores' days after 31 October 2026 into a demo database.

Sends data/shop-feed-2026-11-to-2027-01.csv (made by export_shop_feed.py) through
the app's own intake, POST /api/events, so every check and control total applies.
Days already loaded are recognised and left as they are. Nothing reaches Make: no
webhook is used, and the announcements this load writes are taken out again, or
the next change in the app would send them all.

For each whole month it also records the results of Luna Home's two components.
The store's figures do not change: existing email orders are assigned to the cart
flow's test or control group, with the generator's own settings, and the app
measures the benefit. Honesty rule, as in the generator: the effect is put there
by this script.

    python scripts/load_shop_feed.py [--database PATH] [--until 2026-12-31]
"""

import argparse
import csv
import hashlib
import hmac
import json
import os
import random
import secrets
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import db  # noqa: E402
import measure  # noqa: E402
from app import create_app  # noqa: E402

FEED = ROOT / "data" / "shop-feed-2026-11-to-2027-01.csv"
PARTS = ("orders", "refunds", "sessions", "ad_spend")
RESULT_MONTHS = ("2026-11", "2026-12", "2027-01")
# The running cart flow, as in generate_shop_data.py: 90% of abandoners get the
# emails; 16% of them buy, against 5% of the control group.
TEST_SHARE, TEST_BUYS, CONTROL_BUYS = 0.9, 0.16, 0.05
RESULT_SEED = 20261219


def load(database: str, until: str, feed: Path = FEED) -> Counter:
    """Send every store-day up to `until`; stop at the first one the app rejects."""
    key = secrets.token_hex(32)  # signs this run only
    app = create_app({"DATABASE": database, "SECRET_KEY": key, "MAKE_WEBHOOKS": {},
                      "AUTOMATION_SECRETS": {"shop_intake": key}})
    conn = db.connect(database)
    last_before = conn.execute("SELECT COALESCE(MAX(id), 0) FROM outbound_events").fetchone()[0]
    done = Counter()
    try:
        with open(feed, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row["date"] > until:
                    continue
                body = json.dumps({
                    "event_type": "shop_data", "external_id": row["external_id"],
                    "client_id": int(row["client_id"]),
                    "expected_rows": int(row["expected_rows"]),
                    "expected_revenue_eur": float(row["expected_revenue_eur"]),
                    **{part: json.loads(row[f"{part}_json"]) for part in PARTS},
                }).encode()
                signature = hmac.new(key.encode(), body, hashlib.sha256).hexdigest()
                answer = app.test_client().post("/api/events", data=body, headers={
                    "X-Automation": "shop_intake", "X-Signature": signature})
                if answer.status_code not in (200, 201):
                    raise SystemExit(f"{row['external_id']}: {answer.get_json()}")
                done[answer.get_json()["status"]] += 1
    finally:
        with db.transaction(conn):
            conn.execute("DELETE FROM outbound_events WHERE id > ? AND event_type = 'data.loaded'",
                         (last_before,))
        conn.close()
    return done


def assign_abandoners(conn, action_id: int, client_id: int, month: str) -> None:
    """The month's abandoners: those who bought by email, and those who did not buy."""
    rng = random.Random(RESULT_SEED + int(month.replace("-", "")))
    start, end = measure.month_range(month)
    buyers = conn.execute(
        """SELECT customer_ref, MIN(substr(ordered_at, 1, 10)) AS day FROM orders
           WHERE client_id = ? AND channel = 'email' AND substr(ordered_at, 1, 10) BETWEEN ? AND ?
             AND customer_ref NOT IN (SELECT customer_ref FROM assignments WHERE action_id = ?)
           GROUP BY customer_ref ORDER BY day, customer_ref""",
        (client_id, start, end, action_id)).fetchall()
    control_share = 1 - TEST_SHARE
    buy_rate = TEST_SHARE * TEST_BUYS + control_share * CONTROL_BUYS
    others = round(len(buyers) / buy_rate) - len(buyers)
    last_day = measure.days_between(start, end) - 1
    people = [(b["customer_ref"], max(start, measure.shift(b["day"], -rng.randint(0, 6))),
               control_share * CONTROL_BUYS / buy_rate) for b in buyers]
    people += [(f"C-LA{month.replace('-', '')}{n:04d}",
                measure.shift(start, rng.randint(0, last_day)),
                control_share * (1 - CONTROL_BUYS) / (1 - buy_rate)) for n in range(1, others + 1)]
    conn.executemany(
        """INSERT INTO assignments (action_id, customer_ref, "group", assigned_at)
           VALUES (?, ?, ?, ?)""",
        [(action_id, ref, "control" if rng.random() < in_control else "test", f"{day}T12:00:00Z")
         for ref, day, in_control in people])


def record_results(conn, until: str) -> list[str]:
    """Luna Home's component results for each whole month up to `until`, once."""
    recorded = []
    for month in RESULT_MONTHS:
        end = measure.month_range(month)[1]
        for c in conn.execute("""SELECT * FROM components WHERE status = 'running' AND benefit_key
                                 IN ('luna:cart_recovery', 'luna:reporting_cost')""").fetchall():
            if end > until or conn.execute(
                    "SELECT 1 FROM component_months WHERE component_id = ? AND month = ?",
                    (c["id"], month)).fetchone():
                continue
            with db.transaction(conn):
                # cost, hours, benefit, confidence, runs, failed, hours freed, recorded by
                figures = (60, 4, 650, "documented", 4, 0, 10, 2)
                if c["benefit_key"] == "luna:cart_recovery":
                    assign_abandoners(conn, c["origin_action_id"], c["client_id"], month)
                    benefit, confidence = measure.component_benefit_for_month(conn, c, month)
                    figures = (120, 6, benefit, confidence, int(end[-2:]), 1, 3, 5)
                conn.execute(
                    """INSERT INTO component_months (component_id, client_id, month,
                           benefit_key, created_at, operating_cost_eur, operating_hours,
                           measured_benefit_eur, confidence, runs, failed_runs, hours_freed,
                           recorded_by)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (c["id"], c["client_id"], month, c["benefit_key"], f"{end}T18:00:00Z",
                     *figures))
            recorded.append(f"{month} {c['name']}")
    return recorded


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--database", default=os.environ.get("DATABASE_PATH", str(ROOT / "marketingops_v2.db")))
    parser.add_argument("--until", default="2026-12-31")
    args = parser.parse_args()
    print(f"Store-days up to {args.until}: {dict(load(args.database, args.until))}")
    conn = db.connect(args.database)
    print(f"Component results recorded: {record_results(conn, args.until) or 'none new'}")
    conn.close()


if __name__ == "__main__":
    main()
