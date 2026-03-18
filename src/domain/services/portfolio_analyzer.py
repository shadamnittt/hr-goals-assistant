"""
Domain service for portfolio-level goal analysis.

This service helps the hackathon MVP cover:
- duplicate detection
- portfolio balance checks
- aggregate analytics for managers
"""
import re
from collections import Counter
from difflib import SequenceMatcher

from src.application.dto import (
    GoalEvaluationDTO,
    PortfolioAnalysisDTO,
    PortfolioDuplicateDTO,
)


class PortfolioAnalyzerService:
    """
    Analyze a set of evaluated goals as a portfolio rather than as isolated items.
    """

    def analyze(self, evaluations: list[GoalEvaluationDTO]) -> PortfolioAnalysisDTO:
        goals_count = len(evaluations)
        average_smart_score = round(
            sum(item.smart_score for item in evaluations) / goals_count, 3
        ) if evaluations else 0.0

        average_alignment_score = round(
            sum(item.strategic_alignment_score for item in evaluations) / goals_count, 3
        ) if evaluations else 0.0

        goal_type_distribution = Counter(item.goal_type for item in evaluations)

        weak_criteria_summary = Counter()
        for evaluation in evaluations:
            weak_criteria_summary.update(evaluation.weak_criteria)

        duplicate_pairs = self._detect_duplicates(evaluations)
        warnings = self._build_warnings(
            goals_count=goals_count,
            evaluations=evaluations,
            duplicate_pairs=duplicate_pairs,
        )
        recommendations = self._build_recommendations(
            goals_count=goals_count,
            weak_criteria_summary=dict(weak_criteria_summary),
            duplicate_pairs=duplicate_pairs,
            goal_type_distribution=dict(goal_type_distribution),
        )

        return PortfolioAnalysisDTO(
            goals_count=goals_count,
            average_smart_score=average_smart_score,
            average_alignment_score=average_alignment_score,
            goal_type_distribution=dict(goal_type_distribution),
            weak_criteria_summary=dict(weak_criteria_summary),
            duplicate_pairs=duplicate_pairs,
            portfolio_warnings=warnings,
            portfolio_recommendations=recommendations,
        )

    def _detect_duplicates(
        self,
        evaluations: list[GoalEvaluationDTO],
    ) -> list[PortfolioDuplicateDTO]:
        pairs: list[PortfolioDuplicateDTO] = []

        for i in range(len(evaluations)):
            for j in range(i + 1, len(evaluations)):
                first = evaluations[i].goal_text
                second = evaluations[j].goal_text

                similarity = self._similarity(first, second)
                duplicate_risk = self._duplicate_risk_label(similarity)

                if duplicate_risk == "low":
                    continue

                pairs.append(
                    PortfolioDuplicateDTO(
                        first_goal=first,
                        second_goal=second,
                        similarity_score=similarity,
                        duplicate_risk=duplicate_risk,
                        reason=self._duplicate_reason(similarity),
                    )
                )

        return pairs

    def _similarity(self, first: str, second: str) -> float:
        first_norm = self._normalize(first)
        second_norm = self._normalize(second)

        lexical_score = SequenceMatcher(None, first_norm, second_norm).ratio()

        first_tokens = set(first_norm.split())
        second_tokens = set(second_norm.split())
        if not first_tokens or not second_tokens:
            token_score = 0.0
        else:
            token_score = len(first_tokens & second_tokens) / len(first_tokens | second_tokens)

        similarity = (lexical_score * 0.6) + (token_score * 0.4)
        return round(similarity, 3)

    def _normalize(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^a-zA-Zа-яА-Я0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def _duplicate_risk_label(self, similarity: float) -> str:
        if similarity >= 0.82:
            return "high"
        if similarity >= 0.65:
            return "medium"
        return "low"

    def _duplicate_reason(self, similarity: float) -> str:
        if similarity >= 0.82:
            return "Цели очень похожи по формулировке и, вероятно, дублируют один и тот же результат."
        return "Цели частично пересекаются по содержанию и могут создавать дублирование в портфеле."

    def _build_warnings(
        self,
        goals_count: int,
        evaluations: list[GoalEvaluationDTO],
        duplicate_pairs: list[PortfolioDuplicateDTO],
    ) -> list[str]:
        warnings: list[str] = []

        if goals_count < 3:
            warnings.append("В портфеле меньше 3 целей. Для хакатона и performance-процесса лучше показать набор из 3–5 целей.")

        if goals_count > 5:
            warnings.append("В портфеле больше 5 целей. Это ухудшает фокус и противоречит рекомендуемому диапазону 3–5 целей.")

        if duplicate_pairs:
            warnings.append("В наборе целей обнаружены частично дублирующиеся формулировки.")

        low_alignment_count = sum(
            1 for item in evaluations if item.strategic_alignment_score < 0.6
        )
        if low_alignment_count > 0:
            warnings.append("Часть целей слабо связана со стратегическим или функциональным контекстом подразделения.")

        activity_only = all(item.goal_type == "activity" for item in evaluations) if evaluations else False
        if activity_only:
            warnings.append("Все цели в портфеле относятся к activity-типу. Нужны цели, ориентированные на результат и бизнес-эффект.")

        return warnings

    def _build_recommendations(
        self,
        goals_count: int,
        weak_criteria_summary: dict[str, int],
        duplicate_pairs: list[PortfolioDuplicateDTO],
        goal_type_distribution: dict[str, int],
    ) -> list[str]:
        recommendations: list[str] = []

        if goals_count < 3:
            recommendations.append("Добавь ещё 2–3 цели, чтобы показать полноценный портфель сотрудника в диапазоне 3–5 целей.")

        if weak_criteria_summary.get("measurable", 0) > 0:
            recommendations.append("Усиль измеримость целей: укажи проценты, сроки, KPI или изменение от базового значения.")

        if weak_criteria_summary.get("time_bound", 0) > 0:
            recommendations.append("Проверь, чтобы у каждой цели был срок: квартал, дата или ограниченный временной интервал.")

        if duplicate_pairs:
            recommendations.append("Разведи пересекающиеся цели по разным результатам: надёжность, качество, скорость, безопасность, автоматизация.")

        if goal_type_distribution.get("outcome", 0) == 0:
            recommendations.append("Добавь хотя бы одну outcome-цель с бизнес-эффектом или KPI-результатом.")

        if not recommendations:
            recommendations.append("Портфель целей выглядит сбалансированным по количеству, качеству и типам целей.")

        return recommendations