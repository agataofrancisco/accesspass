"""Serviço de planos e assinaturas."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..db.models import Plan, Subscription, UserAccess


def get_plan(session: Session, plan_id: int) -> Plan | None:
    return session.get(Plan, plan_id)


def list_plans(session: Session):
    return session.query(Plan).order_by(Plan.created_at.desc()).all()


def create_plan(session: Session, plan_in) -> Plan:
    plan = Plan(**plan_in.model_dump())
    session.add(plan)
    session.flush()
    return plan


def create_subscription(session: Session, user_id: str, plan_id: int) -> Subscription:
    plan = get_plan(session, plan_id)
    if plan is None:
        raise ValueError("plan_not_found")

    subscription = Subscription(
        user_id=user_id,
        plan_id=plan_id,
        status="pending",
    )
    session.add(subscription)
    session.flush()
    return subscription


def get_subscription(session: Session, subscription_id: int) -> Subscription | None:
    return session.get(Subscription, subscription_id)


def get_subscription_by_user(session: Session, user_id: str) -> Subscription | None:
    return (
        session.query(Subscription)
        .filter(Subscription.user_id == user_id)
        .order_by(Subscription.created_at.desc())
        .first()
    )


def get_user_access(session: Session, user_id: str) -> UserAccess | None:
    return session.query(UserAccess).filter(UserAccess.user_id == user_id).first()


def activate_subscription(session: Session, subscription: Subscription) -> Subscription:
    """Ativa uma assinatura pendente e libera o acesso do usuário."""
    subscription.status = "active"

    access = session.query(UserAccess).filter(UserAccess.user_id == subscription.user_id).first()
    if access is None:
        access = UserAccess(user_id=subscription.user_id, has_access=True, subscription_id=subscription.id)
        session.add(access)
    else:
        access.has_access = True
        access.subscription_id = subscription.id

    session.flush()
    return subscription


def cancel_subscription(session: Session, subscription: Subscription) -> Subscription:
    """Cancela uma assinatura ativa e remove o acesso do usuário."""
    subscription.status = "cancelled"

    access = session.query(UserAccess).filter(UserAccess.user_id == subscription.user_id).first()
    if access is not None:
        access.has_access = False

    session.flush()
    return subscription
