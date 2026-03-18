from dataclasses import dataclass, field
from src.domain.enums.smart import SmartCriterion


@dataclass(frozen=True)
class SmartScore:
    """Aggregated SMART score for a goal."""
    value: float  # 0.0 to 1.0

    def __post_init__(self) -> None:
        if not (0.0 <= self.value <= 1.0):
            raise ValueError(f"SmartScore must be between 0.0 and 1.0, got {self.value}")

    @property
    def label(self) -> str:
        if self.value >= 0.8:
            return "excellent"
        elif self.value >= 0.6:
            return "good"
        elif self.value >= 0.4:
            return "fair"
        else:
            return "poor"

    @classmethod
    def from_criteria_scores(cls, scores: dict[SmartCriterion, float]) -> "SmartScore":
        if not scores:
            return cls(value=0.0)
        avg = sum(scores.values()) / len(scores)
        return cls(value=round(avg, 3))


@dataclass(frozen=True)
class CriterionResult:
    """Evaluation result for a single SMART criterion."""
    criterion: SmartCriterion
    score: float        # 0.0 to 1.0
    passed: bool
    explanation: str
    recommendation: str


@dataclass(frozen=True)
class DocumentReference:
    """Reference to a source document."""
    document_id: str
    title: str
    excerpt: str
    relevance_score: float


@dataclass(frozen=True)
class EmployeeContext:
    """Contextual information about an employee for goal generation."""
    position: str
    department: str
    quarter: str
    year: int
    quarter_priorities: list[str] = field(default_factory=list)
    manager_goals: list[str] = field(default_factory=list)
    employee_id: str | None = None
