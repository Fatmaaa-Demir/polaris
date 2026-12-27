# POlaris 1.0.0 — Release Notes (Draft)

**Status:** Candidate notes only. No release tag or GitHub Release has been
created. The current working changes are unmerged.

## Highlights

- Outcome-based course setup with learning outcomes, assessments, and
  program-outcome mappings.
- Instructor-reviewed syllabus extraction and bulk grade import with
  validation before applying changes.
- Grade publishing, student outcome profiles, and department reporting.
- Course and department exports, audit history, and scheduled background
  processing.
- Role-specific workflows for department heads, instructors, and students.

## Sprint 10 preparation

- S10-01's current local candidate passed the CI-equivalent suite, Ruff lint
  and formatting, Django checks, and the migration check. The four key screen
  captures and a 390px mobile profile capture are local test-fixture data.
- S10-02 has a local-first demo runbook. No Railway production check or backup
  video is claimed.
- S10-03 report drafts and SQL evidence scripts were corrected; final PDFs,
  production measurements, review, and print evidence remain outstanding.
- S10-04 README screenshots and draft release materials are prepared. No merge,
  deployment, tag, or release was performed.

## Verification

- Full local tests: `uv run pytest --cov --cov-report=xml
  --cov-report=term-missing --junitxml=junit.xml` — 1,930 passed, 2 skipped,
  42 deselected (exit 0).
- Both successful test runs used a process-local `DATABASE_URL` override to
  `127.0.0.1:15432`, the local Compose PostgreSQL mapping. No `.env` setting,
  shared database, or production target was changed.
- Coverage: 92.52%; the configured 85% gate passed.
- Skips: both PDF tests require `libgobject-2.0-0`, unavailable on this local
  Windows environment.
- Other local checks: `uv run ruff check . --no-cache`, `uv run ruff format
  --check .`, `uv run python manage.py check`, `uv run python manage.py
  makemigrations --check --dry-run`, and `git diff --check` passed.
- Visual tests: `uv run pytest -m screens -k "department or grade-sheet or
  student-profile or syllabus-review" e2e/test_screens.py` — 5 passed, 27
  deselected. Captures use local fixtures at default browser zoom, not 125%.
- GitHub Actions read-only evidence: CI run #90 succeeded on 24 December for
  `docs/S9-01-cse311-report` (1,926 passed, 42 deselected, 92.62% coverage,
  one WeasyPrint deprecation warning about future HarfBuzz-Subset requirements);
  E2E run #7 succeeded on `develop` on 26 December; CD run #2
  succeeded on `main` on 23 December and recorded a successful deployment
  health smoke test. These are remote commits, not this local candidate.
- GitHub release state: public API returned no published releases; latest
  visible tag is `v0.11.0`. No `v1.0.0` release exists yet.
- Railway: current health/data remain unverified. The CD run's smoke test is
  historical evidence only; do not infer present health from it.

Historical local test results are not current CI or production evidence.

## Known limitations and remaining evidence

- The repository does not document a hosted staging environment; staging
  rotation evidence remains blocked unless the team provides one.
- Current Railway deployment state, production records, and backup retention
  have not been verified for this candidate.
- No production backup or restore drill is claimed. No production reset or
  reseed is required.
- No backup demo video was found or recorded for this candidate.
- CSE 311 and CSE 321 reports remain drafts until their evidence TODOs are
  resolved. Final PDFs are not claimed.
- Production table sizes, local query-plan measurements, GitHub Insights,
  current CI totals, and planning-poker evidence require fresh source evidence.
- The repository does not configure Sentry.
- [TODO: Record the final P3 list and other accepted product limitations after
  team review.]

## Deployment and rollback

The repository's CD workflow runs CI and deploys a push to `main` to Railway.
This describes repository configuration, not a deployment performed for this
candidate.

- Deployment: [TODO: document the approved release commit and verify the
  current Railway deployment procedure before release.]
- Rollback: [TODO: confirm the team's Railway rollback procedure and whether
  database migrations affect rollback safety. Do not invent a rollback command
  or restore production data.]

## Release approval checklist

- [ ] Final review and required team approval.
- [ ] Current CI passes and coverage meets the 85% gate.
- [ ] Documentation and reports are accurate; missing evidence is explicit.
- [ ] Deployment and rollback procedures are confirmed by the authorized
      Railway operator.
- [ ] Explicit approval to merge, deploy, tag, and publish the release.

No tag, push, merge, or deployment is authorized by this draft.
