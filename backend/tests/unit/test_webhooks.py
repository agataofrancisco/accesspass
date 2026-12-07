"""Testes de unidade para webhooks idempotentes (sem banco de dados real)."""

from app.db.models import ProcessedWebhookEvent, Subscription, SubscriptionStatus
from app.webhooks.service import process_webhook


def test_webhook_ativo_ativa_assinatura():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.db.base import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    sub = Subscription(user_id="user-001", plan_id=1, status=SubscriptionStatus.pending)
    session.add(sub)
    session.flush()

    resultado = process_webhook(session, "evt_001", "payment.succeeded", {"subscription_id": sub.id, "user_id": "user-001"})
    assert resultado.processed is True
    assert resultado.action == "activated"
    assert sub.status == SubscriptionStatus.active

    # Acesso do usuário foi criado
    from app.db.models import UserAccess
    access = session.query(UserAccess).filter(UserAccess.user_id == "user-001").first()
    assert access is not None
    assert access.has_access is True


def test_webhook_duplicado_nao_reprocessa():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.db.base import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    sub = Subscription(user_id="user-002", plan_id=1, status=SubscriptionStatus.pending)
    session.add(sub)
    session.flush()

    # Primeira chamada
    r1 = process_webhook(session, "evt_002", "payment.succeeded", {"subscription_id": sub.id, "user_id": "user-002"})
    assert r1.processed is True

    # Segunda chamada com mesmo event_id
    r2 = process_webhook(session, "evt_002", "payment.succeeded", {"subscription_id": sub.id, "user_id": "user-002"})
    assert r2.processed is False
    assert r2.action == "ignored"
    assert sub.status == SubscriptionStatus.active  # não mudou novamente


def test_webhook_fora_de_ordem_nao_cancela():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.db.base import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    sub = Subscription(user_id="user-003", plan_id=1, status=SubscriptionStatus.pending)
    session.add(sub)
    session.flush()

    # deleted chega primeiro (fora de ordem)
    r = process_webhook(session, "evt_003", "customer.subscription.deleted", {"subscription_id": sub.id, "user_id": "user-003"})
    assert r.action == "no_state_change"
    assert sub.status == SubscriptionStatus.pending  # não foi cancelado

    # Agora succeeded chega e ativa
    r2 = process_webhook(session, "evt_004", "payment.succeeded", {"subscription_id": sub.id, "user_id": "user-003"})
    assert r2.action == "activated"
    assert sub.status == SubscriptionStatus.active
