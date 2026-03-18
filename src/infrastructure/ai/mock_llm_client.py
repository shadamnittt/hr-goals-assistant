"""
Deterministic local mock for generation and rewriting.

This adapter is intentionally simple and predictable:
- no external API calls
- stable outputs for Swagger demos
- cleaner wording for Russian business-facing responses
"""
import re

from src.application.interfaces import LLMClient


class MockLLMClient(LLMClient):
    """
    Deterministic mock LLM client for local development.

    The implementation prioritizes:
    - stable output
    - Russian business phrasing
    - cleaner wording for goals and recommendations
    """

    def rewrite_goal(self, goal_text: str, context: dict) -> str:
        quarter = context.get("quarter", "Q4")
        year = context.get("year", 2026)
        weak_criteria = set(context.get("weak_criteria", []))

        goal_lower = goal_text.lower()

        if "test coverage" in goal_lower or "покрытие тестами" in goal_lower:
            return f"Увеличить покрытие тестами до 80% до конца {quarter} {year}."

        if "performance" in goal_lower or "производительность" in goal_lower:
            return f"Снизить среднее время отклика системы на 20% до конца {quarter} {year}."

        if "incident" in goal_lower or "инцидент" in goal_lower:
            return f"Сократить среднее время решения P1-инцидентов на 20% до конца {quarter} {year}."

        if "automation" in goal_lower or "автоматизац" in goal_lower:
            return f"Автоматизировать ключевой процесс подразделения и сократить ручные операции на 25% до конца {quarter} {year}."

        subject = self._normalize_subject(goal_text)

        if "measurable" in weak_criteria and "time_bound" in weak_criteria:
            return f"Достичь измеримого улучшения по направлению «{subject}» на 20% до конца {quarter} {year}."

        if "specific" in weak_criteria and "time_bound" in weak_criteria:
            return f"Реализовать инициативу по направлению «{subject}» и завершить внедрение до конца {quarter} {year}."

        if "specific" in weak_criteria and "measurable" in weak_criteria:
            return f"Улучшить показатель по направлению «{subject}» на 20%."

        return f"Реализовать улучшение по направлению «{subject}» с измеримым результатом до конца {quarter} {year}."

    def generate_goal_text(self, prompt: str) -> str:
        position = (self._parse_field(prompt, "Position") or "").lower()
        department = (self._parse_field(prompt, "Department") or "").lower()
        quarter_text = self._parse_field(prompt, "Quarter") or "Q4 2026"
        excerpt = self._parse_field(prompt, "Relevant document excerpt") or ""
        priorities = self._parse_field(prompt, "Quarter priorities") or ""
        manager_goals = self._parse_field(prompt, "Manager goals") or ""
        forced_topic = self._parse_field(prompt, "Forced topic") or ""

        quarter, year = self._split_quarter(quarter_text)

        topic = forced_topic or self._detect_topic(
            excerpt=excerpt,
            priorities=priorities,
            manager_goals=manager_goals,
            position=position,
            department=department,
        )

        return self._build_goal_by_topic(
            topic=topic,
            position=position,
            department=department,
            quarter=quarter,
            year=year,
        )

    def _build_goal_by_topic(
        self,
        topic: str,
        position: str,
        department: str,
        quarter: str,
        year: str,
    ) -> str:
        if topic == "incident_mttr":
            return f"Сократить среднее время решения P1-инцидентов на 20% до конца {quarter} {year}."

        if topic == "test_coverage":
            return f"Увеличить покрытие автотестами ключевых сервисов до 80% до конца {quarter} {year}."

        if topic == "deployment_speed":
            return f"Сократить среднее время вывода изменений в production на 30% до конца {quarter} {year}."

        if topic == "technical_debt":
            return f"Снизить объём технического долга по критичным сервисам на 20% до конца {quarter} {year}."

        if topic == "automation":
            return f"Автоматизировать 3 приоритетных ручных процесса подразделения до конца {quarter} {year}."

        if topic == "security":
            return f"Внедрить автоматическую проверку уязвимостей в CI/CD и устранить 100% критичных замечаний до конца {quarter} {year}."

        if topic == "uptime":
            return f"Обеспечить доступность ключевых сервисов на уровне 99.9% до конца {quarter} {year}."

        if topic == "time_to_hire":
            return f"Сократить средний срок закрытия критичных вакансий на 20% до конца {quarter} {year}."

        if topic == "engagement":
            return f"Повысить eNPS сотрудников на 10 пунктов до конца {quarter} {year}."

        if topic == "budget_efficiency":
            return f"Снизить операционные затраты подразделения на 10% до конца {quarter} {year}."

        if "backend" in position or "engineer" in position or "developer" in position or "it" in department:
            return f"Улучшить стабильность и производительность ключевых сервисов с измеримым эффектом до конца {quarter} {year}."

        if "hr" in department:
            return f"Улучшить ключевой HR-процесс и добиться измеримого результата до конца {quarter} {year}."

        if "finance" in department:
            return f"Повысить точность и эффективность финансового процесса до конца {quarter} {year}."

        return f"Реализовать приоритетную инициативу подразделения с измеримым бизнес-эффектом до конца {quarter} {year}."

    def _detect_topic(
        self,
        excerpt: str,
        priorities: str,
        manager_goals: str,
        position: str,
        department: str,
    ) -> str:
        combined = " ".join([excerpt, priorities, manager_goals, position, department]).lower()

        rules = [
            ("incident_mttr", ["mttr", "incident", "инцидент", "mean time to recovery"]),
            ("test_coverage", ["test coverage", "coverage", "автотест", "покрытие тестами"]),
            ("deployment_speed", ["deployment", "ci/cd", "lead time", "release", "production"]),
            ("technical_debt", ["technical debt", "debt", "технический долг"]),
            ("automation", ["automation", "digitalization", "автоматизац", "manual process"]),
            ("security", ["security", "vulnerability", "уязвим", "безопасност"]),
            ("uptime", ["uptime", "sla", "availability", "доступност"]),
            ("time_to_hire", ["hire", "recruit", "vacanc", "найм", "ваканс"]),
            ("engagement", ["enps", "engagement", "вовлеч", "удержан"]),
            ("budget_efficiency", ["budget", "opex", "cost", "затрат", "бюджет"]),
        ]

        for topic, markers in rules:
            if any(marker in combined for marker in markers):
                return topic

        if "backend" in position or "developer" in position or "engineer" in position:
            return "deployment_speed"

        if "hr" in department:
            return "time_to_hire"

        if "finance" in department:
            return "budget_efficiency"

        return "automation"

    def _normalize_subject(self, text: str) -> str:
        cleaned = re.sub(r"[\"'`]", "", text).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        cleaned = cleaned.rstrip(".")
        if not cleaned:
            return "приоритетному направлению"
        return cleaned[:80]

    def _split_quarter(self, quarter_text: str) -> tuple[str, str]:
        parts = quarter_text.strip().split()
        quarter = parts[0] if parts else "Q4"
        year = parts[1] if len(parts) > 1 else "2026"
        return quarter, year

    def _parse_field(self, prompt: str, field: str) -> str | None:
        for line in prompt.splitlines():
            if line.startswith(f"{field}:"):
                return line.split(":", 1)[1].strip()
        return None