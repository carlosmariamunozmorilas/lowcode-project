-- 006: a limit on failed sign-ins, to-do item 125 (STRIDE T9; Carlos, 14 Dec 2026).
--
-- Each person's run of wrong passwords is counted on their own users row. After
-- five in a row the account is locked for 15 minutes (auth.py), even for the right
-- password; a right password clears the count. No new table and no new link to
-- another table, so no delete rule is needed. 002 to 005 are not edited.
-- PRAGMA user_version = 6 records the run.

BEGIN;

ALTER TABLE users ADD COLUMN failed_logins INTEGER NOT NULL DEFAULT 0
    CHECK (failed_logins >= 0);
-- UTC, YYYY-MM-DDTHH:MM:SSZ; empty when the account is not locked.
ALTER TABLE users ADD COLUMN locked_until TEXT;

PRAGMA user_version = 6;

COMMIT;
