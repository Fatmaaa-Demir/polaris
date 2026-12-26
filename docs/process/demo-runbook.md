# Final Demo Runbook

**Status:** local preparation only. Production was not checked.

This runbook preserves the existing Railway database. The team confirmed that a
production seed reset is unnecessary. Do not run `seed_demo --reset`, restore a
dump over production, or otherwise replace production records for Sprint 10.
No Railway operation or production-data check was performed while preparing
this document.

## 1. Entry point and access

- Production URL recorded in the repository: <https://web-production-153e9.up.railway.app>.
- Use only team-issued persona accounts and obtain credentials through the
  team's approved private channel. Never put passwords, tokens, or database
  connection details in this runbook, a report, or Git.
- The presence and current state of each production persona, course, grade,
  and report have not been verified here. Select existing records only after
  an authorized read-only preflight.

## 2. Read-only preflight

When the team explicitly authorizes production viewing, confirm the URL is
reachable and check the health endpoint:

```powershell
(Invoke-WebRequest -Uri "https://web-production-153e9.up.railway.app/healthz").StatusCode
```

Expected response: HTTP `200`. This check does not verify login, the current
release commit, database contents, or background workers. Record only what was
actually observed and when. If production viewing is not authorized, skip this
section and report the limitation.

Before the demonstration, identify existing accounts and records for each
persona from the application UI. Do not create, edit, publish, upload, export,
or delete production records as part of this verification.

## 3. Read-only demonstration sequence

Use the existing records confirmed in preflight; do not assume a particular
account, offering, term, or score is present.

1. **Introduction:** explain the course-outcome tracking problem and show the
   syllabus/grades-to-LO/PO scoring chain.
2. **Head:** show the department dashboard, current filters, attainment, and
   coverage for the selected existing term/cohort.
3. **Instructor:** open an existing offering and show its setup, mapping,
   grade sheet, and published results without changing them.
4. **Student:** open the approved demo student's profile and explain the
   displayed PO results using the current application data. Do not quote a
   fixed score unless it was verified during preflight.
5. **History and reporting:** show existing audit history and any already
   available report. Generating an export may create a database job; perform
   that workflow in the local environment unless the team separately approves
   the production write.

If a page or record is unavailable, state that it was not verified. Do not
repair production data during the demonstration.

## 4. Local workflow for write-based features

Syllabus application, grade upload confirmation, grade publishing, and export
generation write records or create job rows. Demonstrate those steps against a
disposable local test environment, not Railway production.

The browser golden-path tests use the isolated Django test database and do not
use production credentials or the real OpenAI API:

```powershell
uv run pytest -m e2e
```

To confirm the ordinary local services and application configuration:

```powershell
docker compose ps
uv run python manage.py check
```

Use the project's local `.env` and Compose port mappings. Before any manual
seed or database experiment, verify that `DATABASE_URL` points to a newly
created disposable local database. Never point a local seed or restore command
at a Railway URL.

## 5. Backup-video fallback

No backup video was found in the repository, and this runbook does not claim
that a video exists on a laptop, USB drive, or team storage.

If a video is recorded, use only approved demo data, close unrelated tabs, and
disable desktop notifications. Test-play the actual file from the USB drive on
a second computer; record its real locations and verification result in the
team's evidence log. If no video is available, use the local golden-path
workflow as the fallback and disclose that production was not rehearsed.

## 6. CSE 321 data evidence

The `psql` script [table_sizes.sql](../reports/cse321/sql/table_sizes.sql)
collects row and relation-size data for the database to which it connects. It
has not been run against production. The existing `.out` files are empty and
are not evidence.

If an authorized, read-only production query is later approved, use the
current database as-is; do not reseed it. Keep connection details out of the
output. Otherwise, run the script only against a disposable local database and
label the output **LOCAL**. The index comparison script
[idx_grade_enrollment.sql](../reports/cse321/sql/idx_grade_enrollment.sql)
drops an index temporarily and must be run only against a disposable local
database, never production or shared staging.

## 7. Remaining evidence

- [TODO: Confirm production URL health and the current release commit, if
  authorized.]
- [TODO: Verify which existing production personas and records are suitable
  for a read-only demo; do not create or alter them.]
- [TODO: Record the actual local or approved demo video path and USB playback
  check only after recording and testing the file.]
- [TODO: Capture production table-size evidence only if explicitly authorized;
  otherwise retain a clearly labeled local result and state that production
  values were not verified.]
- [TODO: Finish and print both reports after evidence and renderer
  availability are confirmed.]
