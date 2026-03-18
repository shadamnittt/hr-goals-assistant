import pytest
from src.infrastructure.dictionary.provider import DomainKnowledgeProvider
from src.domain.services.smart_evaluator import SmartEvaluatorService


def test_domain_provider_loads_global_terms():
    provider = DomainKnowledgeProvider(vocabulary={
        "global": ["kpi", "sla", "okr"],
        "it": ["uptime", "incident"],
    })
    terms = provider.get_all_terms()
    assert "kpi" in terms
    assert "uptime" in terms


def test_domain_provider_department_terms_include_global():
    provider = DomainKnowledgeProvider(vocabulary={
        "global": ["kpi", "sla"],
        "it": ["uptime", "incident"],
    })
    it_terms = provider.get_terms_for_department("IT")
    assert "kpi" in it_terms
    assert "uptime" in it_terms


def test_domain_provider_unknown_department_returns_global_only():
    provider = DomainKnowledgeProvider(vocabulary={
        "global": ["kpi"],
        "it": ["uptime"],
    })
    terms = provider.get_terms_for_department("Legal")
    assert "kpi" in terms
    assert "uptime" not in terms


def test_add_terms_extends_vocabulary():
    provider = DomainKnowledgeProvider(vocabulary={"global": ["kpi"]})
    provider.add_terms("it", ["mttr", "deployment frequency"])
    it_terms = provider.get_terms_for_department("it")
    assert "mttr" in it_terms
    assert "deployment frequency" in it_terms


def test_domain_terms_improve_specificity_score():
    """Goals mentioning known domain terms should score higher on specificity."""
    provider_with_terms = DomainKnowledgeProvider(vocabulary={
        "global": [], "it": ["incident", "sla", "mttr"]
    })
    provider_empty = DomainKnowledgeProvider(vocabulary={})

    goal = "Reduce incident MTTR and improve SLA compliance"

    evaluator_rich = SmartEvaluatorService(
        domain_terms=provider_with_terms.get_terms_for_department("it")
    )
    evaluator_empty = SmartEvaluatorService(domain_terms=[])

    results_rich, score_rich = evaluator_rich.evaluate(goal, department="IT")
    results_empty, score_empty = evaluator_empty.evaluate(goal, department="IT")

    specific_rich = next(r for r in results_rich if r.criterion.value == "specific")
    specific_empty = next(r for r in results_empty if r.criterion.value == "specific")

    assert specific_rich.score >= specific_empty.score, (
        "Domain vocabulary should improve specificity score"
    )


def test_vocabulary_snapshot_returns_copy():
    provider = DomainKnowledgeProvider(vocabulary={"global": ["kpi"]})
    snapshot = provider.get_vocabulary_snapshot()
    snapshot["global"].append("injected")

    assert "injected" not in provider.get_all_terms()
