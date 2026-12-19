"""Loading the stores' days after 31 October into a demo database."""

import sys
from pathlib import Path

import db
import measure

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import generate_shop_data  # noqa: E402
import load_shop_feed  # noqa: E402


def test_loading_adds_the_days_once_and_leaves_nothing_for_make(tmp_path):
    path = str(tmp_path / "demo.db")
    conn = db.connect(path, must_exist=False)
    db.create_schema(conn)
    with db.transaction(conn):
        generate_shop_data.generate(conn)
    before = [tuple(r) for r in conn.execute("SELECT * FROM orders ORDER BY id")]

    assert load_shop_feed.load(path, "2026-11-02") == {"accepted": 6}
    assert load_shop_feed.load(path, "2026-11-02") == {"duplicate": 6}

    after = [tuple(r) for r in conn.execute("SELECT * FROM orders ORDER BY id")]
    assert after[: len(before)] == before and len(after) > len(before)
    assert conn.execute("SELECT MAX(date) FROM sessions").fetchone()[0] == "2026-11-02"
    assert conn.execute("SELECT COUNT(*) FROM outbound_events").fetchone()[0] == 0

    # Component results: whole months only, once, and no store figure moves.
    assert load_shop_feed.record_results(conn, "2026-11-29") == []
    assert len(load_shop_feed.record_results(conn, "2026-11-30")) == 2
    assert load_shop_feed.record_results(conn, "2026-11-30") == []
    assert [tuple(r) for r in conn.execute("SELECT * FROM orders ORDER BY id")] == after
    saved = conn.execute("""SELECT cm.measured_benefit_eur, c.* FROM component_months cm
                            JOIN components c ON c.id = cm.component_id
                            WHERE cm.month = '2026-11' AND c.measurement = 'holdout_kept'""")
    row = saved.fetchone()
    assert row["measured_benefit_eur"] == measure.component_benefit_for_month(
        conn, row, "2026-11")[0]
    conn.close()
