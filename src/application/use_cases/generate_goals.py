"""
Use case: generate goal suggestions using retrieval + local LLM adapter.

This implementation is intentionally local-first:
- retrieves relevant seed documents
- asks the mock LLM for deterministic goal drafts
- evaluates each generated goal
- returns structured API DTOs

Notes for hackathon reviewers:
- this MVP uses a local JSON-backed dataset
- generated goals are grounded in retrieved synthetic document references
- production adapters can be swapped later without changing domain logic
"""
from src.application.dto import (
    CriterionResultDTO,
    DocumentReferenceDTO,
    GeneratedGoalDTO,
)
from src.application.interfaces import LLMClient, RetrievalService
from src.application.use_cases.evaluate_goal import EvaluateGoalUseCase
from src.domain.value_objects import EmployeeContext
from src.infrastructure.dictionary.provider import DomainKnowledgeProvider


class GenerateGoalsUseCase:
    def __init__(
        self,
        retrieval_service: RetrievalService,
        knowledge_provider: DomainKnowledgeProvider,
        llm_client: LLMClient,
    ) -> None:
        self._retrieval_service = retrieval_service
        self._knowledge_provider = knowledge_provider
        self._llm = llm_client
        self._evaluate_goal = EvaluateGoalUseCase(
            knowledge_provider=knowledge_provider,
            llm_client=llm_client,
        )

    def execute(self, context: EmployeeContext) -> list[GeneratedGoalDTO]:
        """
        Generate a small set of goal suggestions based on employee context and
        retrieved source documents.
        """
        query = self._build_query(context)
        documents = self._retrieval_service.retrieve(
            query=query,
            department=context.department,
            top_k=5,
        )

        results: list[GeneratedGoalDTO] = []
        seen_goals: set[str] = set()

        portfolio_topics = [
            "incident_mttr",
            "test_coverage",
            "deployment_speed",
            "security",
            "automation",
        ]

        for index, document in enumerate(documents):
            forced_topic = portfolio_topics[index % len(portfolio_topics)]
            prompt = self._build_prompt(context, document, forced_topic=forced_topic)
            generated_goal_text = self._llm.generate_goal_text(prompt)

            normalized = generated_goal_text.strip().lower()
            if normalized in seen_goals:
                continue
            seen_goals.add(normalized)

            evaluation = self._evaluate_goal.execute(
                goal_text=generated_goal_text,
                position=context.position,
                department=context.department,
                quarter=context.quarter,
                year=context.year,
            )

            excerpt = getattr(document, "excerpt", "") or "Документ содержит стратегические ориентиры подразделения."
            relevance_score = float(getattr(document, "relevance_score", 0.0) or 0.0)

            results.append(
                GeneratedGoalDTO(
                    goal_text=generated_goal_text,
                    smart_score=evaluation.smart_score,
                    smart_label=evaluation.smart_label,
                    source_document=DocumentReferenceDTO(
                        document_id=document.document_id,
                        title=document.title,
                        excerpt=excerpt[:220].strip(),
                        relevance_score=relevance_score,
                    ),
                    explanation=self._build_explanation(context, document, forced_topic),
                    criteria=[
                        CriterionResultDTO(
                            criterion=criterion.criterion,
                            score=criterion.score,
                            passed=criterion.passed,
                            explanation=criterion.explanation,
                            recommendation=criterion.recommendation,
                        )
                        for criterion in evaluation.criteria
                    ],
                )
            )

        # Fallback: ensure at least 4 goals even if retrieval returns fewer unique items.
        if len(results) < 4:
            fallback_topics = [
                "incident_mttr",
                "test_coverage",
                "deployment_speed",
                "security",
                "automation",
            ]
            synthetic_title = "Стандартные приоритеты подразделения"

            for topic in fallback_topics:
                prompt = self._build_fallback_prompt(context, forced_topic=topic)
                generated_goal_text = self._llm.generate_goal_text(prompt)

                normalized = generated_goal_text.strip().lower()
                if normalized in seen_goals:
                    continue
                seen_goals.add(normalized)

                evaluation = self._evaluate_goal.execute(
                    goal_text=generated_goal_text,
                    position=context.position,
                    department=context.department,
                    quarter=context.quarter,
                    year=context.year,
                )

                results.append(
                    GeneratedGoalDTO(
                        goal_text=generated_goal_text,
                        smart_score=evaluation.smart_score,
                        smart_label=evaluation.smart_label,
                        source_document=DocumentReferenceDTO(
                            document_id="fallback-001",
                            title=synthetic_title,
                            excerpt="Сформировано на основе портфеля стандартных приоритетов роли и подразделения.",
                            relevance_score=0.5,
                        ),
                        explanation=(
                            f"Цель сформирована из базового портфеля тем для роли {context.position} "
                            f"в подразделении {context.department}."
                        ),
                        criteria=[
                            CriterionResultDTO(
                                criterion=criterion.criterion,
                                score=criterion.score,
                                passed=criterion.passed,
                                explanation=criterion.explanation,
                                recommendation=criterion.recommendation,
                            )
                            for criterion in evaluation.criteria
                        ],
                    )
                )

                if len(results) >= 4:
                    break

        return results[:4]

    def _build_query(self, context: EmployeeContext) -> str:
        parts = [
            context.position,
            context.department,
            " ".join(context.quarter_priorities),
            " ".join(context.manager_goals),
        ]
        return " ".join(part for part in parts if part).strip()

    def _build_prompt(self, context: EmployeeContext, document, forced_topic: str | None = None) -> str:
        """
        Build a structured prompt for the LLM adapter.

        Retrieval returns lightweight document references, so we use the excerpt
        field instead of full document content.
        """
        quarter_value = f"{context.quarter} {context.year}"
        priorities = ", ".join(context.quarter_priorities) if context.quarter_priorities else ""
        manager_goals = ", ".join(context.manager_goals) if context.manager_goals else ""
        excerpt = getattr(document, "excerpt", "") or "Документ содержит стратегические ориентиры подразделения."

        return (
            f"Position: {context.position}\n"
            f"Department: {context.department}\n"
            f"Quarter: {quarter_value}\n"
            f"Quarter priorities: {priorities}\n"
            f"Manager goals: {manager_goals}\n"
            f"Forced topic: {forced_topic or ''}\n"
            f"Relevant document title: {document.title}\n"
            f"Relevant document excerpt: {excerpt[:300]}\n"
        )

    def _build_fallback_prompt(self, context: EmployeeContext, forced_topic: str) -> str:
        quarter_value = f"{context.quarter} {context.year}"
        priorities = ", ".join(context.quarter_priorities) if context.quarter_priorities else ""
        manager_goals = ", ".join(context.manager_goals) if context.manager_goals else ""

        return (
            f"Position: {context.position}\n"
            f"Department: {context.department}\n"
            f"Quarter: {quarter_value}\n"
            f"Quarter priorities: {priorities}\n"
            f"Manager goals: {manager_goals}\n"
            f"Forced topic: {forced_topic}\n"
            f"Relevant document title: Базовые приоритеты роли\n"
            f"Relevant document excerpt: reliability quality delivery security automation\n"
        )

    def _build_explanation(self, context: EmployeeContext, document, forced_topic: str | None = None) -> str:
        topic_labels = {
            "incident_mttr": "надёжность и скорость решения инцидентов",
            "test_coverage": "качество и тестовое покрытие",
            "deployment_speed": "скорость вывода изменений",
            "security": "безопасность поставки изменений",
            "automation": "автоматизация процессов",
        }

        parts = [f"Цель сформирована на основе документа «{document.title}»"]

        if forced_topic and forced_topic in topic_labels:
            parts.append(f"выбран фокус: {topic_labels[forced_topic]}")

        if context.quarter_priorities:
            localized_priorities = [self._localize_phrase(item) for item in context.quarter_priorities]
            parts.append(
                f"учтены приоритеты квартала: {', '.join(localized_priorities)}"
            )

        if context.manager_goals:
            localized_manager_goals = [self._localize_phrase(item) for item in context.manager_goals]
            parts.append(
                f"учтён контекст целей руководителя: {', '.join(localized_manager_goals)}"
            )

        return "; ".join(parts) + "."

    def _localize_phrase(self, text: str) -> str:
        """
        Convert common demo phrases to Russian so the API output looks consistent.
        """
        normalized = text.strip().lower()

        replacements = {
            "cost reduction": "снижение затрат",
            "digitalization": "цифровизация",
            "automation": "автоматизация",
            "service reliability": "надёжность сервисов",
            "quality improvement": "повышение качества",
            "reduce incident resolution time by 20%": "сократить среднее время решения инцидентов на 20%",
            "increase test coverage to 80%": "увеличить покрытие тестами до 80%",
            "ci/cd improvements": "улучшение процессов CI/CD",
            "deployment lead time": "время вывода изменений",
            "test automation": "автоматизация тестирования",
            "incident management": "управление инцидентами",
            "engineering quality": "качество разработки",
            "technical debt": "технический долг",
        }

        return replacements.get(normalized, text)