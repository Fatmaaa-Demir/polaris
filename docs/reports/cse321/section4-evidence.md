# Section 4 Evidence — Plans, Timings & Fault Tolerance

- Materialized view before/after timings (carry over from S8-02).
- Index `EXPLAIN (ANALYZE, BUFFERS)` outputs (`sql/idx_grade_enrollment.sql`).
- Restore drill log: nightly `pg_dump` -> scratch DB -> `rebuild_scores --check`.
