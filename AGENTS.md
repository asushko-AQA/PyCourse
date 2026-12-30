# PyCourse — Agent Instructions

Python courses for young creators (11+): **Python Basics**, **Web Apps (Flask)**, **Game Dev (Pygame)**. Master scope and lesson order: [CURRICULUM.md](CURRICULUM.md).

## Agent workflow (every task)

- **One task = one PR** into the default branch; no drive-by refactors or unrelated files.
- **Search with `rg` first**; read only needed fragments. Do not read or change lock files unless the task is about dependencies.
- **During work**, run tests only for the touched area; full suites and builds run in CI. Check CI status before handing off the PR.
- **Save command output** to `/tmp`; on failure read the first error lines and the last 30–50 (`tail -n 50 /tmp/test.log`).
- **Done** = task complete, targeted checks pass, `git diff` has no extra files, CI green, PR describes changes and checks run.
- **Stop and ask** if a data format change, new dependency, or scope expansion is needed, or if two fixes in a row did not help.

## Do not read (token waste)

Unless the task explicitly needs them: `node_modules/`, `.venv/`, `frontend/.next/`, `package-lock.json`, `docs/qa/`, `docs/research/`, `tmp/completed/`.

**Exception:** when editing Next.js code, follow [frontend/AGENTS.md](frontend/AGENTS.md) and read only the specific guides under `frontend/node_modules/next/dist/docs/` that apply.

## Project overview

| Item | Value |
|------|-------|
| Audience | Ages 11+, no prior coding required |
| Python | 3.12+ (stdlib + pip where noted) |
| Editor | VS Code + Python extension |
| OS | Windows-first; note macOS/Linux equivalents |
| Pedagogy | Project-based, ~30 min lessons, visible results — details in [CURRICULUM.md](CURRICULUM.md) and skill **youth-python-pedagogy** |

## Platform architecture

Gamified learning platform (web + Telegram bot, FastAPI, SQLite, stars/streaks, external homework execution). **Canonical spec:** [documents/plans/platform-architecture.md](documents/plans/platform-architecture.md).

Binding decisions (do not re-litigate in individual plans):

1. **Stack** — FastAPI `backend/` + Next.js `frontend/`; `bot/` (separate process) and web app call the backend over HTTP.
2. **Lessons** — markdown in git is canonical; SQLite holds metadata + user data (`python -m app.sync.index_lessons`).
3. **Gamification** — stars + streaks; legacy XP/levels retired.
4. **Homework** — student `.py` on external executor (Piston/Judge0), never in the backend process.

Build plans: `tmp/`; finished plans → `tmp/completed/`.

## Repository structure

**Content hierarchy:** course → block → lesson. Platform code and tooling sit at repo root.

```
PyCourse/
├── AGENTS.md, CURRICULUM.md, README.md
├── backend/              # FastAPI — entry app.main:app (backend/app/main.py)
├── frontend/             # Next.js 16 — src/app/, src/components/
├── bot/                  # Telegram bot (README + planned code; separate process)
├── course-1-python-basics/   # 6 blocks incl. Block 0 — complete
├── course-2-web-apps/        # 3 blocks — complete
├── course-3-game-dev/          # 5 blocks, 60 en.md lessons — see course README for draft/★ status
├── shared/               # sparse cross-course assets
├── documents/            # planning only — NOT student-facing
├── tools/                # quizzes, lesson smoke tests, tools/mcp/ MCP server
└── .cursor/skills/       # authoring & QA skills
```

| Course | Folder | Status (high level) |
|--------|--------|---------------------|
| Python Basics | `course-1-python-basics/` | Content complete |
| Web Apps | `course-2-web-apps/` | Content complete |
| Game Dev | `course-3-game-dev/` | 60 lessons in 5 blocks — [README](course-3-game-dev/README.md) |

Student capstone folders (`my_mission/`, `my_web_calc/`, …) are created on the learner's machine beside course folders — not in the repo. Table: [CURRICULUM.md](CURRICULUM.md) and per-course `STUDENT-MAP.md`.

### Lesson folders (`lesson-{B}-{L}-{slug}/`)

| Path | Purpose |
|------|---------|
| `README.md` | Language chooser → `en.md` / `ru.md` |
| `en.md`, `ru.md` | Full lesson (same section order) |
| `starter/`, `solution/` | Skeleton vs reference code |
| `exercises/` | Optional extra drills |

**Format:** lesson schema v2 — full contract in [documents/plans/lesson-schema-v2.md](documents/plans/lesson-schema-v2.md). Link **What's Next** to the next lesson's `README.md`, not `en.md`/`ru.md`. Legacy heading gaps: [documents/issues/lesson-schema-v2-gap-list.md](documents/issues/lesson-schema-v2-gap-list.md).

**Course 2 Flask:** run from folder with `app.py`; often `templates/` and `static/` under `starter/` or `solution/`. Venv + `pip install flask`.

### `documents/`, `tools/`, skills

- **documents/** — [documents/README.md](documents/README.md): `ideas/`, `plans/`, `issues/`; copy `_template.md` when adding notes.
- **tools/** — `tools/quizzes/`, `apply_lesson_quizzes.py`, `lesson_solutions_smoke/` (+ `manifest.json` for Course 1–2 solutions), **`tools/mcp/`** MCP server and tests.

| Skill (`.cursor/skills/<name>/SKILL.md`) | Use when |
|------------------------------------------|----------|
| `youth-python-pedagogy` | Tone and age-appropriate examples |
| `write-lesson` | New lesson directory and files |
| `verify-lesson-in-block` | **New or substantially updated** lessons only (not typos) — readonly subagent; file ideas → `documents/ideas/`, gaps → `documents/issues/` |
| `review-lesson` | QA checklist (used by verification subagent) |

Workflow: `write-lesson` → `verify-lesson-in-block` when scope warrants → fix critical gaps → re-verify if needed.

## Content guardrails

| Do | Don't |
|----|-------|
| Stdlib + Flask + Pygame | Django, FastAPI in lessons, numpy, pandas |
| Simple HTML/CSS (Course 2) | JS frameworks, DB in Course 2 |
| Local `python app.py` | Cloud deploy / Docker (future stretch) |
| Mini-games, calculators | Multiplayer, unsafe file paths |

**Program size (student scripts):** follow [CURRICULUM.md](CURRICULUM.md) — Course 1 roughly 15–50 lines; Course 2 ~30–80; Course 3 ~60–100. Voice, code style, VS Code steps: skill **youth-python-pedagogy**.

## Git

- Branch per lesson/block, e.g. `course-1/lesson-1-1-installing-python`.
- Commit style: `course-1: add lesson 1.1 installing Python and VS Code`.
- **Do not commit:** `.venv/`, `venv/`, `__pycache__/`, `*.pyc`, student `.env`, capstone folders on disk, IDE noise (see `.gitignore`).
- **Custom command:** **`--ok`** in chat = permission to commit current work (see `.cursor/rules/commit-on-ok.mdc`).

**Development order:** Course 1 (Block 0 → 5) → Course 2 → Course 3. Prerequisites and block indexes are in [CURRICULUM.md](CURRICULUM.md) and each course's `README.md` / `block-*/README.md`.

## Commands

```bash
# Lesson scripts
python starter/hello.py          # from lesson folder
python app.py                    # Course 2 Flask (venv + flask)

# Content & sync (after lesson edits)
npm run validate-content
(cd backend && python -m app.sync.index_lessons --check)

# CI-aligned checks (repo root unless noted)
npm run lint
pytest backend/tests
# Root `pytest` alone only collects tools/mcp/tests (pytest.ini)

# Targeted examples
pytest backend/tests/test_progress.py -q --tb=short
pytest tools/lesson_solutions_smoke -q -k <name>
(cd frontend && npx eslint src/<file>)
(cd frontend && npx tsc --noEmit)

# Backend dev (from backend/)
alembic upgrade head
python -m app.sync.index_lessons
uvicorn app.main:app --host 0.0.0.0 --port 8000

# E2E (after pip install -r tools/mcp/tests/requirements.txt; playwright install chromium)
pytest tools/mcp/tests/
```

**After editing a lesson:** keep `en.md` and `ru.md` in sync; run `npm run validate-content` and `(cd backend && python -m app.sync.index_lessons --check)`. New Course 1–2 `solution/*.py` → add paths in `tools/lesson_solutions_smoke/manifest.json`.

**Lesson solutions smoke:** `pip install -r tools/lesson_solutions_smoke/requirements.txt` then `pytest tools/lesson_solutions_smoke` (see `EXCLUSIONS.md`).

## Cursor Cloud

- Ubuntu: `python3.12-venv`, `python-is-python3` so `python` exists (MCP `quiz_hash` spawns `python`).
- Repo `.venv`: `pip install -e "backend[dev]"`, `pip install -r tools/mcp/tests/requirements.txt`, `playwright install --with-deps chromium`.
- `DATABASE_URL=sqlite:///data/pycourse.db` → `backend/data/pycourse.db`; migrate + index lessons; Uvicorn `:8000`, `npm run dev` in `frontend/` `:3000`.
- UI tests: `E2E_BASE_URL=http://127.0.0.1:3000 pytest tools/mcp/tests/ui` (else build/serve on `:3100`).

## References (agents only)

- [Python tutorial](https://docs.python.org/3/tutorial/)
- [Flask quickstart](https://flask.palletsprojects.com/en/latest/quickstart/)
- [Pygame getting started](https://www.pygame.org/docs/tut/PygameIntro.html)
- [KidsCanCode Pygame](https://kidscancode.org/lessons/) — inspiration