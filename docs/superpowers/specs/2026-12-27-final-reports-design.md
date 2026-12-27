# Final CSE 311 and CSE 321 reports: design

Approved by Onur on 27 Dec ("add all").

## Intent
Both printed reports are handed in at the demo on 29–30 Dec, one per course. They must follow each course's format, every claim must hold up against the code, git, CI and the board, and they should read like the team wrote them.

## Goals
**CSE 311** (course format PDF; no title page; team name, members and repo at the top; figures and code readable at 125%):
- Add the four screenshots: board view, board table, Contributors, Code frequency.
- Inline the CI and CD YAML.
- Bring velocity and CI-run figures up to Sprint 10.
- Check the Getting Real table against what we actually did and the book's chapter titles.
- Add a sentence on Copilot co-authorship (Zeynep's #70 commits).
- Resolve the planning-poker TODO: drop it unless the team supplies a real example.

**CSE 321:**
- Production evidence: table sizes, both EXPLAIN plans, materialized-view refresh timings, a backup and restore drill, and Railway's backup facts.
- Redraw the architecture figure, regenerate the class diagram, and replace the 10 Nov ER figure.
- Fill the replication paragraph and the final test count.
- Check the team table.
- Add the second duplicate index (`enrollment_student_idx`).

**Both:**
- Independent reviewers verify every claim and check rubric coverage.
- Print-ready PDFs.

## Non-goals
- No app code changes.
- No reseed or writes on production.
- No new features.

## Anti-goals
- A claim the repo can't back up.
- AI-sounding prose.
- Figures that look auto-generated: labels on lines, crossings.
- Production touched beyond read-only queries and a `pg_dump`.

## Constraints
- Production is PostgreSQL 18.7, 14 MB, CSE only, 126 users.
- The local Docker Postgres is version 17.
- Figures are hand-placed in python-pptx (`docs/diagrams/source/build_figures.py`) and exported through PowerPoint (`scripts/figures.sh`).
- No accent colours.

## Approaches
1. **Chosen:** the Markdown in the repo stays the source. A script turns it into PDF with pandoc and WeasyPrint, using a print stylesheet.
2. **Rejected:** a Google Docs copy per report. It splits the source of truth, and Onur doesn't use the old checkpoint Doc.

## Decided
- Onur said yes to everything, including a `pg_dump` of production restored locally for the drill and the query plans.
- The planning-poker note goes unless a real example turns up.

## My calls, for Onur to check
- EXPLAIN plans and refresh timings are measured on the restored copy, never on production. The report says so and names the version.
- `<!-- include: path -->` markers are replaced at build time by the file's contents as a code block.
- PDF typography: A4, Avenir Next 10.5 pt, navy headings, code at 9.5 pt mono, images at full text width.
