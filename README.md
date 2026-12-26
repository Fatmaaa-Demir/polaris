# POlaris

POlaris is an outcome-based education tracking system for CSE and BME programs.
It turns syllabus setup, grades and learning-outcome weights into published
student and department Program Outcome (PO) results.

**Live demo:** https://web-production-153e9.up.railway.app

The URL is recorded in the repository; current production health was not
verified during this local QA review.

Demo persona logins are available on request. They are not stored in this
repository.

## Features

### Baseline

- Role-based accounts for heads, instructors and students
- Programs, terms, courses, offerings and enrollments
- Learning-outcome and PO weight grids
- Grade entry and publish/unpublish workflow
- Student PO profiles and department dashboards

### Tier 1

- AI-assisted syllabus extraction with instructor review
- Bulk grade upload with a dry run and confirm step
- Assessment coverage and attainment views
- Course and department exports
- Audit history and password reset

### Tier 2

- Clone a previous term's course setup
- PO transcript PDF with a public verification link
- Completion tracking and scheduled reminder emails
- Precomputed student scores and reporting materialized views
- Turkish and second-program support

## How it works

```text
Syllabus/grade data
  -> Learning outcomes and assessment weights
  -> Draft grades
  -> Publish
  -> Scoring engine
  -> Student LO and PO scores
  -> Snapshot tables and materialized views
  -> Student profiles and department reports
```

![POlaris architecture](docs/diagrams/architecture.png)

The following captures use the isolated local demo fixture, not production
records. They were taken at the default browser zoom in a 1440 CSS-pixel
viewport; the separate 390-pixel student view is included for a mobile layout
check. They do not satisfy the sprint plan's separate 125%-zoom print check.

| Grade sheet | Syllabus review |
|---|---|
| ![Local demo grade sheet](docs/screenshots/grade-sheet.png) | ![Local demo syllabus review](docs/screenshots/syllabus-review.png) |

| Student profile | Department dashboard |
|---|---|
| ![Local demo student profile](docs/screenshots/student-profile.png) | ![Local demo department dashboard](docs/screenshots/department.png) |

[Mobile student profile at 390 CSS pixels](docs/screenshots/student-profile-mobile-390.png).
The screenshot source and limitations are listed in
[docs/screenshots/README.md](docs/screenshots/README.md).

The application uses Django and PostgreSQL. Redis and Celery run scheduled
reminders and background export or snapshot work. OpenAI is used only through
reviewable syllabus and assistant workflows. The repository's Railway startup
script runs Gunicorn and Celery worker/beat in the `web` service; PostgreSQL
and Redis endpoints are supplied through environment configuration.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and Docker.

```bash
git clone https://github.com/OnurHaniffa/polaris.git
cd polaris
uv sync
cp .env.example .env
docker compose up -d
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run pre-commit install
uv run python manage.py runserver
uv run pytest
```

The test configuration never calls the real OpenAI API.

## Background tasks

Locally, tasks run inside the web request when `CELERY_EAGER=True`. To run the
real worker, set `CELERY_EAGER=False` in `.env` and start it in another terminal:

```bash
uv run celery -A config worker -l info --pool solo
uv run celery -A config call apps.core.tasks.ping --args='["from my laptop"]'
```

In production, the container starts the web process and Celery worker through
`scripts/start.sh`. Work is queued with `apps.core.jobs.enqueue_on_commit`,
never directly after a database write, so tasks are sent only after their
required transaction commits.

## Architecture, CI and CD

- CI runs lint, unit tests and coverage checks through `.github/workflows/ci.yml`.
- CD builds and deploys `main` through `.github/workflows/cd.yml`.
- `develop` is the integration branch. Feature work uses `feature/*` branches
  and freeze fixes use `fix/*` branches.
- The CD workflow deploys `main` to Railway after CI passes; current Railway
  access settings and deployment health were not independently verified here.
  Database and task configuration is kept in environment variables.

## Reports and specification

- [Complete project specification](POLARIS-PROJECT-SPEC.md)
- [CSE 311 final report](docs/reports/cse311/report.md)
- [CSE 321 final report](docs/reports/cse321/report.md)
- [CSE 321 section 4 evidence](docs/reports/cse321/section4-evidence.md)
- [Velocity and sprint evidence](docs/process/velocity.md)

## Team

| Member | Areas |
|---|---|
| Onur Mohamed Haniffa (@OnurHaniffa) | Specification, architecture, web setup, AI, CI/CD and deployment |
| Fatmanur Demir (@Fatmaaa-Demir) | Roles, publishing, reports, exports, snapshots and project evidence |
| Zeynep Uygun (@ZeynepUygun05) | Data model, migrations, scoring engine and seed data |
