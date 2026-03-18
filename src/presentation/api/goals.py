from fastapi import APIRouter, Depends, Query

from src.domain.value_objects import EmployeeContext
from src.infrastructure.di.container import Container, get_container
from src.presentation.schemas import (
    BatchEvaluateRequest,
    BatchEvaluateResponse,
    CriterionResultResponse,
    DashboardResponse,
    DepartmentDashboardItemResponse,
    DocumentReferenceResponse,
    EvaluateGoalRequest,
    EvaluateGoalResponse,
    GenerateGoalsRequest,
    GenerateGoalsResponse,
    GeneratedGoalResponse,
    PortfolioAnalysisResponse,
    PortfolioDuplicateResponse,
)

router = APIRouter(prefix="/goals", tags=["Goals"])


def _map_criteria(criteria) -> list[CriterionResultResponse]:
    return [
        CriterionResultResponse(
            criterion=criterion.criterion,
            score=criterion.score,
            passed=criterion.passed,
            explanation=criterion.explanation,
            recommendation=criterion.recommendation,
        )
        for criterion in criteria
    ]


@router.post(
    "/evaluate",
    response_model=EvaluateGoalResponse,
    summary="Evaluate a single goal against SMART criteria",
)
def evaluate_goal(
    request: EvaluateGoalRequest,
    container: Container = Depends(get_container),
) -> EvaluateGoalResponse:
    result = container.evaluate_goal_uc.execute(
        goal_text=request.goal_text,
        position=request.position,
        department=request.department,
        quarter=request.quarter,
        year=request.year,
    )

    return EvaluateGoalResponse(
        goal_text=result.goal_text,
        smart_score=result.smart_score,
        smart_label=result.smart_label,
        criteria=_map_criteria(result.criteria),
        rewritten_goal=result.rewritten_goal,
        recommendations=result.recommendations,
        weak_criteria=result.weak_criteria,
        goal_type=result.goal_type,
        strategic_alignment_score=result.strategic_alignment_score,
        strategic_alignment_label=result.strategic_alignment_label,
        strategic_alignment_reason=result.strategic_alignment_reason,
    )


@router.post(
    "/generate",
    response_model=GenerateGoalsResponse,
    summary="Generate SMART goals for an employee",
)
def generate_goals(
    request: GenerateGoalsRequest,
    container: Container = Depends(get_container),
) -> GenerateGoalsResponse:
    context = EmployeeContext(
        position=request.position,
        department=request.department,
        quarter=request.quarter,
        year=request.year,
        quarter_priorities=request.quarter_priorities,
        manager_goals=request.manager_goals,
        employee_id=request.employee_id,
    )

    goals = container.generate_goals_uc.execute(context)

    return GenerateGoalsResponse(
        goals=[
            GeneratedGoalResponse(
                goal_text=goal.goal_text,
                smart_score=goal.smart_score,
                smart_label=goal.smart_label,
                source_document=DocumentReferenceResponse(
                    document_id=goal.source_document.document_id,
                    title=goal.source_document.title,
                    excerpt=goal.source_document.excerpt,
                    relevance_score=goal.source_document.relevance_score,
                ),
                explanation=goal.explanation,
                criteria=_map_criteria(goal.criteria),
            )
            for goal in goals
        ],
        total=len(goals),
    )


@router.post(
    "/batch-evaluate",
    response_model=BatchEvaluateResponse,
    summary="Batch-evaluate multiple goals",
)
def batch_evaluate(
    request: BatchEvaluateRequest,
    container: Container = Depends(get_container),
) -> BatchEvaluateResponse:
    result = container.batch_evaluate_uc.execute(
        employee_id=request.employee_id,
        goals=request.goals,
        position=request.position,
        department=request.department,
        quarter=request.quarter,
        year=request.year,
    )

    return BatchEvaluateResponse(
        employee_id=result.employee_id,
        evaluations=[
            EvaluateGoalResponse(
                goal_text=evaluation.goal_text,
                smart_score=evaluation.smart_score,
                smart_label=evaluation.smart_label,
                criteria=_map_criteria(evaluation.criteria),
                rewritten_goal=evaluation.rewritten_goal,
                recommendations=evaluation.recommendations,
                weak_criteria=evaluation.weak_criteria,
                goal_type=evaluation.goal_type,
                strategic_alignment_score=evaluation.strategic_alignment_score,
                strategic_alignment_label=evaluation.strategic_alignment_label,
                strategic_alignment_reason=evaluation.strategic_alignment_reason,
            )
            for evaluation in result.evaluations
        ],
        average_smart_score=result.average_smart_score,
        weak_criteria_summary=result.weak_criteria_summary,
        improvement_suggestions=result.improvement_suggestions,
        portfolio_analysis=PortfolioAnalysisResponse(
            goals_count=result.portfolio_analysis.goals_count,
            average_smart_score=result.portfolio_analysis.average_smart_score,
            average_alignment_score=result.portfolio_analysis.average_alignment_score,
            goal_type_distribution=result.portfolio_analysis.goal_type_distribution,
            weak_criteria_summary=result.portfolio_analysis.weak_criteria_summary,
            duplicate_pairs=[
                PortfolioDuplicateResponse(
                    first_goal=pair.first_goal,
                    second_goal=pair.second_goal,
                    similarity_score=pair.similarity_score,
                    duplicate_risk=pair.duplicate_risk,
                    reason=pair.reason,
                )
                for pair in result.portfolio_analysis.duplicate_pairs
            ],
            portfolio_warnings=result.portfolio_analysis.portfolio_warnings,
            portfolio_recommendations=result.portfolio_analysis.portfolio_recommendations,
        ),
    )


@router.get(
    "/dashboard",
    response_model=DashboardResponse,
    summary="Build manager dashboard analytics for the current quarter",
)
def get_dashboard(
    quarter: str = Query(default="Q2", description="Quarter, for example Q2"),
    year: int = Query(default=2026, ge=2020, le=2030, description="Year"),
    container: Container = Depends(get_container),
) -> DashboardResponse:
    result = container.dashboard_uc.execute(quarter=quarter, year=year)

    return DashboardResponse(
        quarter=result.quarter,
        year=result.year,
        total_goals_analyzed=result.total_goals_analyzed,
        departments=[
            DepartmentDashboardItemResponse(
                department=item.department,
                goals_count=item.goals_count,
                average_smart_score=item.average_smart_score,
                average_alignment_score=item.average_alignment_score,
                weak_criteria_summary=item.weak_criteria_summary,
                goal_type_distribution=item.goal_type_distribution,
                duplicate_risk_count=item.duplicate_risk_count,
                maturity_label=item.maturity_label,
            )
            for item in result.departments
        ],
    )