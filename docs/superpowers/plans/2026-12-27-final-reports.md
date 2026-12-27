# Final reports implementation plan

**Spec:** `docs/superpowers/specs/2026-12-27-final-reports-design.md`.

Four tracks run in parallel worktrees, then merge into `docs/final-reports`:

| Track | Branch | Owner | Touches | Done when |
|---|---|---|---|---|
| Figures | `docs/final-reports-figures` | agent | `docs/diagrams/**`, `docs/reports/*/figures/` | architecture, classes and velocity redrawn and exported through PowerPoint; generated class diagram refreshed; every figure looked at |
| CSE 311 text | `docs/final-reports-cse311` | agent | `docs/reports/cse311/report.md`, its figures | all TODOs resolved or justified; every number traced to `gh` or the board |
| PDF build | `docs/final-reports-pdf` | agent | `scripts/build_reports.py`, `docs/reports/print.css` | `uv run python scripts/build_reports.py` writes both PDFs; includes expanded; page 1 header right |
| CSE 321 evidence | `docs/final-reports` | controller | `docs/reports/cse321/**` | production numbers and the restore drill recorded; TODOs closed |

Then:
1. Merge the tracks.
2. Two independent claim reviewers, one per report, plus one print reviewer on the rendered pages.
3. One fix pass.
4. PR into develop (docs only).
