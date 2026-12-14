# Predict, then prove (Session 5, step 7)

Run against a freshly generated demo database (`scripts/generate_shop_data.py`)
with the kit's `tools/sql.py`, which opens a **plain connection with SQLite's
defaults** unless `--fk` is added. The demo database already has good rows:
the stores Luna Home (id 1), Brote Cosmetics and Roble Muebles.

**The predictions are Carlos's, written before anything is run.**

| Test | What is tried | I predict (accept / reject) | What happened | Surprised? Why? |
|---|---|---|---|---|
| A · Duplicate | a second store called *Luna Home* | REJECT | Rejected: `UNIQUE constraint failed: clients.name` | 	No. I expected the duplicate name to be rejected because UNIQUE constraints work independently of foreign key enforcement.|
| B · Breaks a CHECK | a store with a contribution margin of 1.5 (150 %) | REJECT | Rejected: `CHECK constraint failed: contribution_margin > 0 AND contribution_margin <= 1` | No. A contribution margin of 150% violates the defined constraint and could distort profitability and ROI calculations. |
| C · Points at id 999 | an action for store 999, which does not exist | ACCEPT | Accepted: action 9 saved, pointing at store 999 |No. I expected SQLite to accept the action because foreign key enforcement was disabled, even though the client did not exist. |
| C again, with `--fk` | the same action, foreign keys switched on | REJECT | Rejected: `FOREIGN KEY constraint failed` |No. Enabling foreign keys ensures that every action references an existing client, preserving referential integrity. |
| D · Delete rule | delete Luna Home, which has actions and orders (on a copy) | ACCEPT | Accepted: Luna Home deleted; its 6 actions and 6,544 orders stayed, pointing at nothing (`foreign_key_check`: 7,881 broken rows in 8 tables) |	Yes. Although I expected the deletion to succeed, I was surprised that deleting a single client could leave 7,881 orphaned records. |
| D again, with `--fk` | the same delete, foreign keys switched on | REJECT | Rejected: `FOREIGN KEY constraint failed`; Luna Home still there |	No. This confirms why clients should be deactivated rather than deleted, preserving their historical data and relationships.|

Run on 14 December 2026, after the predictions were committed (`c7e1c84`). Full
output: `predict-then-prove-run-2026-12-14.txt`.

## The statements

```sql
-- A
INSERT INTO clients (name, sector, products, audience, main_channels, avg_order_value_eur,
  contribution_margin, purchase_frequency, monthly_budget_eur, roi_target, business_model)
VALUES ('Luna Home', 'Homeware', 'Lamps', 'Buyers', 'Meta', 65, 0.35, 'occasional', 5000, 0.2, 'dtc');

-- B
INSERT INTO clients (name, sector, products, audience, main_channels, avg_order_value_eur,
  contribution_margin, purchase_frequency, monthly_budget_eur, roi_target, business_model)
VALUES ('Margin Test', 'Homeware', 'Lamps', 'Buyers', 'Meta', 65, 1.5, 'occasional', 5000, 0.2, 'dtc');

-- C (then the same with --fk)
INSERT INTO actions (client_id, discipline, title, benefit_type, requester_id)
VALUES (999, 'ecommerce', 'Orphan test', 'contribution', 4);

-- D (on a copy of the database; then the same with --fk)
DELETE FROM clients WHERE id = 1;
```
