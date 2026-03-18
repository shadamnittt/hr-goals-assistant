"""
Use case: batch-evaluate a list of employee goals.

This service reuses the single-goal evaluation use case and builds an aggregated
summary for manager-level review.
"""
from collections import Counter

from src.application.dto import BatchEvaluationDTO
from src.application.use_cases.evaluate_goal import EvaluateGoalUseCase
from src.domain.services.portfolio_analyzer import PortfolioAnalyzerService


class BatchEvaluateGoalsUseCase:
    def __init__(self, evaluate_use_case: EvaluateGoalUseCase) -> None:
        self._evaluate_use_case = evaluate_use_case
        self._portfolio_analyzer = PortfolioAnalyzerService()

    def execute(
        self,
        employee_id: str | None,
        goals: list[str],
        position: str,
        department: str,
        quarter: str,
        year: int,
    ) -> BatchEvaluationDTO:
        evaluations = [
            self._evaluate_use_case.execute(
                goal_text=goal,
                position=position,
                department=department,
                quarter=quarter,
                year=year,
            )
            for goal in goals
        ]

        average_smart_score = round(
            sum(item.smart_score for item in evaluations) / len(evaluations), 3
        ) if evaluations else 0.0

        weak_criteria_counter = Counter()
        for evaluation in evaluations:
            weak_criteria_counter.update(evaluation.weak_criteria)

        improvement_suggestions = self._build_improvement_suggestions(
            weak_criteria_summary=dict(weak_criteria_counter)
        )

        portfolio_analysis = self._portfolio_analyzer.analyze(evaluations)

        return BatchEvaluationDTO(
            employee_id=employee_id,
            evaluations=evaluations,
            average_smart_score=average_smart_score,
            weak_criteria_summary=dict(weak_criteria_counter),
            improvement_suggestions=improvement_suggestions,
            portfolio_analysis=portfolio_analysis,
        )

    def _build_improvement_suggestions(
        self,
        weak_criteria_summary: dict[str, int],
    ) -> list[str]:
        suggestions: list[str] = []

        if weak_criteria_summary.get("specific", 0) > 0:
            suggestions.append(
                "Сделай формулировки целей более конкретными: указывай действие, объект изменения и ожидаемый результат."
            )

        if weak_criteria_summary.get("measurable", 0) > 0:
            suggestions.append(
                "Добавь количественные ориентиры: проценты, сроки, объёмы, KPI или изменение от базового значения."
            )

        if weak_criteria_summary.get("achievable", 0) > 0:
            suggestions.append(
                "Проверь реалистичность целей: уточни масштаб, доступные ресурсы и ожидаемый объём результата за квартал."
            )

        if weak_criteria_summary.get("time_bound", 0) > 0:
            suggestions.append(
                "Добавь чёткие сроки выполнения для всех целей: квартал, дату или ограниченный временной интервал."
            )

        if not suggestions:
            suggestions.append(
                "Набор целей выглядит сбалансированным по SMART-критериям."
            )

        return suggestions