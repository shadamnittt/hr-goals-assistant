"""
Application-layer ports (interfaces).
Business logic depends on these abstractions — never on concrete implementations.
Swap implementations in the DI container without touching use cases.
"""
from abc import ABC, abstractmethod
from src.domain.entities import Document, Employee, Goal
from src.domain.value_objects import DocumentReference, EmployeeContext


class DocumentRepository(ABC):
    """Port for accessing policy/strategy documents."""

    @abstractmethod
    def get_all(self) -> list[Document]:
        ...

    @abstractmethod
    def get_by_id(self, document_id: str) -> Document | None:
        ...

    @abstractmethod
    def get_by_department(self, department: str) -> list[Document]:
        ...


class EmployeeRepository(ABC):
    """Port for accessing employee data."""

    @abstractmethod
    def get_by_id(self, employee_id: str) -> Employee | None:
        ...

    @abstractmethod
    def get_all(self) -> list[Employee]:
        ...


class GoalRepository(ABC):
    """Port for persisting and retrieving goals."""

    @abstractmethod
    def save(self, goal: Goal) -> Goal:
        ...

    @abstractmethod
    def get_by_employee(self, employee_id: str) -> list[Goal]:
        ...

    @abstractmethod
    def get_by_id(self, goal_id: str) -> Goal | None:
        ...


class KPIRepository(ABC):
    """Placeholder port for KPI catalog integration."""

    @abstractmethod
    def get_kpis_for_department(self, department: str) -> list[dict]:
        ...


class GoalHistoryRepository(ABC):
    """Placeholder port for goal change history."""

    @abstractmethod
    def record_event(self, goal_id: str, event_type: str, payload: dict) -> None:
        ...
        

class RetrievalService(ABC):
    """Port for document retrieval (keyword-based now, vector-based later)."""

    @abstractmethod
    def retrieve(
        self,
        query: str,
        department: str | None = None,
        top_k: int = 3,
    ) -> list[DocumentReference]:
        ...


class GoalEvaluationService(ABC):
    """Port for goal evaluation (can be backed by rules or LLM)."""

    @abstractmethod
    def evaluate_goal(
        self,
        goal_text: str,
        position: str,
        department: str,
        quarter: str,
        year: int,
    ) -> "GoalEvaluationResult":  # type: ignore[name-defined]  # noqa: F821
        ...


class GoalGenerationService(ABC):
    """Port for goal generation."""

    @abstractmethod
    def generate_goals(self, context: EmployeeContext) -> list["GeneratedGoalResult"]:  # type: ignore[name-defined]  # noqa: F821
        ...


class LLMClient(ABC):
    """Port for optional LLM backend (mock by default)."""

    @abstractmethod
    def rewrite_goal(self, goal_text: str, context: dict) -> str:
        ...

    @abstractmethod
    def generate_goal_text(self, prompt: str) -> str:
        ...
