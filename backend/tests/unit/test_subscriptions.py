"""Testes de unidade para planos e assinaturas (sem banco de dados real)."""

from app.db.models import Plan, Subscription
from app.subscriptions.service import create_plan, create_subscription


def _plano_in(name="Plano Teste", price=29.90, interval="monthly"):
    class P:
        def model_dump(self):
            return {"name": name, "price": price, "interval": interval, "description": None}
    return P()


def test_criar_plano():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.db.base import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    plano = create_plan(session, _plano_in())
    assert plano.id is not None
    assert plano.name == "Plano Teste"
    assert plano.price == 29.90


def test_criar_assinatura_pendente():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.db.base import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    plano = create_plan(session, _plano_in())
    sub = create_subscription(session, "user-001", plano.id)
    assert sub.id is not None
    assert sub.user_id == "user-001"
    assert sub.status == "pending"
