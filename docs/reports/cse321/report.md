# POlaris — CSE 321 Final Report

**Team POlaris** · Onur Mohamed Haniffa, Fatmanur Demir, Zeynep Uygun · https://github.com/OnurHaniffa/polaris · Live: https://web-production-153e9.up.railway.app

## 1. Introduction

POlaris is a course and program outcome (PO) tracking system for the Acıbadem
University CSE department. Its main data flow is:

**syllabus or assessment weights → learning outcomes → grades → published
scores → student PO profile → cohort and department reports**.

An instructor can upload a syllabus (or import it from the course's OBS page),
review the extracted learning outcomes, assessments and PO weights, bulk-import
grades, and publish an assessment. Teaching assistants can enter draft grades
for the offerings they assist. After publication, the scoring engine calculates
learning-outcome and program-outcome scores. A student sees the resulting
profile, while a department head sees attainment, coverage and completion
summaries.

The data model supports more than one program. To show this, the demo seed can
add a fictional Biomedical Engineering program next to CSE
(`seed_demo --with-bme`), and a head of both programs can switch between them.
Production has only the CSE program.

The implementation uses Django and PostgreSQL as the application and
transactional database, Redis and Celery for task delivery and scheduled work,
OpenAI for syllabus extraction and the Ask POlaris assistant, and an email
backend set by `EMAIL_URL` for reminders and password resets. Production runs
on Railway. Database constraints enforce referential integrity and uniqueness;
application services enforce workflows such as instructor review/apply,
publishing, and stale-change protection.

## 2. System design

### Architecture

![POlaris architecture at v0.12.0](figures/s2-architecture.png)

**Figure 2.1.** Runtime architecture at v0.12.0, the version on production since 27 December.

The browser sends requests to the Django application, which runs on Gunicorn.
WhiteNoise serves static assets and Django renders the server-side pages. The
application reads and writes PostgreSQL through Django ORM transactions, and
uses raw SQL to refresh and read the materialized views. Redis is the Celery
broker. It is also set up as Django's cache, but today only the health check
uses the cache. Celery workers run syllabus extraction, OBS import, score
refresh and export jobs; Celery beat schedules the daily completion reminders
(08:00) and the nightly cleanup of old exports.

Outside services:

- OpenAI receives syllabus text for extraction and Ask POlaris questions, and
  returns structured or conversational output. An instructor reviews every
  extraction before anything is applied.
- Email goes through the backend named in `EMAIL_URL`. Production uses the
  console backend (`consolemail://`), so reminder and password-reset emails are
  written to the server log; no SMTP provider is configured. Development prints
  emails to the console and the tests use Django's in-memory backend.
- OBS: an instructor can paste the address of a course's public page on
  `obs.acibadem.edu.tr`. The importer accepts only HTTPS links to that host,
  does not follow redirects and stops at 2 MB. It turns the page into plain
  text and sends it through the same extraction and review steps as an
  uploaded file.
- Sentry: the production settings start Sentry (Django and Celery
  integrations, no personal data) only when `SENTRY_DSN` is set. It is not set
  on production, so error reporting to Sentry is currently off.
- Railway runs the production container. `scripts/start.sh` applies
  migrations, then starts Gunicorn and a Celery worker with beat in the same
  `web` service, so the worker can read files the website has just saved.
  PostgreSQL and Redis are reached through `DATABASE_URL` and `REDIS_URL`.

The browser never receives database credentials or service API keys. Secrets
are read from environment variables, and demo passwords are not stored in the
repository.

### Class diagram

![Main POlaris models](figures/s2-classes.png)

**Figure 2.2.** The main models and how they relate, drawn from
`apps/*/models.py`. The full graph of every model, generated with
`graph_models`, is in the repository (`docs/reports/cse321/figures/s2-class-diagram.png`).
At 5,060 pixels wide it is too large to print legibly.

## 3. Data model

![POlaris data model](figures/s3-er.png)

**Figure 3.1.** The tables behind grading and scoring, with their keys and
cardinalities. The two score snapshot tables are derived data.

### Operational model

The model is centred on a program, term and course-offering hierarchy:

- `Program` has courses and versioned PO sets.
- `Term` defines a time period and its state: planned, open or closed.
- `Course` belongs to a program and runs as course offerings.
- `CourseOffering` belongs to a course and a term, and has instructors,
  assistants and enrolled students.
- `Enrollment` connects a student to an offering.
- `Assessment` belongs to an offering and records when it was last published.
- `Grade` belongs to an enrollment and an assessment. It holds both the draft
  value (`score`, `is_excused`) and the value students see (`published_score`,
  `published_is_excused`). Publishing copies the draft pair into the published
  pair.
- `LearningOutcome` belongs to an offering. `AssessmentLOWeight` links
  assessments to learning outcomes (a percentage) and `LOPOWeight` links
  learning outcomes to program outcomes (1–5).
- `ProgramOutcomeSet` and `ProgramOutcome` define a versioned set of outcomes
  for a program.

Cross-app foreign keys prevent an offering, grade or outcome row from existing
without its parent. `UniqueConstraint` and `CheckConstraint` definitions protect
the same invariants in the database rather than relying only on Django forms:
for example one grade per assessment and enrollment, no negative scores, and
LO–PO weights between 1 and 5.

### Reporting data

The live grade data is kept in normalised operational tables. The Tier 2
reporting path adds two snapshot tables:

- `StudentLOScore`: one result per enrollment and learning outcome.
- `StudentPOScore`: one result per student and program outcome, either
  cumulative or up to and including a given term.

The snapshot writer (`apps/scoring/snapshots.py`) is the only code that writes
engine results to these tables. In one transaction it upserts the LO rows,
deletes the stale ones, and replaces each affected student's PO rows as a
whole, so a refresh can be repeated safely. Materialized views then aggregate
the PO snapshots and the LO-to-PO weights. Their purpose is to move repeated
dashboard aggregation away from the request-time scoring path.

The reporting layer is shaped like a snowflake:

- Facts: `StudentLOScore` and `StudentPOScore`, the precomputed scores.
- Dimensions: the normalised catalog tables the facts point to, reached through
  chains (a PO through its PO set to the program, an LO through its offering and
  course to the program), plus the student. Cohort is a column on the student's
  program membership, not a table of its own.
- Aggregates: `mv_course_po_coverage` and `mv_po_attainment`.

The operational tables are normalised. The only redundancy is derived data, the
snapshots and the two views, and `rebuild_scores` can recreate all of it.

The views store counts and mean scores, not ratios. The attainment rate is
students attaining divided by students scored, worked out when the report is
read. So counts can be added across cohorts and programs. They cannot be added
across terms: each term row is cumulative up to that term, so the same student
appears in every term.

### Table sizes

The SQL in `sql/table_sizes.sql` reports each public table and materialized
view's row count, column count, data size, index size and total relation size
for the database `psql` is connected to. It only reads. A `\gexec` query runs an
exact `count(*)` for each table and materialized view. Columns are counted from
`pg_attribute`, because `information_schema.columns` does not list
materialized views.

The size part of the script is:

```sql
SELECT c.relname AS table_name,
       pg_size_pretty(pg_relation_size(c.oid)) AS data_size,
       pg_size_pretty(pg_indexes_size(c.oid)) AS index_size,
       pg_size_pretty(pg_total_relation_size(c.oid)) AS total
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relkind IN ('r', 'm')
ORDER BY pg_total_relation_size(c.oid) DESC;
```

We ran the script on production on 27 December (PostgreSQL 18.7). The whole
database is 14.6 MB: 35 tables holding 7,993 rows, plus the two materialized
views (61 and 64 rows, 32 kB each). Every table and view, largest first:

| Table | Rows | Columns | Data | Indexes | Total |
|---|--:|--:|--:|--:|--:|
| `scoring_studentposcore` | 3,524 | 8 | 1.1 MB | 1.3 MB | 2.4 MB |
| `grading_grade` | 1,411 | 10 | 136 kB | 264 kB | 432 kB |
| `scoring_studentloscore` | 1,676 | 6 | 128 kB | 200 kB | 360 kB |
| `catalog_enrollment` | 564 | 5 | 48 kB | 120 kB | 192 kB |
| `accounts_user` | 126 | 11 | 32 kB | 80 kB | 144 kB |
| `accounts_programmembership` | 128 | 5 | 16 kB | 64 kB | 104 kB |
| `django_session` | 33 | 3 | 16 kB | 48 kB | 104 kB |
| `assistant_assistantmessage` | 1 | 10 | 8 kB | 80 kB | 96 kB |
| `core_auditevent` | 2 | 9 | 8 kB | 80 kB | 96 kB |
| `auth_permission` | 120 | 4 | 16 kB | 48 kB | 88 kB |
| `catalog_courseoffering` | 15 | 7 | 8 kB | 80 kB | 88 kB |
| `ingestion_ingestionjob` | 1 | 19 | 8 kB | 48 kB | 80 kB |
| `outcomes_lopoweight` | 89 | 6 | 8 kB | 64 kB | 80 kB |
| `catalog_courseoffering_instructors` | 18 | 3 | 8 kB | 64 kB | 72 kB |
| `catalog_programoutcomeset` | 1 | 5 | 8 kB | 64 kB | 72 kB |
| `outcomes_assessment` | 49 | 10 | 8 kB | 64 kB | 72 kB |
| `outcomes_assessmentloweight` | 94 | 4 | 8 kB | 64 kB | 72 kB |
| `catalog_programoutcome` | 11 | 7 | 8 kB | 48 kB | 64 kB |
| `outcomes_learningoutcome` | 49 | 5 | 8 kB | 48 kB | 64 kB |
| `catalog_course` | 12 | 6 | 8 kB | 48 kB | 56 kB |
| `catalog_program` | 1 | 4 | 8 kB | 48 kB | 56 kB |
| `catalog_term` | 3 | 6 | 8 kB | 48 kB | 56 kB |
| `reports_exportjob` | 0 | 13 | 0 kB | 40 kB | 48 kB |
| `catalog_offeringassistant` | 0 | 5 | 0 kB | 40 kB | 40 kB |
| `django_content_type` | 30 | 3 | 8 kB | 32 kB | 40 kB |
| `reports_reminderlog` | 0 | 6 | 0 kB | 32 kB | 40 kB |
| `reports_transcriptissue` | 0 | 5 | 0 kB | 32 kB | 40 kB |
| `accounts_user_groups` | 0 | 3 | 0 kB | 32 kB | 32 kB |
| `accounts_user_user_permissions` | 0 | 3 | 0 kB | 32 kB | 32 kB |
| `auth_group_permissions` | 0 | 3 | 0 kB | 32 kB | 32 kB |
| `django_admin_log` | 0 | 8 | 0 kB | 24 kB | 32 kB |
| `django_migrations` | 35 | 4 | 8 kB | 16 kB | 32 kB |
| `mv_course_po_coverage (view)` | 61 | 4 | 8 kB | 16 kB | 32 kB |
| `mv_po_attainment (view)` | 64 | 7 | 8 kB | 16 kB | 32 kB |
| `auth_group` | 0 | 2 | 0 kB | 24 kB | 24 kB |
| `reports_completiondeadline` | 0 | 6 | 0 kB | 24 kB | 24 kB |
| `reports_reminderpreference` | 0 | 4 | 0 kB | 16 kB | 16 kB |

Most tables are so small that their indexes are bigger than their data, because
every B-tree needs at least one 8 kB page and Django adds an index for each
foreign key. The exception is `scoring_studentposcore`. Its 3,524 rows take
1.1 MB of data on production, but only 328 kB in a fresh copy restored from the
same dump, and its indexes take 1.3 MB against 472 kB. The snapshot writer
replaces a student's PO rows as a whole on every refresh, so this table has been
rewritten many times. Autovacuum last ran on it on 21 December and there are no
dead rows left, but a plain `VACUUM` only makes freed space reusable inside the
file; it gives back only empty pages at the very end. `VACUUM FULL` would shrink
the table and `REINDEX` the indexes, both under an `ACCESS EXCLUSIVE` lock while
they run. At 2.4 MB this does not matter; on a large deployment the
delete-and-insert pattern would need watching.

## 4. Scalability and fault tolerance

### Indexes

Every index in the database is a B-tree: 135 in total, of which 35 are primary keys, 32 are other unique indexes and 68 are plain. 27 of them cover more than one column, such as `uniq_grade (assessment_id, enrollment_id)`. One is a partial unique index, `one_active_po_set_per_program`, which allows only one active PO set per program (`WHERE is_active`). We use no hash, GIN, GiST or BRIN indexes: every lookup is by equality or range on keys and dates, which B-trees handle.

`sql/idx_grade_enrollment.sql` compares the plan of "all grades of one
student" with and without an index on `grading_grade.enrollment_id`. The query
joins `catalog_enrollment` and filters to the seed student
`elif.yildiz@polaris.test`.

While writing this script we found that `grading_grade` has two identical
B-tree indexes on `enrollment_id`. One is `grade_enrollment_idx`, which we
declared in `Grade.Meta.indexes` for the student profile query. The
other is `grading_grade_enrollment_id_8fc240c9`, which Django creates
automatically for every foreign key. So the named index adds nothing: it takes
disk space and makes every grade insert and update maintain one more index.
Dropping only one of them does not change the plan, because the planner just
uses the other one. The script therefore lists the indexes, runs
`EXPLAIN (ANALYZE, BUFFERS)`, drops both indexes inside a transaction, runs the
same `EXPLAIN` again and rolls back, so the schema is unchanged afterwards.
`DROP INDEX` still holds an `ACCESS EXCLUSIVE` lock on `grading_grade` until
the rollback, so the script sets a short `lock_timeout`.

We compare plans, not just timings. A plan shows whether PostgreSQL uses a
sequential scan or an index, with the actual rows and buffers read. On a small table the planner may pick a
sequential scan even when the index exists. On PostgreSQL 18 the plan without
the enrollment indexes may also use a skip scan on
`uniq_grade (assessment_id, enrollment_id)`; we did not test that on production.

We ran the query three times:

| Database | Grade rows | Plan with the indexes | Plan without | Execution time, with / without |
|---|--:|---|---|---|
| Production, PostgreSQL 18.7 (read-only) | 1,411 | Sequential scan | not run | 0.68 ms / — |
| Restored copy, PostgreSQL 17.12 | 1,411 | Sequential scan | Sequential scan | 0.56 ms / 0.25 ms |
| Scaled copy, grades × 100, PostgreSQL 17.12 | 141,100 | Bitmap index scan | Sequential scan | 0.48 ms / 21.0 ms |

On our real data the index is not used at all. `grading_grade` fits in 17
pages (136 kB), and the planner decides that reading all of them is cheaper
than going through an index. Both plans are the same sequential scan, and the
difference in time is noise. To see the index at work we built a scaled copy
on a laptop: the restored database with every grade inserted 99 more times
(the unique constraint dropped in that copy only), 141,100 rows in 13 MB. There
the planner uses a bitmap index scan on the enrollment index and reads only the
200 matching rows in 0.48 ms. Without the index it reads all 141,100 rows, which
takes 21.0 ms, about 44 times longer. The scaled copy is synthetic, but it shows
the crossover. At today's size the index only costs space and slows writes; at
the department's ten-year size of about 400,000 grades it pays for itself. The
raw plans are in `evidence/`.

The duplicate on `grading_grade` is not the only one.
`enrollment_student_idx`, declared in `Enrollment.Meta.indexes`, is identical to
Django's automatic index on `catalog_enrollment.student_id`. Five automatic
foreign-key indexes are also partly redundant, because another index already
starts with the same column: `offering_id` on enrollments
(`uniq_enrollment`), `assessment_id` on grades (`uniq_grade`), `student_id` and
`program_outcome_id` on PO snapshots (`uniq_po_snapshot`, `po_snapshot_po_idx`)
and `enrollment_id` on LO snapshots (`uniq_lo_snapshot`). Removing the two named
duplicates is one line per model and a migration. We did not change the schema
before the demo, so this is listed as a fix for after the course.

### Materialized views

The migration `apps/scoring/migrations/0002_materialized_views.py` creates:

- `mv_course_po_coverage`, grouped by offering and program outcome.
- `mv_po_attainment`, grouped by program, cohort, term and program outcome.

Each view has a unique index on its group key. The indexes allow
`REFRESH MATERIALIZED VIEW CONCURRENTLY`, which lets existing readers continue
using the previous snapshot while PostgreSQL builds the replacement.

`REFRESH MATERIALIZED VIEW CONCURRENTLY` does not calculate scores. The Python
snapshot writer calculates engine results; SQL only sums or averages stored
numbers. This keeps the scoring rule in one engine and makes the
snapshot-equals-engine test meaningful.

We timed five `REFRESH MATERIALIZED VIEW CONCURRENTLY` runs per view, the
same statement the application runs, on the restored copy (PostgreSQL 17.12):

| View | Rows | First run | Median of runs 2–5 |
|---|--:|--:|--:|
| `mv_course_po_coverage` | 61 | 16.1 ms | 2.6 ms |
| `mv_po_attainment` | 64 | 14.2 ms | 5.0 ms |

The first run is slower because the pages are not in memory yet. Either way a
refresh costs milliseconds, which is why the application refreshes both views
after every publish instead of on a timer. We measured on the copy so that the
experiment wrote nothing to production. The row counts on the copy match
production (see the backup drill below), but the copy has none of production's
bloat, so these timings are a little optimistic.

### Partitioning

`sql/partitioning_sketch.sql` is a discussion-only example for
`grading_grade`. It runs inside a transaction that is rolled back, so it does
not change the live schema. `grading_grade` has no term column, so the sketch
builds a partitioned copy with an extra `term_id` and uses it as a list
partition key. PostgreSQL requires every primary key and unique constraint on a
partitioned table to include the partition key, so the copy's primary key is
`(id, term_id)` and the one-grade-per-assessment-and-enrollment rule becomes
`(assessment_id, enrollment_id, term_id)`. Because an assessment belongs to
exactly one term, this keeps the same rule as long as `term_id` always matches
the assessment's term, which the copy does not enforce. The new primary key also
no longer guarantees that `id` alone is unique. The sketch fills one example partition
and a default partition from the live table and shows partition pruning with
`EXPLAIN`.

No partition is created in the current schema. Following the arithmetic in
our specification, the whole department is about 400 students × 8 courses × 6
assessments ≈ 19,000 grades per term, or about 400,000 over ten years. B-tree
indexes handle that easily, so we do not partition. Partitioning by term would
start to pay off if the whole university (about 15,000 students) used the
system.

### Replication and fault tolerance

PostgreSQL is the system of record. Score snapshots and materialized views are
derived data: `rebuild_scores` rebuilds them from grades and weights, and
`rebuild_scores --check` compares the stored cumulative PO scores with a fresh
engine run without writing anything.

Production runs one PostgreSQL instance on Railway, with no replica. For a
university-wide deployment, our specification plans a streaming replica: the primary
sends its write-ahead log to a hot standby, which can take over if the primary
fails and can answer read-only queries in the meantime. The department
dashboards and exports suit the replica well, because they read snapshot data
that is already derived and may lag by a few seconds. Grade entry, publishing
and the other locked workflows in Section 5 have to stay on the primary. None
of this is built.

#### Backup and restore drill (27 December)

We ran the recovery check on a real dump of production:

1. `pg_dump -Fc --no-owner --no-privileges` inside the Railway Postgres
   container, streamed to a laptop. It took about 2 seconds and produced a
   212 kB compressed archive with data for 35 tables.
2. `pg_restore --exit-on-error` into a new, empty database. It finished in
   0.48 seconds without errors.
3. Row counts compared table by table with production: all 35 tables match,
   7,993 rows in total.
4. `rebuild_scores --check` on the restored database: 0 mismatches. The same
   check on production also reports 0 mismatches.

One caveat: the laptop runs PostgreSQL 17.12 and production runs 18.7.
PostgreSQL does not promise that a dump restores into an older major version.
It worked for our schema, but a real recovery should restore into 18.

Railway's own backups do not protect us. The Postgres service's Backups tab
shows no backup schedule: scheduled backups and point-in-time recovery need the
Pro plan, which we do not have. The only snapshot listed is one Railway took
itself before a security patch on 13 December. The logical dump above is
therefore the backup we really rely on. A nightly `pg_dump`, for example from a
scheduled GitHub Actions workflow that keeps the archive outside Railway, would
close the gap. It is not built.

The application has retry and idempotency behavior for background work:

- Celery uses `acks_late` and `reject_on_worker_lost`.
- Export, PDF and ingestion state lives in database rows, not in Celery results.
- Worker tasks have a time limit and one-task prefetch.
- Syllabus extraction retries with backoff when OpenAI is rate-limited or
  unavailable; the OBS fetch retries on network errors.
- Snapshot refresh is idempotent, so a redelivery can repeat safely.

`section4-evidence.md` lists where each measurement in this section came from.

## 5. Consistency: transactions and isolation levels

Django runs PostgreSQL at its default isolation level, `READ COMMITTED`. Short
writes want the latest committed data, so we keep it and add row locks where two
users could collide. Only exports switch to `REPEATABLE READ`.

| Operation | Transaction | Isolation and locks | Why |
|---|---|---|---|
| Save one grade | `transaction.atomic()` | `READ COMMITTED`; term row `FOR NO KEY UPDATE`, grade row `FOR UPDATE` | Two people editing one cell, or the term closing mid-edit |
| Grade upload apply | `transaction.atomic()` | `READ COMMITTED`; job row `FOR UPDATE` | Apply once, and re-check the dry-run plan against current grades |
| Publish and unpublish | `transaction.atomic()` | `READ COMMITTED`; assessment `FOR UPDATE`, term row `FOR NO KEY UPDATE` | Published values and the audit entry are one change |
| Syllabus apply | `transaction.atomic()` | `READ COMMITTED`; job and offering `FOR UPDATE` | Apply once, never over a course that has grades |
| Term open or close | `transaction.atomic()` | `READ COMMITTED`; term row `FOR UPDATE` | One transition at a time, audited |
| Activate a PO set | `transaction.atomic()` | `READ COMMITTED`; the program's PO sets `FOR UPDATE`, plus the partial unique index | Never two active sets for one program |
| Snapshot rebuild | `transaction.atomic()` | `READ COMMITTED` | Nobody sees a half-written student |
| Transcript issue | `transaction.atomic()` | `READ COMMITTED` | If the PDF fails to render, no verification row is kept |
| Reminder log | savepoint | `READ COMMITTED`; unique constraint, `IntegrityError` caught | Each reminder goes out at most once a day |
| Export generation | `repeatable_read_snapshot()` | `REPEATABLE READ` | All queries of one export see the same snapshot |

The publish service locks the assessment and the open term before calculating
the preview and writing the published values. Tests confirm that the service
issues a PostgreSQL `FOR UPDATE`/`FOR NO KEY UPDATE` lock and that publishing an
invalid or stale operation leaves no partial state.

Grade saves, publish and unpublish all lock the term row with `FOR NO KEY
UPDATE` to check that the term is still open. That lock conflicts with itself,
so every grade write in one term queues on a single row. At department scale
each wait is a few milliseconds; for the whole university it would become a
hotspot, and the open-term check would need a lighter `FOR SHARE` lock, which
still blocks a term from closing underneath a save.

The export service uses a dedicated `repeatable_read_snapshot()` context. It
sets `REPEATABLE READ` when no outer transaction exists. If it is called inside
an existing Django transaction or pytest transaction, the context cannot change
an already-set isolation level, so it uses the surrounding transaction/savepoint
instead.

`REPEATABLE READ` matters for exports that execute several related queries:
each query in the export sees the same committed transaction snapshot. This
avoids a report showing one grade set and an audit or total from a later state.
Writes do not use it; they need current data and take row locks instead.

The locking and rollback behaviour above is covered by the test suite. On the
last CI run before submission (run 52150044219 on `release/v0.12.0`, 27 December) 2,056 tests
passed with 92.22% coverage.

## 6. Teamwork

Who did what, from the merged pull requests:

| Member | CSE 321 responsibility |
|---|---|
| Onur Mohamed Haniffa | Specification, Django architecture, CI/CD and Railway deployment, the Celery worker and beat setup, course setup and grade sheet, bulk grade upload, AI syllabus reader and Ask POlaris; the final SQL scripts, production measurements and backup drill in Sections 3–4 |
| Fatmanur Demir | Roles and permissions, publishing, student reports and the department dashboards, enrollment import, the score snapshot tables and both materialized views (#37), exports, audit history, end-to-end tests, the performance pass, setup cloning, PO transcript and reminders |
| Zeynep Uygun | Data model, migrations, scoring engine, data loading and first seed; teaching assistants, OBS import, Turkish translation, program switching and BME demo seed, Sentry wiring, the stale-state guards and score-refresh fixes, the first draft of this report and its SQL scripts |

The team used the project specification and build guide as the source of truth
for acceptance criteria. Tasks were estimated in story points and merged through
short branches and pull requests. The sprint record is in
`docs/process/velocity.md`, and Section 2 of the CSE 311 report lists the pull
requests behind each person's work.

