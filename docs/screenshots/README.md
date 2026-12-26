# Local QA screenshots

These are screenshots from the Playwright `screens` tests using the isolated
local demo database and synthetic seed data. They are not production evidence
and their scores, users, terms, and course records must not be interpreted as
the current Railway state.

The desktop captures use a 1440 CSS-pixel viewport at the browser's default
zoom. The student mobile capture uses a 390 CSS-pixel viewport at the same
zoom. The mobile screenshot was visually inspected for layout overflow and
chip wrapping. These captures do not meet the Sprint 10 print requirement to
verify figures at 125% browser zoom.

Desktop captures:

- `grade-sheet.png` — grade entry with published and draft assessments.
- `syllabus-review.png` — review draft with the existing-grades warning shown.
- `student-profile.png` — student PO scores, threshold chart, and courses.
- `department.png` — department filters, KPIs, PO table, heat map, and cohort
  attainment.

Mobile layout check:

- `student-profile-mobile-390.png` — 390 CSS-pixel student profile; profile
  header chips wrap and the score/course cards remain within the viewport.

The source test captures more themes and widths in the ignored `screens/`
directory. These five selected images are the documentation copies.
