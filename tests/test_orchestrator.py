
from core.orchestrator import run_research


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
