# Section 4 Evidence — Indexes, Views and Recovery

This file separates evidence already present in the repository from measurements
that have not been collected. No production query, backup, or restore drill was
performed for this report.

## Implemented and locally verifiable

- Materialized-view definitions and unique indexes are in
  `apps/scoring/migrations/0002_materialized_views.py`.
- Score snapshots are refreshed by `apps/scoring/tasks.py`; the task behavior is
  covered by the scoring tests.
- `sql/idx_grade_enrollment.sql` compares the grade lookup plan with and
  without `grade_enrollment_idx`. Run it only against a disposable local
  database. The script drops the index inside a transaction, which still
  acquires a lock while it runs.

## Evidence still required

- [TODO: Capture both `EXPLAIN (ANALYZE, BUFFERS)` plans on a disposable local
  database and label the output with its environment and data source.]
- [TODO: Record measured materialized-view refresh timings and the exact local
  dataset used; do not copy timings from an earlier sprint without checking
  that dataset.]
- [TODO: Confirm Railway backup frequency and retention from an authorized
  source. No production backup policy was verified in this workspace.]
- [TODO: If an authorized restore drill is later performed, record the source
  dump, scratch destination, restore command, `rebuild_scores --check` result,
  and follow-up checks. No production restore was performed.]
