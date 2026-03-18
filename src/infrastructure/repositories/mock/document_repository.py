"""
In-memory document repository for local hackathon demo mode.

This implementation reads policy and strategy documents from JSON seed files.
It is intentionally simple, deterministic, and easy to run on any machine.
"""
import json
from pathlib import Path

from src.application.interfaces import DocumentRepository
from src.domain.entities import Document


class MockDocumentRepository(DocumentRepository):
    """Load documents from a local JSON seed file."""

    def __init__(self, seed_path: Path) -> None:
        self._documents: dict[str, Document] = {}
        self._load_seed(seed_path)

    def _load_seed(self, path: Path) -> None:
        with open(path, encoding="utf-8") as f:
            records = json.load(f)

        for record in records:
            document = Document(
                document_id=record["document_id"],
                title=record["title"],
                content=record["content"],
                department=record.get("department"),
                tags=record.get("tags", []),
            )
            self._documents[document.document_id] = document

    def get_all(self) -> list[Document]:
        return list(self._documents.values())

    def get_by_id(self, document_id: str) -> Document | None:
        return self._documents.get(document_id)

    def get_by_department(self, department: str) -> list[Document]:
        department_lower = department.lower()
        return [
            document
            for document in self._documents.values()
            if document.department is None
            or document.department.lower() == department_lower
        ]