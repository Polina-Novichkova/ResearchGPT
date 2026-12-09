import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import database.db as db_module


@pytest.fixture
def test_db(monkeypatch):
    engine = create_engine(
        'sqlite://',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool
    )

    monkeypatch.setattr(db_module, 'engine', engine)
    monkeypatch.setattr(
        db_module,
        'SessionLocal',
        sessionmaker(bind=engine)
    )

    db_module.init_db()
    db = db_module.SessionLocal()

    yield db

    db.close()
    engine.dispose()


def test_init_db_creates_research_table(test_db):
    assert inspect(db_module.engine).has_table('research')


def test_save_research(test_db):
    research = db_module.save_research(
        test_db,
        'Тестовая тема',
        'Тестовый отчёт'
    )

    assert research.id is not None
    assert research.topic == 'Тестовая тема'
    assert research.report == 'Тестовый отчёт'


def test_get_research_history(test_db):
    db_module.save_research(
        test_db,
        'Первая тема',
        'Первый отчёт'
    )
    db_module.save_research(
        test_db,
        'Вторая тема',
        'Второй отчёт'
    )

    history = db_module.get_research_history(test_db)

    assert len(history) == 2
    assert {item.topic for item in history} == {
        'Первая тема',
        'Вторая тема'
    }


def test_get_db_closes_session(monkeypatch):
    class FakeDB:
        closed = False

        def close(self):
            self.closed = True

    fake_db = FakeDB()

    monkeypatch.setattr(
        db_module,
        'SessionLocal',
        lambda: fake_db
    )

    generator = db_module.get_db()
    next(generator)
    generator.close()

    assert fake_db.closed is True

def test_save_research_rolls_back_after_commit_error(test_db, monkeypatch):
    def fail_commit():
        raise RuntimeError('Database error')

    monkeypatch.setattr(test_db, 'commit', fail_commit)

    with pytest.raises(RuntimeError, match='Database error'):
        db_module.save_research(
            test_db,
            'Тестовая тема',
            'Тестовый отчёт'
        )

def test_save_research_calls_rollback_after_commit_error(test_db, monkeypatch):
    rollback_called = False

    def fail_commit():
        raise RuntimeError('Database error')

    def track_rollback():
        nonlocal rollback_called
        rollback_called = True

    monkeypatch.setattr(test_db, 'commit', fail_commit)
    monkeypatch.setattr(test_db, 'rollback', track_rollback)

    with pytest.raises(RuntimeError, match='Database error'):
        db_module.save_research(
            test_db,
            'Тестовая тема',
            'Тестовый отчёт'
        )

    assert rollback_called is True

def test_get_research_history_returns_newest_first(test_db):
    first = db_module.save_research(
        test_db,
        'Первая тема',
        'Первый отчёт'
    )
    second = db_module.save_research(
        test_db,
        'Вторая тема',
        'Второй отчёт'
    )

    history = db_module.get_research_history(test_db)

    assert history[0].id == second.id
    assert history[1].id == first.id

def test_save_research_sets_created_at(test_db):
    research = db_module.save_research(
        test_db,
        'Тестовая тема',
        'Тестовый отчёт'
    )

    assert research.created_at is not None


def test_save_research_allows_empty_report(test_db):
    research = db_module.save_research(
        test_db,
        'Тестовая тема',
        None
    )

    assert research.report is None