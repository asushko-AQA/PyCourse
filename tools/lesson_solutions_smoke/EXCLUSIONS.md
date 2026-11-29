# Lesson reference solutions — smoke test exclusions

Smoke tests cover `course-1-python-basics/**/solution/*.py` and
`course-2-web-apps/**/solution/*.py` (see `manifest.json`). Every file is listed
there as **compile-only**, **subprocess run**, or **Flask test client** — none are
skipped silently.

## Compile only (`py_compile` only, no subprocess / window)

| File | Reason |
|------|--------|
| `course-1-python-basics/block-5-creative-turtle/lesson-5-1-turtle-basics/solution/shapes.py` | Turtle opens a GUI and blocks on `turtle.done()` |
| `course-1-python-basics/block-5-creative-turtle/lesson-5-2-loops-and-color/solution/star.py` | Same — tkinter / Turtle GUI |
| `course-1-python-basics/block-5-creative-turtle/lesson-5-3-functions-and-turtle/solution/gallery.py` | Same |
| `course-1-python-basics/block-5-creative-turtle/lesson-5-3-functions-and-turtle/solution/snowflake.py` | Same |

## Course 3 (not in CI yet)

Pygame lessons under `course-3-game-dev/**/solution/` are not part of this smoke job.
They need a display or headless SDL setup; see
[course-3-game-dev/README.md](../../course-3-game-dev/README.md). Enable them in CI when
the maintainers extend `manifest.json` and this doc.

## Flask apps (not excluded — imported, not `app.run`)

All `course-2-web-apps/**/solution/app.py` files are checked with Flask’s
`test_client()` (no live server, no `continue-on-error`).