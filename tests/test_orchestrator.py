from core.orchestrator import run_research
from database.db import SessionLocal, get_research_history


def test_run_research(monkeypatch):
    expected_result = {
        "topic": "Влияние искусственного интеллекта на образование",
        "report": "Тестовый отчёт"
    }

    class FakeWorkflow:
        def invoke(self, initial_state):
            assert initial_state["topic"] == expected_result["topic"]
            return expected_result

    monkeypatch.setattr(
        "core.orchestrator.build_workflow",
        lambda: FakeWorkflow()
    )

    result = run_research(expected_result["topic"])

    assert result == expected_result
    assert isinstance(result["report"], str)
    assert result["report"]

    db = SessionLocal()

    try:
        history = get_research_history(db)

        assert any(
            item.topic == expected_result["topic"]
            and item.report == expected_result["report"]
            for item in history
        )
    finally:
        db.close()