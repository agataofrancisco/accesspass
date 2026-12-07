"""Router de planos e assinaturas."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ..db.session import session_scope
from ..db.models import Plan, Subscription
from .schemas import PlanCreate, PlanOut, SubscriptionCreate, SubscriptionOut, UserAccessOut
from .service import (
    activate_subscription,
    cancel_subscription,
    create_plan,
    create_subscription,
    get_plan,
    get_subscription,
    get_subscription_by_user,
    get_user_access,
    list_plans,
)

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("", response_model=list[PlanOut])
def list_plans_endpoint():
    with session_scope() as session:
        return list_plans(session)


@router.post("", response_model=PlanOut, status_code=status.HTTP_201_CREATED)
def create_plan_endpoint(plan_in: PlanCreate):
    with session_scope() as session:
        return create_plan(session, plan_in)


@router.get("/{plan_id}", response_model=PlanOut)
def get_plan_endpoint(plan_id: int):
    with session_scope() as session:
        plan = get_plan(session, plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="plan_not_found")
        return plan


@router.post("", response_model=SubscriptionOut, status_code=status.HTTP_201_CREATED)
def create_subscription_endpoint(subscription_in: SubscriptionCreate):
    with session_scope() as session:
        try:
            subscription = create_subscription(
                session, subscription_in.user_id, subscription_in.plan_id
            )
        except ValueError:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="plan_not_found")
        return subscription


@router.get("/{user_id}/access", response_model=UserAccessOut)
def get_user_access_endpoint(user_id: str):
    with session_scope() as session:
        access = get_user_access(session, user_id)
        if access is None:
            return UserAccessOut(user_id=user_id, has_access=False, updated_at="")
        return access
