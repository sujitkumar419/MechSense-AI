from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.services.copilot import (
    NO_EVIDENCE_ANSWER,
    chat_with_copilot,
)


def test_missing_groq_api_key_raises_runtime_error():
    with patch("app.services.copilot.settings.groq_api_key", None):
        with pytest.raises(RuntimeError, match="Groq API key is not configured"):
            chat_with_copilot(
                db=MagicMock(),
                query="Why is the motor overheating?",
            )


@patch("app.services.copilot.search_knowledge")
def test_no_knowledge_evidence_returns_ungrounded_answer(mock_search):
    mock_search.return_value = []

    with patch("app.services.copilot.settings.groq_api_key", "test-key"):
        result = chat_with_copilot(
            db=MagicMock(),
            query="Why is the motor overheating?",
        )

    assert result["grounded"] is False
    assert result["answer"] == NO_EVIDENCE_ANSWER
    assert result["sources"] == []
    mock_search.assert_called_once()


@patch("app.services.copilot.Groq")
@patch("app.services.copilot.search_knowledge")
def test_retrieved_evidence_returns_grounded_response(
    mock_search,
    mock_groq,
):
    mock_search.return_value = [
        {
            "document_id": 1,
            "title": "Motor Maintenance Manual",
            "chunk_index": 2,
            "content": "High temperature can indicate a cooling issue.",
            "distance": 0.15,
        }
    ]

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Check the motor cooling system."
                )
            )
        ]
    )
    mock_groq.return_value = mock_client

    with patch("app.services.copilot.settings.groq_api_key", "test-key"):
        result = chat_with_copilot(
            db=MagicMock(),
            query="Why is the motor overheating?",
        )

    assert result["grounded"] is True
    assert result["answer"] == "Check the motor cooling system."
    assert result["sources"] == [
        {
            "document_id": 1,
            "title": "Motor Maintenance Manual",
            "chunk_index": 2,
        }
    ]
    mock_client.chat.completions.create.assert_called_once()


@patch("app.services.copilot.Groq")
@patch("app.services.copilot.search_knowledge")
def test_empty_groq_response_uses_fallback_answer(
    mock_search,
    mock_groq,
):
    mock_search.return_value = [
        {
            "document_id": 1,
            "title": "Motor Maintenance Manual",
            "chunk_index": 0,
            "content": "Check motor temperature.",
            "distance": 0.15,
        }
    ]

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=None)
            )
        ]
    )
    mock_groq.return_value = mock_client

    with patch("app.services.copilot.settings.groq_api_key", "test-key"):
        result = chat_with_copilot(
            db=MagicMock(),
            query="What should I check?",
        )

    assert result["answer"] == NO_EVIDENCE_ANSWER
    assert result["grounded"] is False

@pytest.mark.parametrize(
    "groq_response",
    [
        SimpleNamespace(choices=[]),
        SimpleNamespace(),
    ],
    ids=["empty-choices", "missing-choices"],
)
@patch("app.services.copilot.Groq")
@patch("app.services.copilot.search_knowledge")
def test_malformed_groq_response_uses_fallback(
    mock_search,
    mock_groq,
    groq_response,
):
    mock_search.return_value = [
        {
            "document_id": 1,
            "title": "Motor Maintenance Manual",
            "chunk_index": 0,
            "content": "Demo maintenance information.",
            "distance": 0.15,
        }
    ]

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = groq_response
    mock_groq.return_value = mock_client

    with patch("app.services.copilot.settings.groq_api_key", "test-key"):
        result = chat_with_copilot(
            db=MagicMock(),
            query="What should I check?",
        )

    assert result["answer"] == NO_EVIDENCE_ANSWER
    assert result["grounded"] is False
    assert len(result["sources"]) == 1
