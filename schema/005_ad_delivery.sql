-- 005: ad delivery, to-do item 130 (E2 in docs/metric-templates.md; Carlos,
-- 13 and 14 Dec 2026).
--
-- Four figures the ad platform reports per channel and day, next to the spend
-- already there. Each may be missing (NULL): a store that does not send them
-- keeps working, and a missing figure is never read as zero. SQLite can add a
-- column with a CHECK without rebuilding the table; existing rows get NULL.
-- 002, 003 and 004 are not edited. PRAGMA user_version = 5 records the run.

BEGIN;

ALTER TABLE ad_spend ADD COLUMN impressions INTEGER CHECK (impressions >= 0);
ALTER TABLE ad_spend ADD COLUMN clicks INTEGER CHECK (clicks >= 0);
-- What the platform claims; compared with the store's own orders, never used as a result.
ALTER TABLE ad_spend ADD COLUMN platform_purchases INTEGER CHECK (platform_purchases >= 0);
ALTER TABLE ad_spend ADD COLUMN platform_revenue_eur REAL CHECK (platform_revenue_eur >= 0);

PRAGMA user_version = 5;

COMMIT;
