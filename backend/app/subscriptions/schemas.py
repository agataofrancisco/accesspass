"""Schemas Pydantic para planos e assinaturas."""

from __future__ import annotations

from pydantic import BaseModel, Field, ConfigDict


class PlanBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    price: float = Field(ge=0)
    interval: str = Field(pattern="^(monthly|yearly)$")


class PlanCreate(PlanBase):
    pass


class PlanOut(PlanBase):
    id: int
    created_at: str
    updated_at: str

    model_config = ConfigDict(from_attributes=True)


class SubscriptionCreate(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    plan_id: int = Field(gt=0)


class SubscriptionOut(BaseModel):
    id: int
    user_id: str
    plan_id: int
    status: str
    checkout_session_id: str | None
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class UserAccessOut(BaseModel):
    user_id: str
    has_access: bool
    updated_at: str

    model_config = ConfigDict(from_attributes=True)
