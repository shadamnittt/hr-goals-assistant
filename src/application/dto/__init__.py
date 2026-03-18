from dataclasses import dataclass, field


@dataclass
class CriterionResultDTO:
    criterion: str
    score: float
    passed: bool
    explanation: str
    recommendation: str


@dataclass
class GoalEvaluationDTO:
    goal_text: str
    smart_score: float
    smart_label: str
    criteria: list[CriterionResultDTO]
    rewritten_goal: str
    recommendations: list[str]
    weak_criteria: list[str]
    goal_type: str
    strategic_alignment_score: float
    strategic_alignment_label: str
    strategic_alignment_reason: str


@dataclass
class DocumentReferenceDTO:
    document_id: str
    title: str
    excerpt: str
    relevance_score: float


@dataclass
class GeneratedGoalDTO:
    goal_text: str
    smart_score: float
    smart_label: str
    source_document: DocumentReferenceDTO
    explanation: str
    criteria: list[CriterionResultDTO] = field(default_factory=list)


@dataclass
class PortfolioDuplicateDTO:
    first_goal: str
    second_goal: str
    similarity_score: float
    duplicate_risk: str
    reason: str


@dataclass
class PortfolioAnalysisDTO:
    goals_count: int
    average_smart_score: float
    average_alignment_score: float
    goal_type_distribution: dict[str, int]
    weak_criteria_summary: dict[str, int]
    duplicate_pairs: list[PortfolioDuplicateDTO]
    portfolio_warnings: list[str]
    portfolio_recommendations: list[str]


@dataclass
class BatchEvaluationDTO:
    employee_id: str | None
    evaluations: list[GoalEvaluationDTO]
    average_smart_score: float
    weak_criteria_summary: dict[str, int]
    improvement_suggestions: list[str]
    portfolio_analysis: PortfolioAnalysisDTO


@dataclass
class DepartmentDashboardItemDTO:
    department: str
    goals_count: int
    average_smart_score: float
    average_alignment_score: float
    weak_criteria_summary: dict[str, int]
    goal_type_distribution: dict[str, int]
    duplicate_risk_count: int
    maturity_label: str


@dataclass
class DashboardDTO:
    quarter: str
    year: int
    total_goals_analyzed: int
    departments: list[DepartmentDashboardItemDTO]