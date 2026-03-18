"""
Keyword-based in-memory retrieval service.

TO REPLACE WITH VECTOR SEARCH:
  1. Implement VectorRetrievalService(RetrievalService).
  2. Use pgvector or a dedicated vector DB (Qdrant, Weaviate, Pinecone).
  3. Generate embeddings for documents at index time.
  4. At query time, embed the query and do ANN search.
  5. Swap in container.py — no use case changes.
"""
import re
from collections import defaultdict

from src.application.interfaces import RetrievalService, DocumentRepository
from src.domain.value_objects import DocumentReference


class KeywordRetrievalService(RetrievalService):
    """
    Simple TF-inspired keyword matching over in-memory documents.
    Scores = normalized overlap between query tokens and document tokens.
    """

    def __init__(self, document_repo: DocumentRepository) -> None:
        self._repo = document_repo

    def retrieve(
        self,
        query: str,
        department: str | None = None,
        top_k: int = 3,
    ) -> list[DocumentReference]:
        query_tokens = self._tokenize(query)
        documents = (
            self._repo.get_by_department(department)
            if department
            else self._repo.get_all()
        )

        scored: list[tuple[float, str, str, str]] = []  
        for doc in documents:
            score = self._score(query_tokens, doc.title + " " + doc.content + " " + " ".join(doc.tags))
            if score > 0:
                excerpt = self._extract_excerpt(query_tokens, doc.content)
                scored.append((score, doc.document_id, doc.title, excerpt))

        scored.sort(key=lambda x: x[0], reverse=True)

        return [
            DocumentReference(
                document_id=doc_id,
                title=title,
                excerpt=excerpt,
                relevance_score=round(score, 3),
            )
            for score, doc_id, title, excerpt in scored[:top_k]
        ]

    def _tokenize(self, text: str) -> set[str]:
        return set(re.findall(r"\b[a-z0-9]+\b", text.lower()))

    def _score(self, query_tokens: set[str], document_text: str) -> float:
        doc_tokens = self._tokenize(document_text)
        if not query_tokens or not doc_tokens:
            return 0.0
        intersection = query_tokens & doc_tokens
        return len(intersection) / (len(query_tokens) + 1)

    def _extract_excerpt(self, query_tokens: set[str], content: str, max_len: int = 200) -> str:
        """Return the sentence most relevant to the query."""
        sentences = re.split(r"[.;]\s*", content)
        best_sentence = ""
        best_score = 0.0
        for sentence in sentences:
            score = self._score(query_tokens, sentence)
            if score > best_score:
                best_score = score
                best_sentence = sentence.strip()
        return (best_sentence[:max_len] + "...") if len(best_sentence) > max_len else best_sentence
