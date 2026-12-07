"""Serviço de webhooks idempotentes.

Processa eventos do Stripe (ou simulados) de forma idempotente:
1. Verifica se o event_id já foi processado (restrição UNIQUE).
2. Se já processado, retorna sem alterar nada.
3. Se não, processa baseado no tipo de evento e máquina de estados.
4. Registra o event_id como processado.

A atualização da assinatura e do user_access acontece numa única transação.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..db.models import ProcessedWebhookEvent, Subscription, SubscriptionStatus


class WebhookAlreadyProcessed(Exception):
    """O evento já foi processado anteriormente."""


def is_event_processed(session: Session, event_id: str) -> bool:
    return (
        session.query(ProcessedWebhookEvent)
        .filter(ProcessedWebhookEvent.event_id == event_id)
        .first()
        is not None
    )


def mark_event_processed(session: Session, event_id: str, event_type: str) -> None:
    event = ProcessedWebhookEvent(event_id=event_id, event_type=event_type)
    session.add(event)
    session.flush()


def process_webhook(
    session: Session, event_id: str, event_type: str, data: dict
) -> WebhookResult:
    """Processa um webhook de forma idempotente.

    Retorna um WebhookResult indicando se foi processado ou ignorado.
    """
    if is_event_processed(session, event_id):
        return WebhookResult(processed=False, event_id=event_id, event_type=event_type, action="ignored")

    # Marca como processado ANTES de processar, para idempotência mesmo em caso de falha
    mark_event_processed(session, event_id, event_type)

    # Máquina de estados baseada no tipo de evento
    subscription_id = data.get("subscription_id")
    user_id = data.get("user_id")

    if subscription_id is None:
        # Sem subscription_id, apenas registra o evento
        return WebhookResult(processed=True, event_id=event_id, event_type=event_type, action="recorded")

    subscription = session.get(Subscription, subscription_id)
    if subscription is None:
        return WebhookResult(processed=True, event_id=event_id, event_type=event_type, action="subscription_not_found")

    from ..subscriptions.service import activate_subscription, cancel_subscription

    if event_type == "payment.succeeded":
        if subscription.status in (SubscriptionStatus.pending, SubscriptionStatus.past_due):
            activate_subscription(session, subscription)
            action = "activated"
        else:
            action = "no_state_change"
    elif event_type == "customer.subscription.deleted":
        if subscription.status == SubscriptionStatus.active:
            cancel_subscription(session, subscription)
            action = "cancelled"
        else:
            action = "no_state_change"
    elif event_type == "invoice.payment_failed":
        if subscription.status == SubscriptionStatus.active:
            subscription.status = SubscriptionStatus.past_due
            session.flush()
            action = "past_due"
        else:
            action = "no_state_change"
    else:
        action = "ignored_unknown_type"

    return WebhookResult(processed=True, event_id=event_id, event_type=event_type, action=action)


from dataclasses import dataclass


@dataclass
class WebhookResult:
    processed: bool
    event_id: str
    event_type: str
    action: str
