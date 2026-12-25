# Polaris — CSE 321 Final Report (Draft)

> Note: Table row counts and sizes in this draft reflect staging numbers and are labelled accordingly until S10-02 production reseed evidence is attached.

## 1. System Overview & Context
- Owner: Person B
- Scope: Acıbadem CSE/BME OBE tracking system on Django, PostgreSQL, Redis, and Celery.

## 2. Architecture & Class Diagrams
- Owner: Person A
- Figures: `figures/s2-class-diagram.png` (generated via `graph_models`), updated architecture diagram with Celery beat, Sentry, Claude API, SMTP, and OBS labels.

## 3. Data Model, Schema & Sizes
- Owner: Person A
- SQL source: `sql/table_sizes.sql`
- Operational tables (3NF) vs. reporting star schema (`StudentLOScore`, `StudentPOScore`, `ExportJob`, `TranscriptIssue`, reminder models, `OfferingAssistant`).

## 4. Indexes, Views, Partitioning, Replication & Fault Tolerance
- Owner: Person A
- SQL sources: `sql/idx_grade_enrollment.sql`, `sql/partitioning_sketch.sql`
- Evidence notes: `section4-evidence.md` (S8-02 materialized view timings, Celery retries, `acks_late`, Docker health checks, restore drill).

## 5. Transactions & Isolation Levels
- Owner: Person B
- Proof tests and `READ COMMITTED` + `SELECT ... FOR UPDATE` vs. `REPEATABLE READ` export rationale.

## 6. Process & Team Evidence
- Owner: Person C (reusing CSE 311 Section 2 data)
