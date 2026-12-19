-- 004: rules added after the Session 5 health check (to-do items 38 and 129,
-- Carlos, 14 Dec 2026).
--
-- SQLite cannot add a CHECK to an existing table without rebuilding it, and
-- clients and components have other tables depending on them. So each rule is
-- a trigger that refuses the row before it is written (the same way 002 keeps
-- the history and monthly tables append-only).
-- 002_v2.sql and 003 are not edited. PRAGMA user_version = 4 records the run.

BEGIN;

-- Item 38: a store's ROI target must be above zero.
CREATE TRIGGER clients_roi_target_insert BEFORE INSERT ON clients
WHEN NEW.roi_target <= 0
BEGIN SELECT RAISE(ABORT, 'roi_target must be greater than 0'); END;

CREATE TRIGGER clients_roi_target_update BEFORE UPDATE OF roi_target ON clients
WHEN NEW.roi_target <= 0
BEGIN SELECT RAISE(ABORT, 'roi_target must be greater than 0'); END;

-- Item 38: the same stage and discipline lists the actions table checks.
CREATE TRIGGER plan_templates_stage_insert BEFORE INSERT ON plan_templates
WHEN NEW.lifecycle_stage NOT IN
    ('acquisition', 'activation', 'conversion', 'engagement', 'retention',
     'repeat', 'expansion', 'referral', 'reactivation', 'operations')
BEGIN SELECT RAISE(ABORT, 'unknown lifecycle_stage'); END;

CREATE TRIGGER plan_templates_stage_update BEFORE UPDATE OF lifecycle_stage ON plan_templates
WHEN NEW.lifecycle_stage NOT IN
    ('acquisition', 'activation', 'conversion', 'engagement', 'retention',
     'repeat', 'expansion', 'referral', 'reactivation', 'operations')
BEGIN SELECT RAISE(ABORT, 'unknown lifecycle_stage'); END;

CREATE TRIGGER components_lists_insert BEFORE INSERT ON components
BEGIN
    SELECT RAISE(ABORT, 'unknown discipline') WHERE NEW.discipline NOT IN
        ('ecommerce', 'digital_marketing', 'performance_marketing',
         'digital_growth', 'agentic_ai', 'automations');
    SELECT RAISE(ABORT, 'unknown lifecycle_stage') WHERE NEW.lifecycle_stage NOT IN
        ('acquisition', 'activation', 'conversion', 'engagement', 'retention',
         'repeat', 'expansion', 'referral', 'reactivation', 'operations');
END;

CREATE TRIGGER components_lists_update BEFORE UPDATE OF discipline, lifecycle_stage ON components
BEGIN
    SELECT RAISE(ABORT, 'unknown discipline') WHERE NEW.discipline NOT IN
        ('ecommerce', 'digital_marketing', 'performance_marketing',
         'digital_growth', 'agentic_ai', 'automations');
    SELECT RAISE(ABORT, 'unknown lifecycle_stage') WHERE NEW.lifecycle_stage NOT IN
        ('acquisition', 'activation', 'conversion', 'engagement', 'retention',
         'repeat', 'expansion', 'referral', 'reactivation', 'operations');
END;

-- Item 129: history rows name statuses an action can have. The first row of
-- an action has no from_status. (Rows are never updated: 002's triggers.)
CREATE TRIGGER action_history_statuses BEFORE INSERT ON action_history
BEGIN
    SELECT RAISE(ABORT, 'unknown to_status') WHERE NEW.to_status NOT IN
        ('submitted', 'assigned', 'in_review', 'approved', 'closed', 'rejected', 'cancelled');
    SELECT RAISE(ABORT, 'unknown from_status') WHERE NEW.from_status IS NOT NULL
        AND NEW.from_status NOT IN
        ('submitted', 'assigned', 'in_review', 'approved', 'closed', 'rejected', 'cancelled');
END;

PRAGMA user_version = 4;

COMMIT;
