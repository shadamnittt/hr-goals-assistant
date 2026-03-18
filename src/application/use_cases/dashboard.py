"""
Use case: build a lightweight manager dashboard for the hackathon MVP.

The dashboard is API-first and designed to be shown in Swagger without a
separate frontend application.

Important implementation note for reviewers:
- the dashboard is built on top of synthetic portfolio data
- the current MVP is intentionally local JSON-backed
- production repositories and external adapters can be swapped later
  without changing the application or domain logic
"""
from collections import Counter

from src.application.dto import DashboardDTO, DepartmentDashboardItemDTO
from src.application.use_cases.evaluate_goal import EvaluateGoalUseCase
from src.domain.services.portfolio_analyzer import PortfolioAnalyzerService


class BuildDashboardUseCase:
    def __init__(self, evaluate_use_case: EvaluateGoalUseCase) -> None:
        self._evaluate_use_case = evaluate_use_case
        self._portfolio_analyzer = PortfolioAnalyzerService()

    def execute(self, quarter: str, year: int) -> DashboardDTO:
        """
        Build a dashboard from local synthetic demo portfolios.
        """
        demo_portfolios = self._demo_portfolios()

        department_items: list[DepartmentDashboardItemDTO] = []
        total_goals_analyzed = 0

        for department, payload in demo_portfolios.items():
            position = payload["position"]
            goals = payload["goals"]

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

            total_goals_analyzed += len(evaluations)
            weak_summary = Counter()
            goal_type_distribution = Counter()

            for evaluation in evaluations:
                weak_summary.update(evaluation.weak_criteria)
                goal_type_distribution.update([evaluation.goal_type])

            duplicate_pairs = self._portfolio_analyzer.analyze(evaluations).duplicate_pairs
            average_smart_score = round(
                sum(item.smart_score for item in evaluations) / len(evaluations), 3
            )
            average_alignment_score = round(
                sum(item.strategic_alignment_score for item in evaluations) / len(evaluations), 3
            )

            department_items.append(
                DepartmentDashboardItemDTO(
                    department=department,
                    goals_count=len(evaluations),
                    average_smart_score=average_smart_score,
                    average_alignment_score=average_alignment_score,
                    weak_criteria_summary=dict(weak_summary),
                    goal_type_distribution=dict(goal_type_distribution),
                    duplicate_risk_count=len(duplicate_pairs),
                    maturity_label=self._maturity_label(average_smart_score, average_alignment_score),
                )
            )

        return DashboardDTO(
            quarter=quarter,
            year=year,
            total_goals_analyzed=total_goals_analyzed,
            departments=department_items,
        )

    def _maturity_label(self, smart_score: float, alignment_score: float) -> str:
        composite = (smart_score * 0.7) + (alignment_score * 0.3)

        if composite >= 0.8:
            return "high"
        if composite >= 0.6:
            return "medium"
        return "low"

    def _demo_portfolios(self) -> dict[str, dict]:
        """
        Local synthetic demo data for the manager dashboard.

        This is intentionally embedded for the hackathon MVP so the dashboard
        always has meaningful data even without a database.
        """
        return {
            "IT": {
                "position": "Backend Developer",
                "goals": [
                    "Сократить среднее время решения P1-инцидентов на 20% до конца Q2 2026.",
                    "Увеличить покрытие автотестами ключевых сервисов до 80% до конца Q2 2026.",
                    "Сократить среднее время вывода изменений в production на 30% до конца Q2 2026.",
                    "Внедрить автоматическую проверку уязвимостей в CI/CD и устранить 100% критичных замечаний до конца Q2 2026.",
                ],
            },
            "HR": {
                "position": "HR Business Partner",
                "goals": [
                    "Сократить средний срок закрытия критичных вакансий на 20% до конца Q2 2026.",
                    "Повысить eNPS сотрудников на 10 пунктов до конца Q2 2026.",
                    "Автоматизировать 3 приоритетных ручных HR-процесса до конца Q2 2026.",
                ],
            },
            "Finance": {
                "position": "Financial Analyst",
                "goals": [
                    "Снизить операционные затраты подразделения на 10% до конца Q2 2026.",
                    "Сократить срок подготовки ежемесячной управленческой отчётности до 3 рабочих дней до конца Q2 2026.",
                    "Повысить точность прогноза расходов до уровня не ниже 95% до конца Q2 2026.",
                ],
            },
        }