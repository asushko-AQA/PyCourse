# Lesson reference solution smoke tests

CI job **`lesson-solutions`** compiles and runs canonical `solution/*.py` files for
Course 1 and Course 2. Inventory and stdin/Flask checks live in `manifest.json`.
Files that cannot run headlessly are listed in [EXCLUSIONS.md](EXCLUSIONS.md).

## Local run

```bash
pip install -r tools/lesson_solutions_smoke/requirements.txt
pytest tools/lesson_solutions_smoke -v
```

From the repo root you can also use `npm run test:solutions`.

## Adding a lesson

1. Add the relative path to `manifest.json` under `compile_only`, `subprocess_runs`, or `flask_runs`.
2. Document GUI / Pygame exclusions in `EXCLUSIONS.md`.
3. `test_manifest_covers_every_solution_file` fails if any `solution/*.py` is missing from the manifest.