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


_SKIP_METHODS = frozenset({"HEAD", "OPTIONS"})


def _sample_kwargs_for_rule(rule) -> dict[str, Any]:
    """Build kwargs for url_for from a Werkzeug rule's path converters."""
    from werkzeug.routing import FloatConverter, IntegerConverter, PathConverter

    kwargs: dict[str, Any] = {}
    for arg in rule.arguments:
        converter = rule._converters[arg]
        if isinstance(converter, IntegerConverter):
            kwargs[arg] = 3
        elif isinstance(converter, FloatConverter):
            kwargs[arg] = 1.0
        elif isinstance(converter, PathConverter):
            kwargs[arg] = "a/b"
        else:
            kwargs[arg] = "Ada"
    return kwargs


def flask_route_method_pairs(app) -> set[tuple[str, str]]:
    """(endpoint, HTTP method) for every user-defined route (excludes static)."""
    pairs: set[tuple[str, str]] = set()
    for rule in app.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        for method in rule.methods - _SKIP_METHODS:
            pairs.add((rule.endpoint, method))
    return pairs


def discover_auto_flask_checks(app) -> list[dict[str, Any]]:
    """One smoke check per (route, method): status must be < 500."""
    from flask import url_for

    checks: list[dict[str, Any]] = []
    with app.test_request_context("/"):
        for rule in app.url_map.iter_rules():
            if rule.endpoint == "static":
                continue
            path = url_for(rule.endpoint, **_sample_kwargs_for_rule(rule))
            for method in sorted(rule.methods - _SKIP_METHODS):
                check: dict[str, Any] = {
                    "method": method,
                    "path": path,
                    "max_status": 499,
                }
                if method == "POST":
                    check["form"] = {}
                checks.append(check)
    return checks


def merge_flask_checks(
    app,
    manifest_checks: list[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    """Manifest checks override auto-discovered checks for the same method + path."""
    by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for check in discover_auto_flask_checks(app):
        by_key[(check["method"].upper(), check["path"])] = check
    for check in manifest_checks or []:
        by_key[(check["method"].upper(), check["path"])] = check
    return list(by_key.values())


def endpoint_method_pairs_for_checks(app, checks: list[dict[str, Any]]) -> set[tuple[str, str]]:
    """Resolve each check to the Flask endpoint it hits."""
    pairs: set[tuple[str, str]] = set()
    for check in checks:
        method = check["method"].upper()
        with app.test_request_context(check["path"], method=method):
            from flask import request

            if request.endpoint is not None:
                pairs.add((request.endpoint, method))
    return pairs


def assert_stdout_contains(stdout: str, fragments: list[str]) -> None:
    missing = [frag for frag in fragments if frag not in stdout]
    if missing:
        raise AssertionError(
            f"stdout missing fragments {missing!r}. Output was:\n{stdout}"
        )