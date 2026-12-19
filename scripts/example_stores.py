"""Write the example files for "Load data": four fictional stores, each with one story.

The stories are put there by this script, like the rest of the fictional data: they
show that the app finds what is in the files, not that any action works.

    python scripts/example_stores.py [--out data/example-stores]
"""

import argparse
import csv
import random
import sys
import tempfile
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import generate_shop_data as gen  # noqa: E402

import db  # noqa: E402
from shop_import import DAILY_COLUMNS, ORDER_COLUMNS  # noqa: E402

END = date(2026, 11, 30)
# Sales before the first exported day, left out of the files: a store that has been open
# a while already has customers who come back. Without them the repeat rate falls by itself.
EARLIER_DAYS = 180


@dataclass(frozen=True)
class Example:
    file: str
    store: gen.Store
    start: date
    november: dict                  # what changes in the last month
    excel: bool = False             # ; separators, decimal commas and 30/11/2026
    no_cost_every: int = 0          # leave the product cost empty in one of every N orders


def store(name, sector, aov, margin, frequency, budget, model, sessions, conversion, refunds,
          returning, channels, paid) -> gen.Store:
    return gen.Store(1, "X", name, sector, sector, "Online buyers", ", ".join(channels), aov,
                     margin, frequency, budget, 0.20, model, sessions, conversion, refunds,
                     returning, 5.0, 0.30, channels, paid)


EXAMPLES = (
    Example("shoes", store("Zapatería Ejemplo", "Footwear", 80, 0.45, "occasional", 4000, "b2c",
                           9000, 0.020, 0.05, 0.35, {"meta": .5, "organic": .3, "email": .2},
                           {"meta": 1.0}),
            date(2026, 6, 1), {"conversion": 0.014}),
    Example("coffee", store("Café Ejemplo", "Coffee subscription", 25, 0.55, "monthly", 0,
                            "subscription", 5000, 0.030, 0.02, 0.50,
                            {"organic": .6, "email": .4}, {}),
            date(2026, 8, 1), {"sessions_per_week": 3300}, excel=True),
    Example("bicycles", store("Bicicletas Ejemplo", "Bicycles", 900, 0.22, "rare", 9000, "dtc",
                              7000, 0.005, 0.05, 0.02, {"google_search": .6, "organic": .4},
                              {"google_search": 1.0}),
            date(2026, 6, 1), {"budget": 16000, "refund_rate": 0.16}, no_cost_every=25),
    Example("toys", store("Juguetes Ejemplo", "Toys", 40, 0.40, "occasional", 3000, "omnichannel",
                          8000, 0.022, 0.04, 0.30, {"meta": .4, "organic": .6}, {"meta": 1.0}),
            date(2026, 6, 1), {"conversion": 0.029}),
)


def build(example: Example, seed: int) -> tuple[list[list], list[list]]:
    season, today = dict(gen.SEASON), gen.TODAY
    gen.SEASON.update(dict.fromkeys(range(1, 13), 1.0))
    gen.TODAY = date(2026, 12, 1)
    rng = random.Random(seed)
    with tempfile.TemporaryDirectory() as folder:
        conn = db.connect(str(Path(folder) / "example.db"), must_exist=False)
        try:
            db.create_schema(conn)
            s = example.store
            conn.execute(
                """INSERT INTO clients (id, name, sector, products, audience, main_channels,
                       avg_order_value_eur, contribution_margin, purchase_frequency,
                       monthly_budget_eur, roi_target, business_model)
                   VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (s.name, s.sector, s.products, s.audience, s.main_channels, s.aov, s.margin,
                 s.frequency, s.budget, s.roi_target, s.business_model))
            writer = gen.ShopWriter(conn, s, rng)
            for day in gen.days(example.start - timedelta(days=EARLIER_DAYS), END):
                if day == date(2026, 11, 1):
                    writer.s = replace(s, **example.november)
                gen.daily_traffic(conn, writer, day)
            gen.spread_returning_orders(conn, s, [], random.Random(seed + 1))
            orders = [list(r) for r in conn.execute(
                """SELECT o.external_id, substr(o.ordered_at, 1, 10), o.customer_ref,
                          CASE o.is_new_customer WHEN 1 THEN 'yes' ELSE 'no' END, o.channel,
                          o.net_revenue_eur, o.discount_eur, o.product_cost_eur,
                          o.shipping_cost_eur, o.payment_fee_eur, substr(r.refunded_at, 1, 10),
                          r.amount_eur, r.restocked_cost_eur
                   FROM orders o LEFT JOIN refunds r ON r.order_id = o.id
                   WHERE substr(o.ordered_at, 1, 10) >= ?
                   ORDER BY o.ordered_at, o.id""", (example.start.isoformat(),))]
            daily = [list(r) for r in conn.execute(
                """SELECT s.date, s.channel, s.sessions, COALESCE(a.spend_eur, 0)
                   FROM sessions s LEFT JOIN ad_spend a ON a.date = s.date
                       AND a.channel = s.channel AND a.client_id = s.client_id
                   WHERE s.date >= ?
                   ORDER BY s.date, s.channel""", (example.start.isoformat(),))]
        finally:
            conn.close()
            gen.SEASON.clear()
            gen.SEASON.update(season)
            gen.TODAY = today
    if example.no_cost_every:
        for row in orders[::example.no_cost_every]:
            row[7] = None
    return orders, daily


def save(path: Path, columns: tuple[str, ...], rows: list[list], excel: bool) -> None:
    def cell(value):
        if value is None:
            return ""
        if excel and isinstance(value, float):
            return str(value).replace(".", ",")
        if excel and isinstance(value, str) and len(value) == 10 and value[4] == "-":
            return f"{value[8:]}/{value[5:7]}/{value[:4]}"
        return value

    with open(path, "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, delimiter=";" if excel else ",")
        out.writerow(columns)
        out.writerows([cell(v) for v in row] for row in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(ROOT / "data" / "example-stores"))
    folder = Path(parser.parse_args().out)
    folder.mkdir(parents=True, exist_ok=True)
    for seed, example in enumerate(EXAMPLES, 7):
        orders, daily = build(example, seed)
        save(folder / f"{example.file}-orders.csv", ORDER_COLUMNS, orders, example.excel)
        save(folder / f"{example.file}-daily.csv", DAILY_COLUMNS, daily, example.excel)
        print(f"{example.store.name}: {len(orders)} orders")


if __name__ == "__main__":
    main()
