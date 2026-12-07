"""Modelos SQLAlchemy do AccessPass.

Tabelas:
- plans: planos de assinatura (nome, preço, intervalo)
- subscriptions: assinaturas de usuários (estado: pending, active, cancelled, past_due)
- user_access: acesso do usuário ao conteúdo (ativo ou não)
- processed_webhook_events: eventos do Stripe já processados (idempotência)
"""

from __future__ import annotations

import datetime as _dt
from enum import Enum as PyEnum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


def E(enum_cls):
    """SQLAlchemy Enum com valores de string (PEP-435) para evitar ambiguidade."""
    return Enum(*list(enum_cls.__members__.values()), values_callable=lambda obj: [e.value for e in obj])


def utcnow() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


class SubscriptionStatus(str, PyEnum):
    pending = "pending"
    active = "active"
    cancelled = "cancelled"
    past_due = "past_due"


class PlanInterval(str, PyEnum):
    monthly = "monthly"
    yearly = "yearly"


class Plan(Base):
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    interval = Column(E(PlanInterval), nullable=False, default=PlanInterval.monthly)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    subscriptions = relationship("Subscription", back_populates="plan", cascade="all, delete-orphan")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(64), nullable=False, index=True)  # ID do usuário na plataforma
    plan_id = Column(Integer, ForeignKey("plans.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(E(SubscriptionStatus), nullable=False, default=SubscriptionStatus.pending)
    checkout_session_id = Column(String(255), nullable=True, unique=True)
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    plan = relationship("Plan", back_populates="subscriptions")
    access = relationship("UserAccess", back_populates="subscription", uselist=False, cascade="all, delete-orphan")


class UserAccess(Base):
    __tablename__ = "user_access"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(64), nullable=False, unique=True, index=True)
    has_access = Column(Boolean, nullable=False, default=False)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=True)
    subscription = relationship("Subscription", back_populates="access")


class ProcessedWebhookEvent(Base):
    __tablename__ = "processed_webhook_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(255), nullable=False, unique=True, index=True)
    event_type = Column(String(100), nullable=False)
    processed_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
