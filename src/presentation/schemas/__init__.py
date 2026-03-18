from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class EvaluateGoalRequest(BaseModel):
    goal_text: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="The goal text to evaluate.",
    )
    position: str = Field(..., description="Employee's job position.")
    department: str = Field(..., description="Employee's department.")
    quarter: str = Field(default="Q4", description="Quarter context, e.g. Q2.")
    year: int = Field(default=2026, ge=2020, le=2030, description="Year context.")

    model_config = {
        "json_schema_extra": {
            "example": {
                "goal_text": "Улучшить производительность системы",
                "position": "Бэкенд-разработчик",
                "department": "IT",
                "quarter": "Q2",
                "year": 2026,
            }
        }
    }


class GenerateGoalsRequest(BaseModel):
    employee_id: Optional[str] = Field(None, description="Optional employee identifier.")
    position: str
    department: str
    quarter: str = "Q4"
    year: int = Field(default=2026, ge=2020, le=2030)
    quarter_priorities: list[str] = Field(
        default_factory=list,
        description="Current quarter priorities.",
    )
    manager_goals: list[str] = Field(
        default_factory=list,
        description="Manager's goals for context.",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "employee_id": "emp-001",
                "position": "Бэкенд-разработчик",
                "department": "IT",
                "quarter": "Q2",
                "year": 2026,
                "quarter_priorities": ["снижение затрат", "цифровизация"],
                "manager_goals": ["Сократить среднее время решения инцидентов на 20%"],
            }
        }
    }


class BatchEvaluateRequest(BaseModel):
    employee_id: Optional[str] = None
    position: str
    department: str
    quarter: str = "Q4"
    year: int = Field(default=2026, ge=2020, le=2030)
    goals: list[str] = Field(
        ...,
        min_length=1,
        description="List of goal texts to evaluate.",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "employee_id": "123",
                "position": "Бэкенд-разработчик",
                "department": "IT",
                "quarter": "Q2",
                "year": 2026,
                "goals": [
                    "Улучшить производительность системы",
                    "Увеличить покрытие тестами до 80% до конца Q2 2026"
                ],
            }
        }
    }


class DashboardRequest(BaseModel):
    quarter: str = "Q2"
    year: int = Field(default=2026, ge=2020, le=2030)


class CriterionResultResponse(BaseModel):
    criterion: str
    score: float
    passed: bool
    explanation: str
    recommendation: str


class EvaluateGoalResponse(BaseModel):
    goal_text: str
    smart_score: float
    smart_label: str
    criteria: list[CriterionResultResponse]
    rewritten_goal: str
    recommendations: list[str]
    weak_criteria: list[str]
    goal_type: str
    strategic_alignment_score: float
    strategic_alignment_label: str
    strategic_alignment_reason: str


class DocumentReferenceResponse(BaseModel):
    document_id: str
    title: str
    excerpt: str
    relevance_score: float


class GeneratedGoalResponse(BaseModel):
    goal_text: str
    smart_score: float
    smart_label: str
    source_document: DocumentReferenceResponse
    explanation: str
    criteria: list[CriterionResultResponse]


class GenerateGoalsResponse(BaseModel):
    goals: list[GeneratedGoalResponse]
    total: int


class PortfolioDuplicateResponse(BaseModel):
    first_goal: str
    second_goal: str
    similarity_score: float
    duplicate_risk: str
    reason: str


class PortfolioAnalysisResponse(BaseModel):
    goals_count: int
    average_smart_score: float
    average_alignment_score: float
    goal_type_distribution: dict[str, int]
    weak_criteria_summary: dict[str, int]
    duplicate_pairs: list[PortfolioDuplicateResponse]
    portfolio_warnings: list[str]
    portfolio_recommendations: list[str]


class BatchEvaluateResponse(BaseModel):
    employee_id: Optional[str]
    evaluations: list[EvaluateGoalResponse]
    average_smart_score: float
    weak_criteria_summary: dict[str, int]
    improvement_suggestions: list[str]
    portfolio_analysis: PortfolioAnalysisResponse


class DepartmentDashboardItemResponse(BaseModel):
    department: str
    goals_count: int
    average_smart_score: float
    average_alignment_score: float
    weak_criteria_summary: dict[str, int]
    goal_type_distribution: dict[str, int]
    duplicate_risk_count: int
    maturity_label: str


class DashboardResponse(BaseModel):
    quarter: str
    year: int
    total_goals_analyzed: int
    departments: list[DepartmentDashboardItemResponse]


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):
    status: str
    service: str
    version: str
    mode: str
    checks: dict
    missing_files: list[str]