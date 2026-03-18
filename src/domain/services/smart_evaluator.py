"""
Pure domain service for SMART criterion evaluation.

This service contains only local heuristic business rules.
It is intentionally deterministic and stable for hackathon demo scenarios.
"""
import re

from src.domain.enums.smart import SmartCriterion
from src.domain.value_objects import CriterionResult, SmartScore


MEASURABLE_PATTERNS = [
    r"\d+\s*%",
    r"\d+\s*(days?|weeks?|months?|hours?|minutes?|дней|недель|месяцев|часов|минут)",
    r"\d+\s*(tasks?|tickets?|issues?|items?|users?|clients?|services?|roles?|задач|тикетов|заявок|сервисов)",
    r"\b(from|to|by|с|до|на)\s+\d+",
    r"\b(kpi|sla|mttr|uptime|coverage|nps|attrition|budget|roi)\b",
]

TIME_PATTERNS = [
    r"\bq[1-4]\b",
    r"\bend of q[1-4]\b",
    r"\bby q[1-4]\b",
    r"\bq[1-4]\s+20\d{2}\b",
    r"\bend of q[1-4]\s+20\d{2}\b",
    r"\bby (the end of )?q[1-4](\s+20\d{2})?\b",
    r"\bдо конца\s+[1-4]\s*квартала\b",
    r"\bдо конца\s+q[1-4]\b",
    r"\bв\s+[1-4]\s*квартале\s+20\d{2}\b",
    r"\bдо\b.{0,25}\b20\d{2}\b",
    r"\bby\b.{0,25}\b20\d{2}\b",
    r"\bwithin\s+\d+\s*(days?|weeks?|months?)\b",
    r"\bв течение\s+\d+\s*(дней|недель|месяцев)\b",
    r"\bdeadline\b",
    r"\bdue\b",
    r"\bсрок\b",
    r"\bне позднее\b",
    r"\b\d{1,2}[./-]\d{1,2}([./-]\d{2,4})?\b",
]

VAGUE_TERMS = [
    "improve",
    "enhance",
    "increase",
    "better",
    "good",
    "optimize",
    "support",
    "help",
    "contribute",
    "work on",
    "focus on",
    "deal with",
    "улучшить",
    "повысить",
    "оптимизировать",
    "поддержать",
    "помочь",
    "усилить",
    "проработать",
]

SPECIFIC_VERBS = [
    "implement",
    "develop",
    "deliver",
    "complete",
    "migrate",
    "deploy",
    "refactor",
    "reduce",
    "achieve",
    "launch",
    "build",
    "design",
    "establish",
    "create",
    "automate",
    "integrate",
    "train",
    "hire",
    "внедрить",
    "снизить",
    "достичь",
    "запустить",
    "разработать",
    "автоматизировать",
    "сократить",
    "обеспечить",
    "реализовать",
]


class SmartEvaluatorService:
    """
    Evaluate a goal text against each SMART criterion using heuristic rules.
    """

    def __init__(self, domain_terms: list[str] | None = None) -> None:
        self.domain_terms = [term.lower() for term in (domain_terms or [])]

    def evaluate(
        self,
        goal_text: str,
        position: str = "",
        department: str = "",
        quarter: str = "",
        year: int | None = None,
    ) -> tuple[list[CriterionResult], SmartScore]:
        text_lower = goal_text.lower()

        results = [
            self._evaluate_specific(goal_text, text_lower),
            self._evaluate_measurable(goal_text, text_lower),
            self._evaluate_achievable(goal_text, text_lower, position, department),
            self._evaluate_relevant(goal_text, text_lower, department),
            self._evaluate_time_bound(goal_text, text_lower, quarter, year),
        ]

        scores = {result.criterion: result.score for result in results}
        smart_score = SmartScore.from_criteria_scores(scores)
        return results, smart_score

    def _evaluate_specific(self, text: str, text_lower: str) -> CriterionResult:
        score = 0.45

        has_specific_verb = any(
            re.search(rf"\b{verb}\b", text_lower) for verb in SPECIFIC_VERBS
        )
        vague_count = sum(
            1 for term in VAGUE_TERMS if re.search(rf"\b{re.escape(term)}\b", text_lower)
        )
        word_count = len(text.split())

        if has_specific_verb:
            score += 0.25

        if vague_count == 0:
            score += 0.15
        elif vague_count >= 2:
            score -= 0.20

        if word_count < 6:
            score -= 0.30
        elif word_count >= 10:
            score += 0.10

        if any(term in text_lower for term in self.domain_terms):
            score += 0.10

        score = max(0.0, min(1.0, score))
        passed = score >= 0.5

        explanation = (
            "Цель содержит понятное действие и достаточный бизнес-контекст."
            if passed
            else "Цель сформулирована слишком размыто. Нужны конкретное действие и ожидаемый результат."
        )
        recommendation = (
            ""
            if passed
            else "Уточни, что именно должно быть сделано, какой результат должен быть достигнут и в каком бизнес-контексте."
        )

        return CriterionResult(
            criterion=SmartCriterion.SPECIFIC,
            score=round(score, 3),
            passed=passed,
            explanation=explanation,
            recommendation=recommendation,
        )

    def _evaluate_measurable(self, text: str, text_lower: str) -> CriterionResult:
        score = 0.15

        matches = sum(
            1 for pattern in MEASURABLE_PATTERNS if re.search(pattern, text_lower)
        )

        if re.search(r"\d+\s*%", text_lower):
            score += 0.35

        if re.search(r"\b(from|с)\b.{0,15}\b(to|до)\b", text_lower):
            score += 0.20

        if re.search(r"\b(at least|no more than|less than|greater than|>=|<=|не менее|не более|не выше|не ниже)\b", text_lower):
            score += 0.15

        score += min(matches * 0.15, 0.45)
        score = max(0.0, min(1.0, score))
        passed = score >= 0.5

        explanation = (
            "Цель содержит измеримый показатель, метрику или количественный ориентир."
            if passed
            else "В цели нет измеримого результата. Добавь число, процент, изменение от базового значения или KPI."
        )
        recommendation = (
            ""
            if passed
            else "Добавь измеримый ориентир: процент, количество, изменение 'с X до Y' или целевой KPI."
        )

        return CriterionResult(
            criterion=SmartCriterion.MEASURABLE,
            score=round(score, 3),
            passed=passed,
            explanation=explanation,
            recommendation=recommendation,
        )

    def _evaluate_achievable(
        self,
        text: str,
        text_lower: str,
        position: str,
        department: str,
    ) -> CriterionResult:
        score = 0.60

        extreme_patterns = [
            r"\b100%\b",
            r"\b10x\b",
            r"\btriple\b",
            r"\bquadruple\b",
            r"\bв 10 раз\b",
            r"\bв 5 раз\b",
        ]
        if any(re.search(pattern, text_lower) for pattern in extreme_patterns):
            score -= 0.20

        if re.search(r"\b(all|every|entire company|zero incidents|вся компания|все процессы|ноль инцидентов)\b", text_lower):
            score -= 0.15

        if len(text.split()) < 5:
            score -= 0.20

        score = max(0.0, min(1.0, score))
        passed = score >= 0.5

        explanation = (
            "Цель выглядит реалистичной для текущей роли и периода."
            if passed
            else "Цель может быть слишком амбициозной или в ней недостаточно контекста для оценки реалистичности."
        )
        recommendation = (
            ""
            if passed
            else "Уточни масштаб, ограничения, ресурсы и почему цель достижима в рамках текущего квартала."
        )

        return CriterionResult(
            criterion=SmartCriterion.ACHIEVABLE,
            score=round(score, 3),
            passed=passed,
            explanation=explanation,
            recommendation=recommendation,
        )

    def _evaluate_relevant(
        self,
        text: str,
        text_lower: str,
        department: str,
    ) -> CriterionResult:
        score = 0.45
        dept_lower = department.lower()

        dept_keywords: dict[str, list[str]] = {
            "it": [
                "system",
                "software",
                "api",
                "deploy",
                "code",
                "test",
                "performance",
                "database",
                "incident",
                "sla",
                "uptime",
                "service",
                "automation",
                "ci/cd",
                "security",
                "система",
                "сервис",
                "производительность",
                "инцидент",
                "автоматизация",
                "безопасность",
            ],
            "hr": [
                "employee",
                "recruitment",
                "onboarding",
                "training",
                "engagement",
                "retention",
                "hire",
                "performance review",
                "enps",
                "сотрудник",
                "найм",
                "адаптация",
                "обучение",
                "вовлеченность",
                "удержание",
            ],
            "finance": [
                "budget",
                "cost",
                "revenue",
                "expense",
                "forecast",
                "audit",
                "cash",
                "savings",
                "roi",
                "kpi",
                "бюджет",
                "затраты",
                "выручка",
                "расходы",
                "прогноз",
                "аудит",
            ],
            "marketing": [
                "campaign",
                "lead",
                "brand",
                "content",
                "social",
                "conversion",
                "seo",
                "traffic",
            ],
            "sales": [
                "revenue",
                "client",
                "deal",
                "pipeline",
                "quota",
                "lead",
                "conversion",
                "crm",
            ],
        }

        matched_dept = None
        for dept_name, keywords in dept_keywords.items():
            if dept_name in dept_lower and any(keyword in text_lower for keyword in keywords):
                matched_dept = dept_name
                score += 0.30
                break

        if any(term in text_lower for term in self.domain_terms):
            score += 0.20

        if matched_dept is None and self.domain_terms:
            score += 0.05

        score = max(0.0, min(1.0, score))
        passed = score >= 0.5

        explanation = (
            "Цель связана с задачами подразделения и бизнес-контекстом."
            if passed
            else "Связь цели с задачами подразделения или бизнес-контекстом выражена слабо."
        )
        recommendation = (
            ""
            if passed
            else "Свяжи цель с KPI подразделения, функциональными обязанностями роли или стратегическими приоритетами."
        )

        return CriterionResult(
            criterion=SmartCriterion.RELEVANT,
            score=round(score, 3),
            passed=passed,
            explanation=explanation,
            recommendation=recommendation,
        )

    def _evaluate_time_bound(
        self,
        text: str,
        text_lower: str,
        quarter: str,
        year: int | None,
    ) -> CriterionResult:
        score = 0.05

        matches = sum(1 for pattern in TIME_PATTERNS if re.search(pattern, text_lower))
        score += min(matches * 0.22, 0.75)

        quarter_lower = quarter.lower().strip() if quarter else ""
        year_text = str(year) if year else ""

        if quarter_lower and quarter_lower in text_lower:
            score += 0.20

        if year_text and year_text in text_lower:
            score += 0.10

        score = max(0.0, min(1.0, score))
        passed = score >= 0.5

        explanation = (
            "Цель содержит понятный срок исполнения."
            if passed
            else "В цели нет чёткого срока. Без срока цель сложнее планировать, отслеживать и оценивать."
        )
        recommendation = (
            ""
            if passed
            else f"Добавь срок, например: 'до конца {quarter} {year}' или конкретную календарную дату."
        )

        return CriterionResult(
            criterion=SmartCriterion.TIME_BOUND,
            score=round(score, 3),
            passed=passed,
            explanation=explanation,
            recommendation=recommendation,
        )