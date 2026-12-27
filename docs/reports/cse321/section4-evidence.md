# Sections 3 and 4: where the numbers come from

All measurements were taken on 27 December 2026. The raw outputs are in
`evidence/`.

| Measurement | Where it ran | How | Raw output |
|---|---|---|---|
| Table sizes and row counts | Production, PostgreSQL 18.7, read-only catalog queries | the size query from `sql/table_sizes.sql` and one `count(*)` per table, through `railway ssh` | `table-sizes-production.tsv`, `row-counts-production-vs-restored.tsv` |
| Dead rows and last autovacuum | Production, read-only | `pg_stat_user_tables` | `vacuum-stats-production.tsv` |
| Grade lookup plan with the indexes | Production, read-only session | `EXPLAIN (ANALYZE, BUFFERS)` from `sql/idx_grade_enrollment.sql` | `plan-production-pg18.txt` |
| Plans with and without the enrollment indexes | Restored copy, PostgreSQL 17.12 | `sql/idx_grade_enrollment.sql` (drops both indexes inside a transaction, then rolls back) | `plans-restored-copy-pg17.txt` |
| The same at 100× the grades | Scaled local copy (141,100 grade rows, synthetic) | same script | `plans-scaled-copy-pg17.txt` |
| Materialized-view refresh timings | Restored copy, PostgreSQL 17.12 | 5 × `REFRESH MATERIALIZED VIEW CONCURRENTLY` per view | `mv-refresh-timings-pg17.txt` |
| Backup and restore drill | Production → local copy | `pg_dump -Fc` in the Railway Postgres container, `pg_restore --exit-on-error`, row counts per table, `rebuild_scores --check` | `row-counts-production-vs-restored.tsv` (all 35 tables equal); `rebuild_scores --check`: 0 mismatches on the copy and on production |
| Railway backups | Railway dashboard, Postgres → Backups | read | no schedule (Pro plan needed); one platform snapshot on 13 Dec |

Production was only read. Every experiment that changes the schema ran on a
local copy.
