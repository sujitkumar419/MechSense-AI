from types import SimpleNamespace

import pytest
from sqlalchemy.dialects import postgresql

from app.services import knowledge


class FakeDB:
    def __init__(self):
        self.statement = None

    def execute(self, statement):
        self.statement = statement
        return SimpleNamespace(all=lambda: [])


def run_search(monkeypatch, threshold):
    monkeypatch.setattr(
        knowledge,
        "settings",
        SimpleNamespace(knowledge_similarity_threshold=threshold),
    )
    monkeypatch.setattr(
        knowledge,
        "generate_embeddings",
        lambda texts: [[0.1] * 384],
    )

    db = FakeDB()
    results = knowledge.search_knowledge(db, "motor maintenance")

    return db.statement, results


def test_search_adds_similarity_filter_when_threshold_enabled(monkeypatch):
    statement, results = run_search(monkeypatch, 0.8)

    compiled = statement.compile(dialect=postgresql.dialect())

    assert "<=" in str(compiled)
    assert any(
        value == pytest.approx(0.2)
        for value in compiled.params.values()
        if isinstance(value, (int, float))
    )
    assert results == []


def test_search_skips_similarity_filter_when_threshold_disabled(monkeypatch):
    statement, results = run_search(monkeypatch, None)

    compiled = statement.compile(dialect=postgresql.dialect())

    assert "knowledge_chunks.embedding <=> " in str(compiled)
    assert results == []
