# Data model — entity relationship diagram

Brief requirement 1: *at least 3 related tables, each with a primary key and the
foreign keys that link them.* MarketingOps v2 has **18 tables**. The DDL is
[`schema/002_v2.sql`](../../schema/002_v2.sql); every field, type and
constraint is in [`../data-model.md`](../data-model.md), which also holds the
delete rule and the reasons behind it.

The diagram below shows only the keys, so the relationships stay readable. The
keys were read from the schema itself (SQLite's `table_info` and
`foreign_key_list`), not typed by hand, on 2 December 2026.

```mermaid
erDiagram
    users ||--o{ user_roles : "holds"
    users ||--o{ client_assignments : "is assigned"
    clients ||--o{ client_assignments : "is served by"
    plan_templates ||--o{ plan_template_tags : "is tagged"
    clients ||--o{ actions : "has"
    plan_templates |o--o{ actions : "is the template of"
    users ||--o{ actions : "requests (requester_id)"
    users |o--o{ actions : "owns (owner_id)"
    users |o--o{ actions : "reviews (reviewer_id)"
    actions ||--o{ action_history : "changes status"
    users ||--o{ action_history : "acts (actor_id)"
    actions ||--o{ assignments : "splits customers"
    clients ||--o{ components : "runs"
    actions |o--o{ components : "becomes (origin_action_id)"
    components ||--o{ component_months : "is measured monthly"
    clients ||--o{ component_months : "has"
    users ||--o{ component_months : "records (recorded_by)"
    component_months |o--o| component_months : "supersedes"
    clients ||--o{ client_reports : "receives"
    users |o--o{ client_reports : "reviews (reviewed_by)"
    clients ||--o{ orders : "sells"
    orders ||--o{ refunds : "is refunded"
    clients ||--o{ sessions : "gets traffic"
    clients ||--o{ ad_spend : "spends on ads"
    clients |o--o{ automation_events : "receives data"
    clients |o--o{ outbound_events : "is announced"

    users {
        int id PK
        text email "unique"
        text automation_name "unique, service users only"
    }
    user_roles {
        int user_id PK, FK
        text role PK "consultant, lead, admin, service"
    }
    clients {
        int id PK
        text name "unique"
    }
    client_assignments {
        int user_id PK, FK
        int client_id PK, FK
    }
    plan_templates {
        int id PK "1 to 72"
    }
    plan_template_tags {
        int plan_template_id PK, FK
        text kind PK
        text value PK
    }
    actions {
        int id PK
        int client_id FK
        int plan_template_id FK
        int requester_id FK
        int owner_id FK
        int reviewer_id FK
    }
    action_history {
        int id PK
        int action_id FK
        int actor_id FK
    }
    assignments {
        int action_id FK "unique with customer_ref"
        text customer_ref
    }
    components {
        int id PK
        int client_id FK
        int origin_action_id FK
    }
    component_months {
        int id PK
        int component_id FK
        int client_id FK
        int recorded_by FK
        int supersedes_id FK
    }
    client_reports {
        int id PK
        int client_id FK
        int reviewed_by FK
    }
    orders {
        int id PK
        int client_id FK
        text external_id "unique"
    }
    refunds {
        int id PK
        int order_id FK
        text external_id "unique"
    }
    sessions {
        int id PK
        int client_id FK
    }
    ad_spend {
        int id PK
        int client_id FK
    }
    automation_events {
        int id PK
        int client_id FK
    }
    outbound_events {
        int id PK
        int client_id FK
    }
```

## What the diagram is saying

**`clients` is the centre.** Almost every table belongs to one client store:
its actions, its running components, its monthly reports and its (fictional)
shop data. That is what lets the app show each store its own growth system, and
lets [`roles.md`](roles.md) limit each consultant to the stores they are
assigned to.

**`actions` points at `users` three times:** the person who asked for the work,
the person who does it, and the lead named to sign it off. The reviewer is
never the requester or the owner; the schema refuses it with a `CHECK`, and
`lifecycle.py` refuses it again before any write.

**An adopted action becomes a component.** `components.origin_action_id` links
a running part of the growth system back to the test that proved it; a
component can also exist without one (something the store already ran).

**Two tables only ever grow:** `action_history` and `component_months`.
Database triggers abort any `UPDATE` or `DELETE`. A corrected month is a new
row whose `supersedes_id` points at the one it replaces, which is the
self-relationship in the diagram.

**Three tables belong to the automations.** `automation_events` records every
event a Make automation sends, accepted or rejected, with its reason.
`outbound_events` is the outbox: the ids-only announcements the app makes to
Make, written in the same transaction as the change they announce. Shop data
from the intake lands in `orders`, `refunds`, `sessions` and `ad_spend`.

## One table without a declared primary key

`assignments` (which customer is in an action's test or control group) has no
`PRIMARY KEY` clause. Its key in practice is `UNIQUE (action_id, customer_ref)`,
and SQLite gives every row a hidden `rowid`. The brief asks for a primary key on
each table; whether to declare one is an open decision (adding it means a new
numbered migration, since `002_v2.sql` is never edited).

## The delete rule

Every foreign key is `ON DELETE RESTRICT`: a client, user, action or order that
still has rows depending on it cannot be deleted. Clients and users are
deactivated instead, actions are cancelled. The decision and its reason are in
[`../data-model.md`](../data-model.md#the-delete-rule-my-decision-with-my-reason).
