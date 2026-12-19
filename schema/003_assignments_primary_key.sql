-- 003: give assignments a declared primary key (to-do item 34, Carlos, 14 Dec 2026).
--
-- 002_v2.sql is never edited. In 002 the table's key in practice was
-- UNIQUE (action_id, customer_ref); the brief asks every table to declare a
-- primary key. SQLite cannot add one to an existing table, so the table is
-- rebuilt: create the new one, copy every row, drop the old one, rename.
-- Columns, CHECK and the ON DELETE RESTRICT rule are unchanged.
--
-- PRAGMA user_version = 3 records that this file has run. A new database gets
-- it from `flask --app app init-db`; one made before gets it, once, from
-- `flask --app app upgrade-db`.

BEGIN;

CREATE TABLE assignments_new (
    action_id    INTEGER NOT NULL REFERENCES actions (id) ON DELETE RESTRICT,
    customer_ref TEXT NOT NULL,
    "group"      TEXT NOT NULL CHECK ("group" IN ('test', 'control')),
    assigned_at  TEXT NOT NULL,
    PRIMARY KEY (action_id, customer_ref)
);

INSERT INTO assignments_new (action_id, customer_ref, "group", assigned_at)
    SELECT action_id, customer_ref, "group", assigned_at FROM assignments;

DROP TABLE assignments;

ALTER TABLE assignments_new RENAME TO assignments;

PRAGMA user_version = 3;

COMMIT;
