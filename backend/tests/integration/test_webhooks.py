"""Testes de integração contra PostgreSQL real para webhooks idempotentes."""

from fastapi.testclient import TestClient

from app.db.session import dispose_engine, get_engine, get_session_factory
from app.main import create_app


def _override_db(db_url):
    dispose_engine()
    get_engine(db_url)


def test_criar_plano_e_assinatura(test_database_url, db_session):
    _override_db(test_database_url)
    app = create_app()
    client = TestClient(app)

    # Criar plano
    r1 = client.post("/subscriptions", json={
        "name": "Plano Mensal",
        "price": 29.90,
        "interval": "monthly",
    })
    assert r1.status_code == 201, r1.text
    plano_id = r1.json()["id"]

    # Criar assinatura
    r2 = client.post("/subscriptions", json={
        "user_id": "user-001",
        "plan_id": plano_id,
    })
    assert r2.status_code == 201, r2.text
    assert r2.json()["status"] == "pending"


def test_webhook_idempotente_duplicado(test_database_url, db_session):
    _override_db(test_database_url)
    app = create_app()
    client = TestClient(app)

    # Criar plano e assinatura
    r1 = client.post("/subscriptions", json={"name": "Plano", "price": 29.90, "interval": "monthly"})
    plano_id = r1.json()["id"]
    r2 = client.post("/subscriptions", json={"user_id": "user-w", "plan_id": plano_id})
    sub_id = r2.json()["id"]

    # Primeiro webhook payment.succeeded
    r3 = client.post("/webhooks/stripe", json={
        "event_id": "evt-w-001",
        "event_type": "payment.succeeded",
        "data": {"subscription_id": sub_id, "user_id": "user-w"},
    })
    assert r3.status_code == 200, r3.text
    assert r3.json()["processed"] is True

    # Segundo webhook com mesmo event_id (duplicado)
    r4 = client.post("/webhooks/stripe", json={
        "event_id": "evt-w-001",
        "event_type": "payment.succeeded",
        "data": {"subscription_id": sub_id, "user_id": "user-w"},
    })
    assert r4.status_code == 200, r4.text
    assert r4.json()["processed"] is False  # ignorado
