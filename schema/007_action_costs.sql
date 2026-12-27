-- 007: an action's costs, separated by kind, to-do item 163 (Carlos, 27 Dec 2026).
--
-- One amount for setup and one for the pilot become four each: tools and
-- software (AI included), advertising, outside suppliers and other. Every
-- amount, and the team's hours, may be empty: NULL means "not known", 0 means
-- "no cost". Before, an empty box was saved as 0.
--
-- setup_cost_eur and operating_cost_eur keep their names but are now totals the
-- database works out itself: with one amount missing, the total is NULL, never
-- a smaller number. An action measured on one channel already has that
-- channel's ad spend taken out of its result, so its advertising boxes hold no
-- amount and the total does not wait for them.
--
-- Existing rows: the old amount goes to "other" and the rest to 0, so no total
-- changes. In a draft (submitted or assigned) an old 0 becomes empty, because
-- nobody can tell whether it meant "no cost" or "not filled in".
-- No new table and no new link, so no delete rule is needed. 002 to 006 are not
-- edited. PRAGMA user_version = 7 records the run.

BEGIN;

ALTER TABLE actions ADD COLUMN setup_tools_eur REAL CHECK (setup_tools_eur >= 0);
ALTER TABLE actions ADD COLUMN setup_ads_eur REAL
    CHECK (setup_ads_eur >= 0 AND (scope_channel IS NULL OR setup_ads_eur = 0));
ALTER TABLE actions ADD COLUMN setup_suppliers_eur REAL CHECK (setup_suppliers_eur >= 0);
ALTER TABLE actions ADD COLUMN setup_other_eur REAL CHECK (setup_other_eur >= 0);
ALTER TABLE actions ADD COLUMN pilot_tools_eur REAL CHECK (pilot_tools_eur >= 0);
ALTER TABLE actions ADD COLUMN pilot_ads_eur REAL
    CHECK (pilot_ads_eur >= 0 AND (scope_channel IS NULL OR pilot_ads_eur = 0));
ALTER TABLE actions ADD COLUMN pilot_suppliers_eur REAL CHECK (pilot_suppliers_eur >= 0);
ALTER TABLE actions ADD COLUMN pilot_other_eur REAL CHECK (pilot_other_eur >= 0);
-- The hours were NOT NULL; SQLite cannot lift that, so each gets a new column
-- that takes the old name below.
ALTER TABLE actions ADD COLUMN new_setup_hours REAL CHECK (new_setup_hours >= 0);
ALTER TABLE actions ADD COLUMN new_operating_hours REAL CHECK (new_operating_hours >= 0);

UPDATE actions SET
    setup_tools_eur = 0, setup_ads_eur = 0, setup_suppliers_eur = 0,
    setup_other_eur = setup_cost_eur, new_setup_hours = setup_hours,
    pilot_tools_eur = 0, pilot_ads_eur = 0, pilot_suppliers_eur = 0,
    pilot_other_eur = operating_cost_eur, new_operating_hours = operating_hours;

UPDATE actions SET setup_tools_eur = NULL, setup_ads_eur = NULL,
    setup_suppliers_eur = NULL, setup_other_eur = NULL
WHERE status IN ('submitted', 'assigned') AND setup_cost_eur = 0;
UPDATE actions SET pilot_tools_eur = NULL, pilot_ads_eur = NULL,
    pilot_suppliers_eur = NULL, pilot_other_eur = NULL
WHERE status IN ('submitted', 'assigned') AND operating_cost_eur = 0;
UPDATE actions SET new_setup_hours = NULL
WHERE status IN ('submitted', 'assigned') AND setup_hours = 0;
UPDATE actions SET new_operating_hours = NULL
WHERE status IN ('submitted', 'assigned') AND operating_hours = 0;

ALTER TABLE actions DROP COLUMN setup_hours;
ALTER TABLE actions DROP COLUMN operating_hours;
ALTER TABLE actions RENAME COLUMN new_setup_hours TO setup_hours;
ALTER TABLE actions RENAME COLUMN new_operating_hours TO operating_hours;

ALTER TABLE actions DROP COLUMN setup_cost_eur;
ALTER TABLE actions DROP COLUMN operating_cost_eur;
ALTER TABLE actions ADD COLUMN setup_cost_eur REAL GENERATED ALWAYS AS (
    setup_tools_eur + CASE WHEN scope_channel IS NULL THEN setup_ads_eur ELSE 0 END
    + setup_suppliers_eur + setup_other_eur) VIRTUAL;
ALTER TABLE actions ADD COLUMN operating_cost_eur REAL GENERATED ALWAYS AS (
    pilot_tools_eur + CASE WHEN scope_channel IS NULL THEN pilot_ads_eur ELSE 0 END
    + pilot_suppliers_eur + pilot_other_eur) VIRTUAL;

PRAGMA user_version = 7;

COMMIT;
