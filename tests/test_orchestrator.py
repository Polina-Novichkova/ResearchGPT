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

def test_run_research_does_not_save_empty_report(monkeypatch):
    class FakeWorkflow:
        def invoke(self, initial_state):
            return {'report': ''}

    save_calls = []

    monkeypatch.setattr(
        'core.orchestrator.build_workflow',
        lambda: FakeWorkflow()
    )
    monkeypatch.setattr(
        'core.orchestrator.save_research',
        lambda *args: save_calls.append(args)
    )

    result = run_research('Тестовая тема')

    assert result == {'report': ''}
    assert save_calls == []


def test_run_research_closes_db_after_save_error(monkeypatch):
    class FakeWorkflow:
        def invoke(self, initial_state):
            return {'report': 'Тестовый отчёт'}

    class FakeDB:
        closed = False

        def close(self):
            self.closed = True

    fake_db = FakeDB()

    monkeypatch.setattr(
        'core.orchestrator.build_workflow',
        lambda: FakeWorkflow()
    )
    monkeypatch.setattr(
        'core.orchestrator.SessionLocal',
        lambda: fake_db
    )
    monkeypatch.setattr(
        'core.orchestrator.save_research',
        lambda *args: (_ for _ in ()).throw(Exception('DB error'))
    )

    try:
        run_research('Тестовая тема')
        assert False, 'Expected database error'
    except Exception as error:
        assert str(error) == 'DB error'

    assert fake_db.closed is True


def test_run_research_does_not_open_db_if_workflow_fails(monkeypatch):
    class FakeWorkflow:
        def invoke(self, initial_state):
            raise RuntimeError('Workflow error')

    def fail_if_db_opened():
        raise AssertionError('Database session should not be opened')

    monkeypatch.setattr(
        'core.orchestrator.build_workflow',
        lambda: FakeWorkflow()
    )
    monkeypatch.setattr(
        'core.orchestrator.SessionLocal',
        fail_if_db_opened
    )

    try:
        run_research('Тестовая тема')
        assert False, 'Expected workflow error'
    except RuntimeError as error:
        assert str(error) == 'Workflow error'
