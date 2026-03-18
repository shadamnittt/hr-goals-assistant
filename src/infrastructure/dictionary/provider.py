"""
DomainKnowledgeProvider — vocabulary/dictionary expansion layer.

Purpose:
  - Enriches SMART evaluation and goal generation with business-specific terminology.
  - Loaded from JSON/YAML seed files today.
  - Swap the loader for a DB-backed source when real data is available.

To extend vocabulary:
  1. Edit infrastructure/seeds/vocabulary.json (add terms per department or globally)
  2. Or implement a DBDomainKnowledgeProvider that reads from a terms/glossary table.
"""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class DomainKnowledgeProvider:
    """
    Provides domain terms, KPI keywords, and business abbreviations
    to the evaluator and generator.

    Extension point:
      Replace the JSON loader with a DB/Redis-backed loader without
      touching any use case or domain code.
    """

    def __init__(self, vocabulary: dict[str, list[str]]) -> None:
        """
        vocabulary: dict keyed by department (lowercase) or "global".
        Example: {"global": ["kpi", "sla"], "it": ["uptime", "incident"]}
        """
        self._vocab = {k.lower(): v for k, v in vocabulary.items()}

    @classmethod
    def from_json_file(cls, path: Path) -> "DomainKnowledgeProvider":
        try:
            with open(path) as f:
                data = json.load(f)
            logger.info("Loaded domain vocabulary from %s", path)
            return cls(vocabulary=data)
        except FileNotFoundError:
            logger.warning("Vocabulary file not found at %s; using empty vocabulary.", path)
            return cls(vocabulary={})

    def get_all_terms(self) -> list[str]:
        """Return every term across all categories."""
        result: list[str] = []
        for terms in self._vocab.values():
            result.extend(terms)
        return list(set(result))

    def get_terms_for_department(self, department: str) -> list[str]:
        """Return global terms + department-specific terms."""
        dept_key = department.lower()
        global_terms = self._vocab.get("global", [])
        dept_terms = self._vocab.get(dept_key, [])
        return list(set(global_terms + dept_terms))

    def add_terms(self, category: str, terms: list[str]) -> None:
        """
        Dynamically add terms at runtime.
        Use this when pulling from DB after startup.
        """
        key = category.lower()
        existing = self._vocab.get(key, [])
        self._vocab[key] = list(set(existing + terms))
        logger.debug("Added %d terms to category '%s'", len(terms), key)

    def get_vocabulary_snapshot(self) -> dict[str, list[str]]:
        """Return a copy of the current vocabulary for inspection."""
        return dict(self._vocab)
