"""Helpers for lesson reference-solution smoke tests."""

from __future__ import annotations

import importlib.util
import json
import os
import py_compile
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = Path(__file__).resolve().parent / "manifest.json"


def load_manifest() -> dict[str, Any]:
    with MANIFEST_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def discover_solution_files(courses: list[str]) -> set[str]:
    """POSIX-style relative paths under REPO_ROOT."""
    found: set[str] = set()
    for course in courses:
        course_dir = REPO_ROOT / course
        if not course_dir.is_dir():
            continue
        for path in course_dir.rglob("solution/*.py"):
            found.add(path.relative_to(REPO_ROOT).as_posix())
    return found


def manifest_paths(manifest: dict[str, Any]) -> set[str]:
    paths: set[str] = set()
    for entry in manifest.get("compile_only", []):
        paths.add(entry["path"])
    for entry in manifest.get("subprocess_runs", []):
        paths.add(entry["path"])
    for entry in manifest.get("flask_runs", []):
        paths.add(entry["path"])
    return paths


def py_compile_solution(relative_path: str) -> None:
    full = REPO_ROOT / relative_path
    py_compile.compile(str(full), doraise=True)


def run_subprocess_solution(
    relative_path: str,
  *,
    stdin: str = "",
    timeout: float = 30.0,
) -> subprocess.CompletedProcess[str]:
    full = REPO_ROOT / relative_path
    return subprocess.run(
        [sys.executable, str(full)],
        input=stdin,
        text=True,
        capture_output=True,
        cwd=full.parent,
        timeout=timeout,
        check=False,
    )


def load_flask_app(relative_path: str):
    full = REPO_ROOT / relative_path
    solution_dir = full.parent
    module_name = f"pycourse_smoke_{abs(hash(relative_path)) % (10 ** 8)}"
    spec = importlib.util.spec_from_file_location(module_name, full)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module spec for {relative_path}")
    module = importlib.util.module_from_spec(spec)
    old_cwd = os.getcwd()
    try:
        os.chdir(solution_dir)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
    finally:
        os.chdir(old_cwd)
    app = getattr(module, "app", None)
    if app is None:
        raise RuntimeError(f"No Flask app object in {relative_path}")
    return app


def assert_stdout_contains(stdout: str, fragments: list[str]) -> None:
    missing = [frag for frag in fragments if frag not in stdout]
    if missing:
        raise AssertionError(
            f"stdout missing fragments {missing!r}. Output was:\n{stdout}"
        )