"""Router de webhooks do Stripe (idempotente)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ..db.session import session_scope
from ..db.models import ProcessedWebhookEvent
from .schemas import WebhookEventIn, WebhookEventOut
from .service import is_event_processed, process_webhook

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/stripe", response_model=WebhookEventOut, status_code=status.HTTP_200_OK)
def stripe_webhook(event_in: WebhookEventIn):
    """Recebe um webhook do Stripe de forma idempotente.

    O mesmo event_id enviado múltiplas vezes é processado apenas uma vez.
    """
    with session_scope() as session:
        if is_event_processed(session, event_in.event_id):
            return WebhookEventOut(
                event_id=event_in.event_id,
                event_type=event_in.event_type,
                processed=False,
            )

        result = process_webhook(
            session,
            event_in.event_id,
            event_in.event_type,
            event_in.data,
        )

        return WebhookEventOut(
            event_id=result.event_id,
            event_type=result.event_type,
            processed=result.processed,
        )
