from datetime import datetime, timezone, timedelta
from typing import List, Optional
from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.subscriptions.models import (
    UserSubscription, 
    SubscriptionStatus, 
    Plan, 
    PlanType,
    SubscriptionPlanChange,
    PlanChangeStatus,
    BillingInterval
)
from src.users.models import User
from src.core.database import get_session

class SubscriptionLifecycleService:
    """Service to handle subscription lifecycle operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def process_expired_subscriptions(self) -> List[str]:
        """Process subscriptions that have expired and need action"""
        results = []
        now = datetime.now(timezone.utc)
        
        # Find expired subscriptions
        expired_subscriptions = await self.db.execute(
            select(UserSubscription)
            .where(
                and_(
                    UserSubscription.status == SubscriptionStatus.ACTIVE,
                    UserSubscription.current_period_end <= now,
                    UserSubscription.auto_renew == False  # Non-auto-renewing subscriptions
                )
            )
        )
        
        for subscription in expired_subscriptions.scalars():
            try:
                await self._handle_expired_subscription(subscription)
                results.append(f"Processed expired subscription {subscription.id}")
            except Exception as e:
                results.append(f"Error processing subscription {subscription.id}: {str(e)}")
        
        await self.db.commit()
        return results
    
    async def process_trial_expirations(self) -> List[str]:
        """Process trial subscriptions that have expired"""
        results = []
        now = datetime.now(timezone.utc)
        
        # Find expired trials
        expired_trials = await self.db.execute(
            select(UserSubscription)
            .where(
                and_(
                    UserSubscription.status == SubscriptionStatus.ACTIVE,
                    UserSubscription.trial_end != None,
                    UserSubscription.trial_end <= now
                )
            )
        )
        
        for subscription in expired_trials.scalars():
            try:
                await self._handle_trial_expiration(subscription)
                results.append(f"Processed trial expiration for subscription {subscription.id}")
            except Exception as e:
                results.append(f"Error processing trial {subscription.id}: {str(e)}")
        
        await self.db.commit()
        return results
    
    async def process_auto_renewals(self) -> List[str]:
        """Process auto-renewable subscriptions that need renewal"""
        results = []
        now = datetime.now(timezone.utc)
        
        # Find subscriptions due for renewal (within 1 hour)
        renewal_window = now + timedelta(hours=1)
        
        due_renewals = await self.db.execute(
            select(UserSubscription)
            .where(
                and_(
                    UserSubscription.status == SubscriptionStatus.ACTIVE,
                    UserSubscription.auto_renew == True,
                    UserSubscription.current_period_end <= renewal_window,
                    UserSubscription.current_period_end > now
                )
            )
        )
        
        for subscription in due_renewals.scalars():
            try:
                await self._handle_auto_renewal(subscription)
                results.append(f"Auto-renewed subscription {subscription.id}")
            except Exception as e:
                results.append(f"Error renewing subscription {subscription.id}: {str(e)}")
        
        await self.db.commit()
        return results
    
    async def process_scheduled_plan_changes(self) -> List[str]:
        """Execute scheduled plan changes that are due"""
        results = []
        now = datetime.now(timezone.utc)
        
        # Find pending plan changes that are due
        due_changes = await self.db.execute(
            select(SubscriptionPlanChange)
            .where(
                and_(
                    SubscriptionPlanChange.status == PlanChangeStatus.PENDING,
                    SubscriptionPlanChange.scheduled_for <= now
                )
            )
        )
        
        for plan_change in due_changes.scalars():
            try:
                await self._execute_plan_change(plan_change)
                results.append(f"Executed plan change {plan_change.id}")
            except Exception as e:
                plan_change.error_message = str(e)
                plan_change.retry_count += 1
                plan_change.status = PlanChangeStatus.FAILED if plan_change.retry_count >= 3 else PlanChangeStatus.PENDING
                results.append(f"Error executing plan change {plan_change.id}: {str(e)}")
        
        await self.db.commit()
        return results
    
    async def handle_grace_period(self, days: int = 3) -> List[str]:
        """Handle subscriptions in grace period after failed payment"""
        results = []
        grace_cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        
        # Find subscriptions that have been in grace period too long
        grace_expired = await self.db.execute(
            select(UserSubscription)
            .where(
                and_(
                    UserSubscription.status == SubscriptionStatus.PAST_DUE,
                    UserSubscription.current_period_end <= grace_cutoff
                )
            )
        )
        
        for subscription in grace_expired.scalars():
            try:
                # Downgrade to free plan or suspend
                await self._downgrade_to_free_plan(subscription)
                results.append(f"Downgraded subscription {subscription.id} after grace period")
            except Exception as e:
                results.append(f"Error processing grace period for {subscription.id}: {str(e)}")
        
        await self.db.commit()
        return results
    
    # Private methods
    async def _handle_expired_subscription(self, subscription: UserSubscription):
        """Handle a single expired subscription"""
        plan = await self.db.get(Plan, subscription.plan_id)
        
        if plan and plan.plan_type != PlanType.FREE:
            # Downgrade to free plan
            await self._downgrade_to_free_plan(subscription)
        else:
            # Mark as expired
            subscription.status = SubscriptionStatus.EXPIRED
    
    async def _handle_trial_expiration(self, subscription: UserSubscription):
        """Handle trial expiration"""
        plan = await self.db.get(Plan, subscription.plan_id)
        
        if plan and plan.plan_type != PlanType.FREE:
            # Check if user has payment method (in real app, check with payment provider)
            # For now, downgrade to free plan
            await self._downgrade_to_free_plan(subscription)
            
            # Clear trial dates
            subscription.trial_start = None
            subscription.trial_end = None
    
    async def _handle_auto_renewal(self, subscription: UserSubscription):
        """Handle auto-renewal of subscription"""
        # Calculate next period dates
        if subscription.billing_interval == BillingInterval.MONTHLY:
            next_period_start = subscription.current_period_end
            next_period_end = next_period_start + timedelta(days=30)
        else:  # YEARLY
            next_period_start = subscription.current_period_end
            next_period_end = next_period_start + timedelta(days=365)
        
        # Update subscription dates
        subscription.current_period_start = next_period_start
        subscription.current_period_end = next_period_end
        
        # In real app, this is where you'd process payment
        # For now, we'll assume payment is successful
        
    async def _execute_plan_change(self, plan_change: SubscriptionPlanChange):
        """Execute a scheduled plan change"""
        subscription = await self.db.get(UserSubscription, plan_change.subscription_id)
        if not subscription:
            raise ValueError(f"Subscription {plan_change.subscription_id} not found")
        
        # Update subscription
        subscription.plan_id = plan_change.new_plan_id
        subscription.billing_interval = plan_change.billing_interval
        
        # Mark plan change as completed
        plan_change.status = PlanChangeStatus.COMPLETED
        plan_change.executed_at = datetime.now(timezone.utc)
    
    async def _downgrade_to_free_plan(self, subscription: UserSubscription):
        """Downgrade subscription to free plan"""
        # Find free plan
        free_plan = await self.db.execute(
            select(Plan).where(Plan.plan_type == PlanType.FREE)
        )
        free_plan = free_plan.scalar_one_or_none()
        
        if free_plan:
            subscription.plan_id = free_plan.id
            subscription.status = SubscriptionStatus.ACTIVE
            subscription.billing_interval = BillingInterval.MONTHLY
            
            # Reset period dates for free plan
            now = datetime.now(timezone.utc)
            subscription.current_period_start = now
            subscription.current_period_end = now + timedelta(days=30)
        else:
            subscription.status = SubscriptionStatus.CANCELLED


# Convenience function for background jobs
async def process_subscription_lifecycle():
    """Main function to process all subscription lifecycle tasks"""
    results = []
    
    async for db in get_session():
        service = SubscriptionLifecycleService(db)
        
        # Process all lifecycle tasks
        results.extend(await service.process_expired_subscriptions())
        results.extend(await service.process_trial_expirations())
        results.extend(await service.process_auto_renewals())
        results.extend(await service.process_scheduled_plan_changes())
        results.extend(await service.handle_grace_period())
        
        break  # Exit after first session
    
    return results