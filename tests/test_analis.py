
import json

import agents.analysis_agent as analysis_agent
import services.embedding_service as embedding_service

from agents.analysis_agent import (
    AnalysisResult,
    Fact,
    NumericData,
    Relevance
)


def make_analysis_result(
    status="relevant",
    source_url="https://example.com/article"
):
    return AnalysisResult(
        title="Test article",
        summary="Test summary",
        key_points=["First point"],
        facts=[
            Fact(
                statement="The mission lasted 378 days.",
                evidence="The mission lasted 378 days.",
                source_url=source_url,
                event_context="CHAPEA Mission 2"
            )
        ],
        numbers=[
            NumericData(
                value="378 days",
                description="Mission duration",
                evidence="The mission lasted 378 days.",
                source_url=source_url
            )
        ],
        relevance=Relevance(
            status=status,
            explanation="Test explanation"
        ),
        source_url=source_url
    )


def test_remove_dupl():
    facts = [
        Fact(
            statement="The mission lasted 378 days.",
            evidence="Evidence 1",
            source_url="url1",
            event_context="Mission 2"
        ),
        Fact(
            statement="The mission lasted 378 days.",
            evidence="Evidence 2",
            source_url="url1",
            event_context="Mission 2"
        ),
        Fact(
            statement="The mission lasted 365 days.",
            evidence="Evidence 3",
            source_url="url2",
            event_context="Mission 2"
        )
    ]

    result = analysis_agent.remove_dupl(
        facts,
        ("statement", "source_url", "event_context")
    )

    assert len(result) == 2


def test_remove_dupl_with_none_values():
    items = [
        Fact(
            statement="Test statement",
            evidence="Evidence",
            event_context="Mission"
        ),
        Fact(
            statement="Test statement",
            evidence="Other evidence",
            event_context="Mission"
        )
    ]

    result = analysis_agent.remove_dupl(
        items,
        ("statement", "source_url", "event_context")
    )

    assert len(result) == 1


def test_validate_evidence():
    source_text = (
        "The mission lasted 378 days. "
        "The crew conducted scientific experiments."
    )

    items = [
        Fact(
            statement="The mission lasted 378 days.",
            evidence="The mission lasted 378 days."
        ),
        Fact(
            statement="The crew had 10 members.",
            evidence="The crew had 10 members."
        )
    ]

    result = analysis_agent.validate_evidence(
        items,
        source_text
    )

    assert len(result) == 1
    assert result[0].statement == "The mission lasted 378 days."


def test_validate_evidence_normalizes_whitespace():
    source_text = "The mission lasted 378 days."

    items = [
        Fact(
            statement="The mission lasted 378 days.",
            evidence="The mission   lasted 378 days."
        )
    ]

    result = analysis_agent.validate_evidence(
        items,
        source_text
    )

    assert len(result) == 1


def test_analyze_documents(monkeypatch):
    documents = [
        {
            "url": "https://example.com/one",
            "title": "First article",
            "content": "The mission lasted 378 days."
        },
        {
            "url": "https://example.com/two",
            "title": "Second article",
            "content": "The crew conducted scientific experiments."
        }
    ]

    response = {
        "analyses": [
            {
                "title": "First article",
                "summary": "The mission lasted 378 days.",
                "key_points": ["Mission duration was 378 days."],
                "facts": [
                    {
                        "statement": "The mission lasted 378 days.",
                        "evidence": "The mission lasted 378 days.",
                        "event_context": "  CHAPEA   Mission 2  "
                    }
                ],
                "numbers": [
                    {
                        "value": "378 days",
                        "description": "Mission duration",
                        "evidence": "The mission lasted 378 days."
                    }
                ],
                "relevance": {
                    "status": "relevant",
                    "explanation": "Relevant article."
                }
            },
            {
                "title": "Second article",
                "summary": "The crew conducted scientific experiments.",
                "key_points": ["Scientific experiments were conducted."],
                "facts": [
                    {
                        "statement": "The crew conducted scientific experiments.",
                        "evidence": "The crew conducted scientific experiments.",
                        "event_context": "CHAPEA Mission 2"
                    }
                ],
                "numbers": [],
                "relevance": {
                    "status": "relevant",
                    "explanation": "Relevant article."
                }
            }
        ]
    }

    calls = []

    responses = [
        {"analyses": [response["analyses"][0]]},
        {"analyses": [response["analyses"][1]]}
    ]

    def fake_generate_response(prompt):
        calls.append(prompt)
        return json.dumps(responses[len(calls) - 1])

    monkeypatch.setattr(
        analysis_agent,
        "generate_response",
        fake_generate_response
    )

    results = analysis_agent.analyze_documents(
        documents,
        ["How long did the mission last?"]
    )

    assert len(calls) == 2
    assert len(results) == 2

    assert results[0].source_url == documents[0]["url"]
    assert results[1].source_url == documents[1]["url"]

    assert len(results[0].facts) == 1
    assert len(results[1].facts) == 1

    assert results[0].facts[0].source_url == documents[0]["url"]
    assert results[1].facts[0].source_url == documents[1]["url"]

    assert results[0].facts[0].event_context == "CHAPEA Mission 2"

    assert len(results[0].numbers) == 1
    assert results[0].numbers[0].source_url == documents[0]["url"]


def test_run_analysis_agent_no_documents(monkeypatch):
    monkeypatch.setattr(
        embedding_service,
        "create_fact_groups",
        lambda facts: []
    )

    result = analysis_agent.run_analysis_agent(
        [],
        "Test question"
    )

    assert result.relevance_status == "no_sources"
    assert result.summaries == []
    assert result.facts == []
    assert result.numbers == []
    assert result.source_urls == []
    assert result.fact_groups == []


def test_run_analysis_agent_all_analyses_failed(monkeypatch):
    def raise_error(documents, subquestion):
        raise RuntimeError("Test analysis error")

    monkeypatch.setattr(
        analysis_agent,
        "analyze_documents",
        raise_error
    )

    monkeypatch.setattr(
        embedding_service,
        "create_fact_groups",
        lambda facts: []
    )

    documents = [
        {"url": "https://example.com/one"},
        {"url": "https://example.com/two"}
    ]

    result = analysis_agent.run_analysis_agent(
        documents,
        "Test question"
    )

    assert result.relevance_status == "analysis_failed"
    assert result.summaries == []
    assert result.facts == []
    assert result.source_urls == []


def test_run_analysis_agent_not_relevant(monkeypatch):
    monkeypatch.setattr(
        analysis_agent,
        "analyze_documents",
        lambda documents, subquestion: [
            make_analysis_result(
                status="not_relevant",
                source_url=documents[0]["url"]
            )
        ]
    )

    monkeypatch.setattr(
        embedding_service,
        "create_fact_groups",
        lambda facts: []
    )

    documents = [
        {"url": "https://example.com/article"}
    ]

    result = analysis_agent.run_analysis_agent(
        documents,
        "Unrelated question"
    )

    assert result.relevance_status == "not_relevant"
    assert result.summaries == []
    assert result.facts == []
    assert result.source_urls == []


def test_run_analysis_agent_relevant(monkeypatch):
    monkeypatch.setattr(
        analysis_agent,
        "analyze_documents",
        lambda documents, subquestion: [
            make_analysis_result(
                status="relevant",
                source_url=documents[0]["url"]
            )
        ]
    )

    monkeypatch.setattr(
        embedding_service,
        "create_fact_groups",
        lambda facts: []
    )

    documents = [
        {"url": "https://example.com/article"}
    ]

    result = analysis_agent.run_analysis_agent(
        documents,
        "Test question"
    )

    assert result.relevance_status == "relevant"
    assert len(result.summaries) == 1
    assert len(result.facts) == 1
    assert len(result.numbers) == 1
    assert result.source_urls == [
        "https://example.com/article"
    ]
