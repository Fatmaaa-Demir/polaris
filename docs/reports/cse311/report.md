**Team: POlaris** · CSE 311 Software Engineering, final report

**Members:** Onur Mohamed Haniffa, Fatmanur Demir, Zeynep Uygun

**GitHub repository:** https://github.com/OnurHaniffa/polaris

**Live site:** https://web-production-153e9.up.railway.app

## 1. Punchline, key ingredient and backlog tool

**Punchline.** Upload a syllabus and get a course ready for Program Outcome (PO) tracking. Publish grades, and every student’s PO profile updates itself.

**Key ingredient.** Two parts: a small scoring engine with its own tests that every score passes through, and an AI reader that turns a syllabus into learning outcomes, assessments and weights. The instructor reviews everything before it is saved.

**Backlog tool.** The backlog table in our project specification for Sprints 0–9, worked through GitHub branches and pull requests, and a GitHub Projects board from 23 December. We first wrote the backlog as user stories in that specification, each with a point estimate. We managed the work through GitHub, with a branch and a pull request per story. The story id is in the branch name of 38 of the 72 merged pull requests. We did not use GitHub Issues for stories. Only two issues were ever opened. We talk in a WhatsApp group, meet briefly after lectures, and plan and review sprints on online calls.

The GitHub Projects board (“POlaris backlog”) came late. On 23 December we consolidated it from the specification backlog and the pull request history, so its items carry that date. We last brought it up to date on 27 December. It has 70 items with Sprint, Points, Tier, Owner and PR fields. Each item is a draft card that names its pull requests by number.

![Board view](figures/s1-board-view.png)

*The board on 27 December, one column per status (59 done, 6 cut, 4 in the sprint backlog, 1 in progress).*

![Table view](figures/s1-board-table.png)

*The table view grouped by sprint, with the item count of every sprint and Sprint 10 opened: points, owners and pull requests. The Sprint field is the sprint a story was planned for.*

## 2. Who did what, difficulty, sprints and velocity

| Member | What they carried out | Story points done | Pull requests merged into develop |
|---|---|---|---|
| Onur | Project specification and build guide, repository, CI, Docker and Railway deployment; Sprint 1 admin pages and tests; design system, login and navigation; course setup, weight grids, grade sheet, mapping checks, password reset; bulk grade upload; AI syllabus reader; Ask POlaris assistant; CD pipeline; UI redesign; diagrams; fixes after reviewing #70 | 75, plus 23 shared with Zeynep | 42: #1–#3, #6–#11, #13, #14, #21–#33, #42, #45, #46, #49, #51, #53–#61, #63, #71–#73 |
| Fatmanur | Roles and permissions; publishing grades; student PO profile; course results; department overview; enrollment CSV import; demo data; baseline bug fixes; student profile v2; coverage heat map, score snapshots, attainment, filters, exports, audit history viewer, end-to-end tests, accessibility pass; setup cloning, PO transcript, reminder emails; first draft of this report | 79 | 20: #5, #15–#20, #34–#38, #41 (brought #39 and #40 over from main), #44, #48, #64–#68 |
| Zeynep | Data model and migrations, the department’s 11 program outcomes, scoring engine and data loaders, first demo data; teaching assistants, syllabus import from OBS, Turkish translation and language switcher, program switching, Sentry wiring, fixes from the final review, CSE 321 report draft | 18, plus 23 shared with Onur | 2: #4, #70 |

The last column lists all 64 pull requests merged into develop, each credited to the author of most of its commits. Release pull requests into main are not counted. Fatmanur’s #39 and #40 were merged into main by mistake and reached develop through #41. Onur’s Sprint 2 stories and the Sprint 4 diagrams and deployment were pushed straight to develop, so they have no pull request. Line counts are not used, because generated documents and migrations distort them.

**Difficulty assessment.** We estimated in story points with planning poker on a Fibonacci scale (1, 2, 3, 5, 8; anything bigger is split). When votes were far apart, the highest and lowest explained before a second vote. Reference stories kept the scale stable: an admin page is a 1, a simple form a 2, an interactive grid a 5. First-round votes were not recorded in the early sprints.

**Sprints.** One week each, Monday to Sunday. Sprint 0 was a three-day setup sprint (16–18 October), followed by Sprints 1 to 10. That makes 11 sprints, the last one ending on 27 December. Sprint 10 is the freeze week.

**Velocity.** A story counts in the sprint in which its work was merged into `develop`; unfinished stories count zero. From Sprint 2 on that meant a pull request with CI green, except 21 points pushed straight to `develop` on 30 October and the 9 points of Sprint 4, which never had a CI run because CI only runs on pull requests.

![Velocity](figures/s2-velocity.png)

Across the 11 sprints we completed 195 points, 17.7 per sprint on average. Sprints 0–3 averaged 22. Sprint 0 shows zero because its setup stories were finished in the next two sprints. Sprint 1 shows only 6 points because the domain code was merged before its tests. Those stories count in Sprint 2, which is why Sprint 2 shows 65.

Since then, tests go in the same pull request as the code. Nothing was merged in Sprints 5–7 because of midterms and other courses. Work resumed on 9 December with a re-plan that cut the remaining backlog to about 38 points; some cut stories were later completed. For Sprints 8–10 we took the board's done stories and placed each one by the merge date of its pull request. The board's own Sprint field is the sprint a story was planned for, so the board shows 33 points under Sprint 10 where the chart shows 36. Sprint 10 also holds Sprint 9 stories that were merged on 24 and 27 December. Its four freeze-week tasks (8 points) were still open on 27 December. Unestimated work (the redesign, Ask POlaris, the CD pipeline and the review fixes in #71–#73) is not counted.

## 3. Contributors and code frequency

![Contributors](figures/s3-contributors.png)

*Insights → Contributors on 27 December: weekly commits for the repository, then each member. The fourth panel, Copilot, comes from co-author trailers in pull request #70.*

![Code frequency](figures/s3-code-frequency.png)

*Insights → Code frequency: lines added and deleted per week.*

The empty weeks from mid-November to early December are the pause described in Section 2. The git history has no commits between 11 November and 9 December. The tall first bar of the code-frequency chart is the specification and build guide, about 43,500 lines of Markdown, not application code.

Contribution is uneven. On develop, Onur has 107 commits, Fatmanur 89 and Zeynep 19. Zeynep’s work is concentrated in the Sprint 1 domain code (pull request #4) and the Sprint 9 stories merged at the end (pull request #70). GitHub also lists Copilot as a fourth contributor, because 16 commits in #70 carry a “Co-authored-by: Copilot” trailer. AI assistants are allowed in this course and more than one of us used them; only those commits name one.

## 4. Branching model

We used a simplified Git Flow.

![Branching model](figures/s4-branching.png)

- **Development:** `develop` is the integration branch. Stories are built on `feature/*` branches and merged by pull request.
- **Release:** `release/v0.9.0` to `release/v0.12.0` were merged into `main` (pull requests #43, #47, #50, #52, #62, #74) and tagged v0.9.0 to v0.12.0.
- **Deployment:** `main` is production. A push to `main` starts the CD workflow. We had no staging environment.
- **Protection:** `develop` and `main` require the `lint`, `test` and `deploy-check` checks and a pull request. Admins could bypass this, which is how the early direct pushes to `develop` happened.

**Where we deviated.** Some early work was pushed straight to `develop`. Pull requests #39 and #40 went from a feature branch directly to `main`. Until 19 December, `main` held only the first commit. Production had run on Railway since 10 November, deployed by hand with the Railway CLI, and CD took over on 23 December. We never needed a hotfix branch. Branch protection required no approvals, and as of 27 December no pull request had a recorded review. Authors merged their own work, with CI as the gate.

## 5. CI/CD with GitHub Actions

### CI workflow (`.github/workflows/ci.yml`)

<!-- include: .github/workflows/ci.yml -->

### CD workflow (`.github/workflows/cd.yml`)

<!-- include: .github/workflows/cd.yml -->

### Particular runs

From 29 October to 27 December, the CI workflow ran 99 times. 76 runs succeeded, 18 failed and 5 were cancelled. This counts every run of `ci.yml` that GitHub lists, by the day it started, and all 99 were started by pull requests. The CI jobs that CD runs before a deploy are listed under CD and are not in this count. CD itself ran 3 times, all successful. A third workflow, `e2e.yml` (not shown), runs the 10 browser tests on every release pull request into `main` and every night.

| Run | What happened |
|---|---|
| [40931885751](https://github.com/OnurHaniffa/polaris/actions/runs/40931885751) | A deliberate failure on pull request #11: `test_healthz` expected 201, so `test` failed and the merge was blocked. |
| [40932428369](https://github.com/OnurHaniffa/polaris/actions/runs/40932428369) | The same pull request after the revert: all three checks passed. |
| [51433102080](https://github.com/OnurHaniffa/polaris/actions/runs/51433102080) | The browser tests on release v0.10.1 failed: the assistant button covered another control. Fixed before the next release. |
| [51463235488](https://github.com/OnurHaniffa/polaris/actions/runs/51463235488) | A push to `main` (release v0.11.0): CI (1,835 tests, 93% coverage), deploy to Railway, then `/healthz` answered 200. |
| [52150044219](https://github.com/OnurHaniffa/polaris/actions/runs/52150044219), [52150044213](https://github.com/OnurHaniffa/polaris/actions/runs/52150044213) | Release v0.12.0, pull request #74 into `main`. CI passed with 2,056 tests and 92% coverage, and the E2E workflow passed its 10 browser tests. |
| [52150354054](https://github.com/OnurHaniffa/polaris/actions/runs/52150354054) | The merge of #74 into `main`. CD ran CI again, deployed v0.12.0 to Railway, and `/healthz` answered 200 on the first check. |

![Failed CI run](figures/s5-ci-red-run.png)

*Run 40931885751, the deliberate failure on pull request #11 (the “#4” in its title is the run number, not a pull request). `test` is red, and because `test` is a required check, branch protection blocked the merge.*

![Passing CI run](figures/s5-ci-green-run.png)

*Run 40932428369 (run “#7”), the same pull request after the revert: all three checks pass.*

## 6. Getting Real principles

Chapter numbers follow the online edition at basecamp.com/gettingreal, which numbers its 91 essays as chapters.

| Principle and chapter | What it looked like in POlaris |
|---|---|
| *Build Less* (Ch. 4) | The specification lists non-goals we decided not to build, such as letter grades, writing back to OBS and a mobile app. |
| *Fix Time and Budget, Flex Scope* (Ch. 7) | The demo date (29–30 December) never moved. When we missed our own 6 December feature-complete target, we cut scope on 9 December instead (recorded in `docs/process/velocity.md`). We were less strict with our 21 December feature freeze: the redesign and several Tier 2 stories were merged after it. |
| *Embrace Constraints* (Ch. 13) | Django was set by the course. With three people we kept to one Django project with server-rendered pages and HTMX, and no separate JavaScript frontend. |
| *Scale Later* (Ch. 19) | Scores were computed live on every request until 19 December. The precomputed tables and materialized views (#37) came late, but as a planned story for the CSE 321 report, not because a real slowdown forced them. So we followed this one only partly. |
| *Race to Running Software* (Ch. 29) | The application was in production on Railway on 10 November, long before it was feature complete. |
| *The Blank Slate* (Ch. 49) | An empty course explains what learning outcomes are and offers two buttons: add the first outcome, or upload the syllabus instead. |
| *Get Defensive* (Ch. 50) | Bulk grade upload shows a preview that lists every problem and says nothing has been saved yet. Only the confirm step writes grades. |

**Reading the book critically.** Chapter 59 (*There’s Nothing Functional about a Functional Spec*) warns against large up-front specifications. We wrote one anyway, mostly decisions and acceptance criteria, kept in the repository. The warning proved partly right: by December some of it described things we had cut or changed, such as a different AI provider.
