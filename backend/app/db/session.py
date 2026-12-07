"""Sessão e engine do SQLAlchemy."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ..settings import settings

_engine = None
_session_factory = None


def get_engine(database_url: str | None = None):
    global _engine, _session_factory
    url = database_url or settings.database_url
    if _engine is None or (database_url is not None and database_url != settings.database_url):
        _engine = create_engine(url, pool_pre_ping=True, future=True)
        _session_factory = sessionmaker(bind=_engine, class_=Session, expire_on_commit=False, future=True)
    return _engine


def get_session_factory(database_url: str | None = None):
    get_engine(database_url)
    assert _session_factory is not None
    return _session_factory


@contextmanager
def session_scope(database_url: str | None = None) -> Iterator[Session]:
    factory = get_session_factory(database_url)
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def dispose_engine() -> None:
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None
