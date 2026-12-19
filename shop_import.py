"""Shop data from two CSV files: the way in for any store, without Make.

The files follow the templates in static/ (orders-template.csv, daily-template.csv).
They may come from Excel: separators `,` or `;`, dates as 2026-06-01 or 01/06/2026
(day first), decimals with a point or, in `;` files, a comma.

A pair of files is all or nothing: one bad line and no row is written, and the
person gets the line number and the reason. An empty cost stays missing, never zero.
"""

import csv
import io
import json
import math
import sqlite3
from datetime import date, datetime, timedelta

ORDER_COLUMNS = ("order_id", "date", "customer_code", "new_customer", "channel", "net_revenue",
                 "discount", "product_cost", "shipping_cost", "payment_fee", "refund_date",
                 "refund_amount", "refund_restocked_cost")
DAILY_COLUMNS = ("date", "channel", "sessions", "ad_spend")
MAX_CHARS = 100
MAX_ERRORS_SHOWN = 10
YES, NO = {"yes", "y", "1", "true", "si", "sí"}, {"no", "n", "0", "false"}


class ImportProblem(ValueError):
    """What is wrong with the files, one message per problem."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        shown = problems[:MAX_ERRORS_SHOWN]
        if len(problems) > len(shown):
            shown.append(f"…and {len(problems) - len(shown)} more.")
        self.problems = shown


def read_rows(raw: bytes, columns: tuple[str, ...], name: str) -> tuple[list[tuple], bool]:
    """[(line number, row)] and whether decimals may use a comma."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")       # Excel's older "CSV" format
    header = text.split("\n", 1)[0]
    semicolon = header.count(";") > header.count(",")
    reader = csv.DictReader(io.StringIO(text), delimiter=";" if semicolon else ",")
    found = [(c or "").strip().lower() for c in reader.fieldnames or []]
    missing = [c for c in columns if c not in found]
    if missing:
        raise ImportProblem([f"{name}: missing column{'s' if len(missing) > 1 else ''} "
                             f"{', '.join(missing)}. Start from the template."])
    reader.fieldnames = found
    rows = []
    try:
        for row in reader:
            clean = {c: (row.get(c) or "").strip() for c in columns}
            if any(clean.values()):
                rows.append((reader.line_num, clean))
    except csv.Error as error:
        raise ImportProblem([f"{name}: it is not a readable CSV file ({error})."]) from error
    if not rows:
        raise ImportProblem([f"{name}: the file has no rows."])
    return rows, semicolon


def a_day(value: str, what: str) -> str:
    for pattern in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"{what} must look like 2026-06-30 or 30/06/2026")


def a_number(value: str, what: str, comma: bool, default: float | None = None) -> float | None:
    if not value:
        return default
    if comma and "," in value:
        value = value.replace(".", "").replace(",", ".")
    try:
        number = float(value)
    except ValueError:
        number = math.nan
    if not math.isfinite(number) or number < 0:
        raise ValueError(f"{what} must be a number of 0 or more")
    return number


def a_text(value: str, what: str) -> str:
    if not value:
        raise ValueError(f"{what} is empty")
    if len(value) > MAX_CHARS:
        raise ValueError(f"{what} is longer than {MAX_CHARS} characters")
    return value


def channel(value: str) -> str:
    return a_text(value, "channel").lower().replace(" ", "_")


def read_orders(raw: bytes, client_id: int) -> tuple[list[tuple], list[tuple]]:
    """Rows for `orders` and `refunds`."""
    rows, comma = read_rows(raw, ORDER_COLUMNS, "Orders file")
    orders, refunds, problems, seen = [], [], [], set()
    for line, r in rows:
        try:
            # Two stores may both have an order 1001, and the ids are unique in the app.
            external = f"{client_id}-{a_text(r['order_id'], 'order_id')}"
            if external in seen:
                raise ValueError(f"order_id {r['order_id']} is repeated")
            seen.add(external)
            day = a_day(r["date"], "date")
            customer = a_text(r["customer_code"], "customer_code")
            if "@" in customer:
                raise ValueError("customer_code must be a code, never an email address")
            if r["new_customer"].lower() not in YES | NO:
                raise ValueError("new_customer must be yes or no")
            revenue = a_number(r["net_revenue"], "net_revenue", comma)
            if revenue is None:
                raise ValueError("net_revenue is empty")
            costs = [a_number(r[c], c, comma) for c in ("product_cost", "shipping_cost",
                                                        "payment_fee")]
            orders.append((client_id, external, f"{day}T12:00:00Z", customer,
                           int(r["new_customer"].lower() in YES), channel(r["channel"]), revenue,
                           a_number(r["discount"], "discount", comma, 0.0), *costs))
            amount = a_number(r["refund_amount"], "refund_amount", comma)
            if bool(r["refund_date"]) != (amount is not None):
                raise ValueError("a refund needs both refund_date and refund_amount")
            if amount is not None:
                refunded = a_day(r["refund_date"], "refund_date")
                if refunded < day:
                    raise ValueError("refund_date is before the order")
                refunds.append((external, f"{external}-R", f"{refunded}T12:00:00Z", amount,
                                a_number(r["refund_restocked_cost"], "refund_restocked_cost",
                                         comma, 0.0)))
        except ValueError as error:
            problems.append(f"Orders file, line {line}: {error}.")
    if problems:
        raise ImportProblem(problems)
    return orders, refunds


def read_daily(raw: bytes, client_id: int) -> list[tuple]:
    """(client, day, channel, sessions, ad spend), one per day and channel."""
    rows, comma = read_rows(raw, DAILY_COLUMNS, "Daily file")
    out, problems, seen = [], [], set()
    for line, r in rows:
        try:
            day, where = a_day(r["date"], "date"), channel(r["channel"])
            if (day, where) in seen:
                raise ValueError(f"{where} appears twice on {day}")
            seen.add((day, where))
            visits = a_number(r["sessions"], "sessions", comma)
            spend = a_number(r["ad_spend"], "ad_spend", comma)
            if visits is None or spend is None:
                raise ValueError("sessions and ad_spend are both needed; "
                                 "write 0 if there were none")
            if visits != int(visits):
                raise ValueError("sessions must be a whole number")
            out.append((client_id, day, where, int(visits), spend))
        except ValueError as error:
            problems.append(f"Daily file, line {line}: {error}.")
    if problems:
        raise ImportProblem(problems)
    return out


def check_days(conn: sqlite3.Connection, client_id: int, orders: list[tuple],
               refunds: list[tuple], daily: list[tuple], today: date) -> tuple[str, str]:
    """No gaps: a missing day would look like a fall in sales. Returns first and last day."""
    covered = {row[1] for row in daily}
    first, last = min(covered), max(covered)
    if last >= today.isoformat():
        raise ImportProblem([f"The daily file reaches {last}: load finished days only, "
                             "up to yesterday."])
    day, gaps = date.fromisoformat(first), []
    while day.isoformat() <= last:
        if day.isoformat() not in covered:
            gaps.append(day.isoformat())
        day += timedelta(days=1)
    problems = [f"Daily file: no row for {gap}." for gap in gaps]
    outside = sorted({o[2][:10] for o in orders} - covered)
    problems += [f"Orders on {d}, but the daily file has no row for that day." for d in outside]
    late = sorted({r[2][:10] for r in refunds if r[2][:10] > last})
    problems += [f"A refund on {d} is after the last day of the daily file ({last})."
                 for d in late]
    loaded = conn.execute("SELECT MAX(date) FROM sessions WHERE client_id = ?",
                          (client_id,)).fetchone()[0]
    if loaded:
        expected = (date.fromisoformat(loaded) + timedelta(days=1)).isoformat()
        if first != expected:
            problems.append(f"This store already has data up to {loaded}: the files must "
                            f"start on {expected}, not {first}.")
    if problems:
        raise ImportProblem(problems)
    return first, last


def write(conn: sqlite3.Connection, client_id: int, orders_raw: bytes, daily_raw: bytes,
          today: date) -> dict:
    """Read, check and insert both files. The caller owns the transaction."""
    problems, orders, refunds, daily = [], [], [], []
    try:
        orders, refunds = read_orders(orders_raw, client_id)
    except ImportProblem as error:
        problems += error.problems
    try:
        daily = read_daily(daily_raw, client_id)
    except ImportProblem as error:
        problems += error.problems
    if problems:
        raise ImportProblem(problems)
    first, last = check_days(conn, client_id, orders, refunds, daily, today)
    try:
        conn.executemany(
            """INSERT INTO orders (client_id, external_id, ordered_at, customer_ref,
                   is_new_customer, channel, net_revenue_eur, discount_eur, product_cost_eur,
                   shipping_cost_eur, payment_fee_eur)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", orders)
        conn.executemany(
            """INSERT INTO refunds (order_id, external_id, refunded_at, amount_eur,
                   restocked_cost_eur)
               VALUES ((SELECT id FROM orders WHERE external_id = ?), ?, ?, ?, ?)""", refunds)
        conn.executemany("INSERT INTO sessions (client_id, date, channel, sessions) "
                         "VALUES (?, ?, ?, ?)", [row[:4] for row in daily])
        conn.executemany("INSERT INTO ad_spend (client_id, date, channel, spend_eur) "
                         "VALUES (?, ?, ?, ?)", [(*row[:3], row[4]) for row in daily])
        conn.execute(
            """INSERT INTO automation_events (source, client_id, event_type, external_id, payload,
                   status, parsed_rows, parsed_revenue_eur)
               VALUES ('file_upload', ?, 'shop_data', ?, ?, 'accepted', ?, ?)""",
            (client_id, f"{client_id}:{first}:{last}", json.dumps({"rows": len(orders)}),
             len(orders), round(sum(o[6] for o in orders), 2)))
    except sqlite3.IntegrityError as error:
        raise ImportProblem(["Some of these rows are already in the app: an order_id was "
                             f"loaded before ({error})."]) from error
    return {"orders": len(orders), "refunds": len(refunds), "first": first, "last": last}
