"""Smoke tests for Course 1–2 reference solutions (see manifest.json)."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import py_compile
import pytest

from smoke_lib import (
    REPO_ROOT,
    assert_stdout_contains,
    discover_solution_files,
    endpoint_method_pairs_for_checks,
    flask_route_method_pairs,
    load_flask_app,
    load_manifest,
    manifest_paths,
    merge_flask_checks,
    py_compile_solution,
    run_subprocess_solution,
)

MANIFEST = load_manifest()


@pytest.fixture(scope="module")
def manifest() -> dict:
    return MANIFEST


def test_manifest_covers_every_solution_file(manifest: dict) -> None:
    """No solution/*.py may be absent from the manifest (explicit exclusions only)."""
    discovered = discover_solution_files(manifest["courses"])
    covered = manifest_paths(manifest)
    assert discovered == covered, (
        f"Manifest mismatch. "
        f"Only in tree: {sorted(discovered - covered)}. "
        f"Only in manifest: {sorted(covered - discovered)}."
    )


def test_flask_runs_cover_every_url_map_route(manifest: dict) -> None:
    """Every Flask route (except static) must be exercised by merged smoke checks."""
    for case in manifest["flask_runs"]:
        app = load_flask_app(case["path"])
        checks = merge_flask_checks(app, case.get("checks"))
        expected = flask_route_method_pairs(app)
        covered = endpoint_method_pairs_for_checks(app, checks)
        missing = expected - covered
        assert not missing, (
            f"{case['path']}: url_map routes not covered by smoke checks: "
            f"{sorted(missing)}"
        )


@pytest.mark.parametrize(
    "relative_path",
    [entry["path"] for entry in MANIFEST["compile_only"]],
    ids=lambda p: p,
)
def test_compile_only_solutions(relative_path: str) -> None:
    py_compile_solution(relative_path)


@pytest.mark.parametrize(
    "case",
    MANIFEST["subprocess_runs"],
    ids=lambda c: c["path"],
)
def test_subprocess_solutions(case: dict) -> None:
    py_compile_solution(case["path"])
    result = run_subprocess_solution(case["path"], stdin=case.get("stdin", ""))
    assert result.returncode == 0, (
        f"Non-zero exit for {case['path']}\n"
        f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"
    )
    assert_stdout_contains(result.stdout, case.get("stdout_contains", []))


@pytest.mark.parametrize(
    "case",
    MANIFEST["flask_runs"],
    ids=lambda c: c["path"],
)
def test_flask_solutions(case: dict) -> None:
    py_compile_solution(case["path"])
    app = load_flask_app(case["path"])
    client = app.test_client()
    for check in merge_flask_checks(app, case.get("checks")):
        method = check["method"].upper()
        path = check["path"]
        kwargs: dict = {}
        if check.get("form") is not None:
            kwargs["data"] = check["form"]
        response = client.open(path, method=method, **kwargs)
        if "status" in check:
            assert response.status_code == check["status"], (
                f"{case['path']} {method} {path}: "
                f"expected {check['status']}, got {response.status_code}"
            )
        else:
            max_status = check.get("max_status", 499)
            assert response.status_code <= max_status, (
                f"{case['path']} {method} {path}: "
                f"expected status <= {max_status}, got {response.status_code}"
            )
        body = response.get_data(as_text=True)
        for fragment in check.get("body_contains", []):
            assert fragment in body, (
                f"{case['path']} {method} {path}: body missing {fragment!r}"
            )


def test_py_compile_fails_on_broken_syntax() -> None:
    """Guardrail: the smoke job must fail when a solution has a syntax error."""
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "broken.py"
        bad.write_text("print(\"unclosed\n", encoding="utf-8")
        with pytest.raises(py_compile.PyCompileError):
            py_compile.compile(str(bad), doraise=True)


def test_repo_root_exists() -> None:
    assert (REPO_ROOT / "course-1-python-basics").is_dir()
    assert (REPO_ROOT / "course-2-web-apps").is_dir()