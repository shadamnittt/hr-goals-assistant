from dataclasses import dataclass, field
from src.domain.enums.smart import SmartCriterion
from src.domain.enums.goal_status import GoalStatus
from src.domain.value_objects import SmartScore, CriterionResult, DocumentReference


@dataclass
class GoalEvaluation:
    """Result of evaluating a single goal against SMART criteria."""
    goal_text: str
    criteria_results: list[CriterionResult]
    smart_score: SmartScore
    rewritten_goal: str
    recommendations: list[str]

    @property
    def weak_criteria(self) -> list[SmartCriterion]:
        return [r.criterion for r in self.criteria_results if not r.passed]

    @property
    def is_smart_compliant(self) -> bool:
        return self.smart_score.value >= 0.6


@dataclass
class GeneratedGoal:
    """A goal generated for an employee."""
    goal_text: str
    smart_score: SmartScore
    source_document: DocumentReference
    explanation: str
    criteria_results: list[CriterionResult] = field(default_factory=list)


@dataclass
class BatchEvaluationResult:
    """Result of batch evaluation of multiple goals."""
    employee_id: str | None
    evaluations: list[GoalEvaluation]
    average_smart_score: float
    weak_criteria_summary: dict[SmartCriterion, int]  
    improvement_suggestions: list[str]


@dataclass
class Document:
    """A policy/strategy document stored in the knowledge base."""
    document_id: str
    title: str
    content: str
    department: str | None
    tags: list[str] = field(default_factory=list)


@dataclass
class Employee:
    """Employee entity."""
    employee_id: str
    full_name: str
    position: str
    department: str
    manager_id: str | None = None


@dataclass
class Goal:
    """A persisted employee goal."""
    goal_id: str
    employee_id: str
    goal_text: str
    quarter: str
    year: int
    status: GoalStatus = GoalStatus.DRAFT
    smart_score: float | None = None
