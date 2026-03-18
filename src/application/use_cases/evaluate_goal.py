"""
Use case: evaluate a single employee goal against SMART criteria.

This use case orchestrates:
- SMART evaluation
- goal type classification
- strategic alignment estimation
- goal rewrite generation
- DTO assembly for the API layer
"""
from src.application.dto import CriterionResultDTO, GoalEvaluationDTO
from src.application.interfaces import LLMClient
from src.infrastructure.dictionary.provider import DomainKnowledgeProvider
from src.domain.services.smart_evaluator import SmartEvaluatorService


class EvaluateGoalUseCase:
    def __init__(
        self,
        knowledge_provider: DomainKnowledgeProvider,
        llm_client: LLMClient,
    ) -> None:
        self._knowledge = knowledge_provider
        self._llm = llm_client

    def execute(
        self,
        goal_text: str,
        position: str,
        department: str,
        quarter: str,
        year: int,
    ) -> GoalEvaluationDTO:
        domain_terms = self._knowledge.get_terms_for_department(department)
        evaluator = SmartEvaluatorService(domain_terms=domain_terms)

        criteria_results, smart_score = evaluator.evaluate(
            goal_text=goal_text,
            position=position,
            department=department,
            quarter=quarter,
            year=year,
        )

        weak_criteria = [
            result.criterion.value
            for result in criteria_results
            if not result.passed
        ]

        goal_type = self._classify_goal_type(goal_text)
        alignment_score = self._calculate_alignment_score(
            goal_text=goal_text,
            position=position,
            department=department,
            domain_terms=domain_terms,
            smart_score=smart_score.value,
            weak_criteria=weak_criteria,
        )
        alignment_label = self._alignment_label(alignment_score)
        alignment_reason = self._build_alignment_reason(
            goal_text=goal_text,
            department=department,
            domain_terms=domain_terms,
            alignment_score=alignment_score,
            weak_criteria=weak_criteria,
        )

        rewritten = self._llm.rewrite_goal(
            goal_text=goal_text,
            context={
                "position": position,
                "department": department,
                "quarter": quarter,
                "year": year,
                "weak_criteria": weak_criteria,
                "domain_terms": domain_terms,
            },
        )

        recommendations = [
            result.recommendation
            for result in criteria_results
            if result.recommendation
        ]

        if not recommendations:
            recommendations = [
                "Цель сформулирована качественно. При необходимости можно дополнительно уточнить бизнес-контекст или KPI, но обязательная доработка не требуется."
            ]

        return GoalEvaluationDTO(
            goal_text=goal_text,
            smart_score=smart_score.value,
            smart_label=smart_score.label,
            criteria=[
                CriterionResultDTO(
                    criterion=result.criterion.value,
                    score=result.score,
                    passed=result.passed,
                    explanation=result.explanation,
                    recommendation=result.recommendation,
                )
                for result in criteria_results
            ],
            rewritten_goal=rewritten,
            recommendations=recommendations,
            weak_criteria=weak_criteria,
            goal_type=goal_type,
            strategic_alignment_score=alignment_score,
            strategic_alignment_label=alignment_label,
            strategic_alignment_reason=alignment_reason,
        )

    def _classify_goal_type(self, goal_text: str) -> str:
        text_lower = goal_text.lower()

        outcome_signals = [
            "reduce",
            "increase",
            "improve",
            "grow",
            "decrease",
            "raise",
            "lower",
            "%",
            "kpi",
            "sla",
            "mttr",
            "nps",
            "uptime",
            "coverage",
            "снизить",
            "увеличить",
            "повысить",
            "сократить",
            "улучшить",
            "доступность",
            "покрытие",
        ]
        output_signals = [
            "deliver",
            "launch",
            "complete",
            "implement",
            "create",
            "build",
            "deploy",
            "migrate",
            "integrate",
            "redesign",
            "внедрить",
            "реализовать",
            "запустить",
            "разработать",
            "создать",
            "автоматизировать",
        ]
        activity_signals = [
            "support",
            "participate",
            "assist",
            "work on",
            "focus on",
            "contribute",
            "analyze",
            "review",
            "поддерживать",
            "участвовать",
            "анализировать",
            "прорабатывать",
        ]

        if any(signal in text_lower for signal in outcome_signals):
            return "outcome"
        if any(signal in text_lower for signal in output_signals):
            return "output"
        if any(signal in text_lower for signal in activity_signals):
            return "activity"

        return "activity"

    def _calculate_alignment_score(
        self,
        goal_text: str,
        position: str,
        department: str,
        domain_terms: list[str],
        smart_score: float,
        weak_criteria: list[str],
    ) -> float:
        """
        Estimate whether the goal is aligned with role and department context.

        Important business rule:
        - weak vague goals should not receive inflated alignment
        - strong, role-relevant and measurable goals should not be unfairly downgraded
        """
        text_lower = goal_text.lower()
        score = 0.20

        department_keywords: dict[str, list[str]] = {
            "it": [
                "api",
                "service",
                "system",
                "incident",
                "uptime",
                "latency",
                "test",
                "deployment",
                "security",
                "automation",
                "ci/cd",
                "database",
                "сервис",
                "система",
                "инцидент",
                "доступность",
                "автотест",
                "автоматизация",
                "производительность",
                "покрытие тестами",
            ],
            "hr": [
                "employee",
                "onboarding",
                "hiring",
                "recruitment",
                "retention",
                "training",
                "engagement",
                "enps",
                "сотрудник",
                "адаптация",
                "найм",
                "удержание",
                "обучение",
                "вовлеченность",
            ],
            "finance": [
                "budget",
                "forecast",
                "cost",
                "expense",
                "roi",
                "revenue",
                "audit",
                "бюджет",
                "затраты",
                "расходы",
                "аудит",
                "прогноз",
                "отчётность",
            ],
        }

        role_keywords: dict[str, list[str]] = {
            "бэкенд-разработчик": [
                "api",
                "service",
                "database",
                "latency",
                "test",
                "deployment",
                "incident",
                "security",
                "сервис",
                "база данных",
                "покрытие тестами",
                "производительность",
                "ci/cd",
            ],
            "backend developer": [
                "api",
                "service",
                "database",
                "latency",
                "test",
                "deployment",
                "incident",
                "security",
                "покрытие тестами",
                "производительность",
            ],
            "backend engineer": [
                "api",
                "service",
                "database",
                "latency",
                "test",
                "deployment",
                "incident",
                "security",
            ],
            "финансовый аналитик": [
                "бюджет",
                "затраты",
                "прогноз",
                "отчётность",
                "эффективность",
                "roi",
            ],
            "hr бизнес-партнёр": [
                "сотрудник",
                "найм",
                "адаптация",
                "удержание",
                "обучение",
                "вовлеченность",
                "enps",
            ],
        }

        stop_terms = {"q1", "q2", "q3", "q4", "2025", "2026"}
        department_lower = department.lower()
        position_lower = position.lower()

        if department_lower in {"hr", "finance"}:
            score += 0.05

        for dept_name, keywords in department_keywords.items():
            if dept_name in department_lower and any(keyword in text_lower for keyword in keywords):
                score += 0.22
                break

        for role_name, keywords in role_keywords.items():
            if role_name in position_lower and any(keyword in text_lower for keyword in keywords):
                score += 0.18
                break

        matched_terms = [
            term for term in domain_terms
            if term.lower() in text_lower and term.lower() not in stop_terms
        ]
        if matched_terms:
            score += min(0.10 * len(matched_terms), 0.20)

        if any(token in text_lower for token in ["kpi", "sla", "mttr", "uptime", "%", "доступность", "покрытие", "инцидент"]):
            score += 0.10

        # Penalize vague/low-quality goals.
        if "specific" in weak_criteria:
            score -= 0.10
        if "measurable" in weak_criteria:
            score -= 0.06
        if "time_bound" in weak_criteria:
            score -= 0.06

        # Smart quality affects confidence.
        if smart_score < 0.5:
            score -= 0.10
        elif smart_score >= 0.75:
            score += 0.12
        elif smart_score >= 0.6:
            score += 0.06

        score = max(0.0, min(1.0, score))
        return round(score, 3)

    def _alignment_label(self, score: float) -> str:
        if score >= 0.8:
            return "strong"
        if score >= 0.6:
            return "moderate"
        return "weak"

    def _build_alignment_reason(
        self,
        goal_text: str,
        department: str,
        domain_terms: list[str],
        alignment_score: float,
        weak_criteria: list[str],
    ) -> str:
        text_lower = goal_text.lower()
        stop_terms = {"q1", "q2", "q3", "q4", "2025", "2026"}

        matched_terms = [
            term
            for term in domain_terms
            if term.lower() in text_lower and term.lower() not in stop_terms
        ][:3]

        quality_note = ""
        if "specific" in weak_criteria or "measurable" in weak_criteria or "time_bound" in weak_criteria:
            quality_note = " При этом формулировку цели стоит усилить по SMART-критериям."

        if alignment_score >= 0.8:
            if matched_terms:
                return (
                    f"Цель хорошо связана с контекстом подразделения {department} и использует релевантные термины: "
                    f"{', '.join(matched_terms)}.{quality_note}"
                )
            return (
                f"Цель хорошо связана с задачами подразделения {department} и отражает бизнес-контекст роли."
                f"{quality_note}"
            )

        if alignment_score >= 0.6:
            if matched_terms:
                return (
                    f"Цель умеренно связана с контекстом подразделения {department}; обнаружены релевантные термины: "
                    f"{', '.join(matched_terms)}.{quality_note}"
                )
            return (
                f"Цель в целом связана с подразделением {department}, но её можно сильнее привязать к KPI или стратегическим приоритетам."
                f"{quality_note}"
            )

        return (
            f"Связь цели с задачами подразделения {department} выражена слабо. "
            f"Добавь термины подразделения, KPI или стратегический контекст.{quality_note}"
        )