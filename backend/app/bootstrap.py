"""One-shot DB migration + lesson index (Docker entrypoint and serverless startup)."""

from __future__ import annotations

import logging
from pathlib import Path

from alembic import command
from alembic.config import Config

logger = logging.getLogger(__name__)

_bootstrap_ran = False


def run_startup_bootstrap() -> None:
    """Run Alembic migrations and markdown sync once per process."""
    global _bootstrap_ran
    if _bootstrap_ran:
        return
    _bootstrap_ran = True

    backend_dir = Path(__file__).resolve().parent.parent
    alembic_ini = backend_dir / "alembic.ini"
    if alembic_ini.is_file():
        logger.info("Running Alembic migrations...")
        command.upgrade(Config(str(alembic_ini)), "head")
    else:
        logger.warning("alembic.ini not found at %s; skipping migrations", alembic_ini)

    logger.info("Syncing lesson metadata from markdown...")
    from app.sync.index_lessons import run_sync

    result = run_sync()
    if not result.ok:
        logger.warning("Lesson sync reported issues: %s", result.issues)