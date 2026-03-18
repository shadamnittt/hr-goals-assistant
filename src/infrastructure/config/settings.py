from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application settings.

    This project is intentionally local-first:
    - JSON seeds are the primary data source
    - FastAPI + Swagger are the presentation layer
    - Mock LLM is the default backend for offline development

    Additional integrations such as a corporate LLM endpoint can be added later
    without changing the application or domain layers.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "HR Goals Assistant"
    app_version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"

    # Seed data
    seeds_dir: Path = Path("src/infrastructure/seeds")

    # LLM
    llm_backend: str = "mock"  # "mock" | "corporate"

    # Retrieval
    retrieval_backend: str = "keyword"  # "keyword"


settings = Settings()