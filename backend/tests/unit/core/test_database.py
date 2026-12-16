import pytest
from app.core import database


def test_get_db_closes_session_after_normal_use(monkeypatch):
    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    session = FakeSession()
    monkeypatch.setattr(database, "SessionLocal", lambda: session)

    generator = database.get_db()

    assert next(generator) is session

    with pytest.raises(StopIteration):
        next(generator)

    assert session.closed is True


def test_get_db_closes_session_after_exception(monkeypatch):
    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    session = FakeSession()
    monkeypatch.setattr(database, "SessionLocal", lambda: session)

    generator = database.get_db()

    assert next(generator) is session

    with pytest.raises(RuntimeError, match="simulated request failure"):
        generator.throw(RuntimeError("simulated request failure"))

    assert session.closed is True

def test_database_engine_uses_expected_pool_settings():
    pool = database.engine.pool

    assert pool._pre_ping is True
    assert pool.size() == 5
    assert pool._max_overflow == 10
