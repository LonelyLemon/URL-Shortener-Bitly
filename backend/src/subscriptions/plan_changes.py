import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.subscriptions.models import (
    Plan, 
    UserSubscription, 
    SubscriptionStatus,
    PlanChangeType,
    SubscriptionPlanChange,
    BillingInterval,
    PlanChangeStatus
)
from src.subscriptions.schemas import (
    PlanChangeRequest,
    PlanChangeResponse,
    ImmediateChangeOption,
    BillingIntervalOption
)

plan_changes_router = APIRouter(prefix="/subscriptions", tags=["Plan Changes"])

@plan_changes_router.post("/change-plan", response_model=PlanChangeResponse)
async def change_subscription_plan(
    new_plan_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    change_immediately: ImmediateChangeOption = ImmediateChangeOption.NOW,
    billing_interval: Optional[BillingIntervalOption] = None
):
    """Change user's subscription plan (upgrade/downgrade)"""
    
    # Get current subscription
    subscription = await db.execute(
        select(UserSubscription)
        .where(
            UserSubscription.user_id == current_user.id,
            UserSubscription.status == SubscriptionStatus.ACTIVE
        )
    )
    subscription = subscription.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active subscription found"
        )
    
    # Get old and new plans
    old_plan = await db.get(Plan, subscription.plan_id)
    new_plan = await db.get(Plan, new_plan_id)
    
    if not old_plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Current plan not found"
        )
    
    if not new_plan or not new_plan.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or inactive plan selected"
        )
    
    # Determine change type
    if new_plan.price_monthly > old_plan.price_monthly:
        change_type = PlanChangeType.UPGRADE
    elif new_plan.price_monthly < old_plan.price_monthly:
        change_type = PlanChangeType.DOWNGRADE
    else:
        change_type = PlanChangeType.CANCEL  # Same price = cancellation and resubscribe
        
    # Calculate when the change should happen
    change_now = change_immediately == ImmediateChangeOption.NOW
    if change_now or change_type == PlanChangeType.UPGRADE:
        scheduled_for = datetime.now(timezone.utc)
    else:
        # For downgrades, change at end of current period
        scheduled_for = subscription.current_period_end
    
    # Convert billing interval if provided
    new_billing_interval = None
    if billing_interval:
        new_billing_interval = BillingInterval.MONTHLY if billing_interval == BillingIntervalOption.MONTHLY else BillingInterval.YEARLY
    
    # Create plan change record
    plan_change = SubscriptionPlanChange(
        subscription_id=subscription.id,
        old_plan_id=old_plan.id,
        new_plan_id=new_plan.id,
        change_type=change_type,
        scheduled_for=scheduled_for,
        status=PlanChangeStatus.PENDING,
        billing_interval=new_billing_interval or subscription.billing_interval
    )
    db.add(plan_change)
    
    # If immediate change, update subscription
    if scheduled_for <= datetime.now(timezone.utc):
        subscription.plan_id = new_plan.id
        if new_billing_interval:
            subscription.billing_interval = new_billing_interval
        plan_change.status = PlanChangeStatus.COMPLETED
        plan_change.executed_at = datetime.now(timezone.utc)
    
    await db.commit()
    
    # Calculate price difference (for UI)
    if subscription.billing_interval == BillingInterval.MONTHLY:
        price_difference = float(new_plan.price_monthly - old_plan.price_monthly)
    else:
        price_difference = float(new_plan.price_yearly - old_plan.price_yearly)
    
    return PlanChangeResponse(
        subscription_id=subscription.id,
        old_plan_id=old_plan.id,
        new_plan_id=new_plan.id,
        change_type=change_type.value,
        scheduled_for=scheduled_for,
        price_difference=price_difference,
        proration_details={
            "old_price": str(old_plan.price_monthly),
            "new_price": str(new_plan.price_monthly),
            "billing_interval": subscription.billing_interval.value
        }
    )

@plan_changes_router.get("/pending-changes")
async def get_pending_plan_changes(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Get list of pending plan changes"""
    subscription = await db.execute(
        select(UserSubscription)
        .where(UserSubscription.user_id == current_user.id)
    )
    subscription = subscription.scalar_one_or_none()
    
    if not subscription:
        return []
    
    changes = await db.execute(
        select(SubscriptionPlanChange)
        .where(
            SubscriptionPlanChange.subscription_id == subscription.id,
            SubscriptionPlanChange.status == PlanChangeStatus.PENDING
        )
        .order_by(SubscriptionPlanChange.scheduled_for)
    )
    
    return changes.scalars().all()

@plan_changes_router.post("/cancel-change/{change_id}")
async def cancel_plan_change(
    change_id: str,
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Cancel a pending plan change"""
    # Get subscription
    subscription = await db.execute(
        select(UserSubscription)
        .where(UserSubscription.user_id == current_user.id)
    )
    subscription = subscription.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No subscription found"
        )
    
    # Get plan change
    plan_change = await db.get(SubscriptionPlanChange, change_id)
    if not plan_change or plan_change.subscription_id != subscription.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan change not found"
        )
    
    if plan_change.status != PlanChangeStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only cancel pending changes"
        )
    
    plan_change.status = PlanChangeStatus.CANCELLED
    await db.commit()
    
    return {"message": "Plan change cancelled successfully"}