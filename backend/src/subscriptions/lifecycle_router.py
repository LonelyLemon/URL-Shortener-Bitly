import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, and_
from datetime import datetime, timezone, timedelta

from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.subscriptions.models import UserSubscription, SubscriptionStatus
from src.subscriptions.lifecycle import SubscriptionLifecycleService
from src.subscriptions.schemas import UserSubscriptionResponse

lifecycle_router = APIRouter(prefix="/subscriptions", tags=["Subscription Lifecycle"])

@lifecycle_router.post("/cancel")
async def cancel_subscription(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Cancel user's active subscription"""
    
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
    
    # Mark as cancelled but keep active until end of period
    subscription.cancelled_at = datetime.now(timezone.utc)
    subscription.auto_renew = False
    
    await db.commit()
    
    return {
        "message": "Subscription cancelled successfully",
        "cancelled_at": subscription.cancelled_at,
        "active_until": subscription.current_period_end
    }

@lifecycle_router.post("/reactivate")
async def reactivate_subscription(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Reactivate a cancelled subscription"""
    
    # Get cancelled subscription that's still in current period
    subscription = await db.execute(
        select(UserSubscription)
        .where(
            and_(
                UserSubscription.user_id == current_user.id,
                UserSubscription.status == SubscriptionStatus.ACTIVE,
                UserSubscription.cancelled_at != None,
                UserSubscription.current_period_end > datetime.now(timezone.utc)
            )
        )
    )
    subscription = subscription.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No cancelled subscription found that can be reactivated"
        )
    
    # Reactivate subscription
    subscription.cancelled_at = None
    subscription.auto_renew = True
    
    await db.commit()
    
    return {
        "message": "Subscription reactivated successfully",
        "active_until": subscription.current_period_end
    }

@lifecycle_router.post("/renew")
async def manual_renewal(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Manually renew subscription (useful for failed auto-renewals)"""
    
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
    
    if subscription.status not in [SubscriptionStatus.PAST_DUE, SubscriptionStatus.ACTIVE]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subscription cannot be renewed in current status"
        )
    
    service = SubscriptionLifecycleService(db)
    await service._handle_auto_renewal(subscription)
    
    # Update status if it was past due
    if subscription.status == SubscriptionStatus.PAST_DUE:
        subscription.status = SubscriptionStatus.ACTIVE
    
    await db.commit()
    
    return {
        "message": "Subscription renewed successfully",
        "new_period_end": subscription.current_period_end
    }

@lifecycle_router.get("/status", response_model=UserSubscriptionResponse)
async def get_subscription_status(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Get detailed subscription status including lifecycle information"""
    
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
    
    return UserSubscriptionResponse.model_validate(subscription)

@lifecycle_router.get("/lifecycle-info")
async def get_lifecycle_info(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Get subscription lifecycle information"""
    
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
    
    now = datetime.now(timezone.utc)
    
    # Calculate lifecycle information
    lifecycle_info = {
        "subscription_id": subscription.id,
        "current_status": subscription.status.value,
        "is_cancelled": subscription.cancelled_at is not None,
        "auto_renew": subscription.auto_renew,
        "days_until_renewal": (subscription.current_period_end - now).days if subscription.current_period_end > now else 0,
        "is_in_trial": subscription.trial_end is not None and subscription.trial_end > now,
        "trial_days_remaining": (subscription.trial_end - now).days if subscription.trial_end and subscription.trial_end > now else 0,
        "can_reactivate": subscription.cancelled_at is not None and subscription.current_period_end > now,
        "grace_period_expires": None
    }
    
    # Add grace period info if past due
    if subscription.status == SubscriptionStatus.PAST_DUE:
        grace_expires = subscription.current_period_end + timedelta(days=3)
        lifecycle_info["grace_period_expires"] = grace_expires
        lifecycle_info["grace_days_remaining"] = (grace_expires - now).days if grace_expires > now else 0
    
    return lifecycle_info

# Admin endpoints (you might want to add admin authentication)
@lifecycle_router.post("/admin/process-lifecycle")
async def admin_process_lifecycle(
    db: SessionDep,
    # Add admin authentication here
):
    """Manually trigger lifecycle processing (admin only)"""
    
    service = SubscriptionLifecycleService(db)
    
    results = {
        "expired_subscriptions": await service.process_expired_subscriptions(),
        "trial_expirations": await service.process_trial_expirations(), 
        "auto_renewals": await service.process_auto_renewals(),
        "scheduled_changes": await service.process_scheduled_plan_changes(),
        "grace_period": await service.handle_grace_period()
    }
    
    return {
        "message": "Lifecycle processing completed",
        "results": results
    }