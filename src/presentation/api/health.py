"""
Health and readiness endpoints for the local hackathon MVP.

These endpoints intentionally reflect a local-first architecture:
- no PostgreSQL
- no migrations
- no external infrastructure required for startup
- JSON seed files are the primary data source
"""

from pathlib import Path

from fastapi import APIRouter

from src.infrastructure.config.settings import settings

router = APIRouter(tags=["Health"])


@router.get("/health")
def health() -> dict:
    """
    Lightweight liveness probe.

    Returns a minimal response that confirms the API process is running.
    """
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
    }


@router.get("/readiness")
def readiness() -> dict:
    """
    Readiness probe for the local MVP.

    The application is considered ready when:
    - the seed directory exists
    - the required seed files exist
    - the configured local backends are valid
    """
    seeds_dir = Path(settings.seeds_dir)

    required_seed_files = [
        seeds_dir / "documents.json",
        seeds_dir / "employees.json",
        seeds_dir / "vocabulary.json",
    ]

    missing_files = [
        str(file_path) for file_path in required_seed_files if not file_path.exists()
    ]

    checks = {
        "seeds_directory_exists": seeds_dir.exists(),
        "documents_seed_exists": (seeds_dir / "documents.json").exists(),
        "employees_seed_exists": (seeds_dir / "employees.json").exists(),
        "vocabulary_seed_exists": (seeds_dir / "vocabulary.json").exists(),
        "llm_backend": settings.llm_backend,
        "retrieval_backend": settings.retrieval_backend,
    }

    is_ready = (
        checks["seeds_directory_exists"]
        and not missing_files
        and settings.llm_backend == "mock"
        and settings.retrieval_backend == "keyword"
    )

    return {
        "status": "ready" if is_ready else "not_ready",
        "service": settings.app_name,
        "version": settings.app_version,
        "mode": "local-first",
        "checks": checks,
        "missing_files": missing_files,
    }