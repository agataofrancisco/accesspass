"""Schemas Pydantic para webhooks."""

from __future__ import annotations

from pydantic import BaseModel, Field, ConfigDict


class WebhookEventIn(BaseModel):
    event_id: str = Field(min_length=1, max_length=255)
    event_type: str = Field(min_length=1, max_length=100)
    data: dict


class WebhookEventOut(BaseModel):
    event_id: str
    event_type: str
    processed: bool

    model_config = ConfigDict(from_attributes=True)
