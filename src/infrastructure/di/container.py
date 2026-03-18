"""
Dependency Injection container.

This is the single wiring point for the local MVP.

Project rules for the hackathon:
- No PostgreSQL
- No migrations
- No external infrastructure required to run the demo
- JSON seed files are the primary data source
- Swagger is the primary presentation layer
- Mock LLM is the default backend for offline development

If we later connect a corporate LLM endpoint, only this container and the
corresponding infrastructure adapter should change.
"""
from functools import lru_cache

from src.application.use_cases import (
    BatchEvaluateGoalsUseCase,
    BuildDashboardUseCase,
    EvaluateGoalUseCase,
    GenerateGoalsUseCase,
)
from src.infrastructure.ai.mock_llm_client import MockLLMClient
from src.infrastructure.config.settings import settings
from src.infrastructure.dictionary.provider import DomainKnowledgeProvider
from src.infrastructure.repositories.mock import (
    MockDocumentRepository,
    MockEmployeeRepository,
    MockGoalHistoryRepository,
    MockGoalRepository,
    MockKPIRepository,
)
from src.infrastructure.retrieval.keyword_retrieval import KeywordRetrievalService


class Container:
    """Singleton container that wires all local MVP dependencies."""

    def __init__(self) -> None:
        seeds = settings.seeds_dir

        # Repositories
        self.document_repo = MockDocumentRepository(seed_path=seeds / "documents.json")
        self.employee_repo = MockEmployeeRepository(seed_path=seeds / "employees.json")
        self.goal_repo = MockGoalRepository()
        self.kpi_repo = MockKPIRepository()
        self.goal_history_repo = MockGoalHistoryRepository()

        # Domain knowledge provider
        self.knowledge_provider = DomainKnowledgeProvider.from_json_file(
            seeds / "vocabulary.json"
        )

        # Infrastructure services
        self.retrieval_service = self._build_retrieval_service()
        self.llm_client = self._build_llm_client()

        # Application use cases
        self.evaluate_goal_uc = EvaluateGoalUseCase(
            knowledge_provider=self.knowledge_provider,
            llm_client=self.llm_client,
        )
        self.generate_goals_uc = GenerateGoalsUseCase(
            retrieval_service=self.retrieval_service,
            knowledge_provider=self.knowledge_provider,
            llm_client=self.llm_client,
        )
        self.batch_evaluate_uc = BatchEvaluateGoalsUseCase(
            evaluate_use_case=self.evaluate_goal_uc,
        )
        self.dashboard_uc = BuildDashboardUseCase(
            evaluate_use_case=self.evaluate_goal_uc,
        )

    def _build_retrieval_service(self) -> KeywordRetrievalService:
        """
        Build the retrieval service for the hackathon MVP.

        The current scope uses only keyword retrieval because it is fast,
        deterministic, and easy to demo locally.
        """
        if settings.retrieval_backend != "keyword":
            raise NotImplementedError(
                "Only keyword retrieval is enabled in the current MVP scope."
            )
        return KeywordRetrievalService(document_repo=self.document_repo)

    def _build_llm_client(self) -> MockLLMClient:
        """
        Build the LLM client for the hackathon MVP.

        The current step uses only the mock LLM client.
        A corporate API adapter will be added later.
        """
        if settings.llm_backend != "mock":
            raise NotImplementedError(
                "Only mock LLM backend is enabled at this stage."
            )
        return MockLLMClient()


@lru_cache(maxsize=1)
def get_container() -> Container:
    """Return the singleton DI container instance."""
    return Container()