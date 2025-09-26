from datetime import datetime, timezone
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
import uuid

from src.usage.models import UsageLog, UsageType
from src.users.models import User
from src.subscriptions.services import SubscriptionService
from src.subscriptions.models import Plan, PlanType, SubscriptionStatus
from src.core.exceptions import UsageLimitExceeded

class UsageLimitService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.subscription_service = SubscriptionService(db)

    async def get_current_monthly_usage(self, user_id: str, usage_type: UsageType) -> int:
        """Get current month's usage for a specific type"""
        now = datetime.now(timezone.utc)
        start_of_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        
        result = await self.db.execute(
            select(func.count(UsageLog.id))
            .where(
                UsageLog.user_id == uuid.UUID(user_id),
                UsageLog.usage_type == usage_type,  # Fixed: was using 'type' instead of 'usage_type'
                UsageLog.created_at >= start_of_month
            )
        )
        return result.scalar_one() or 0

    async def get_monthly_cost(self, user_id: str) -> float:
        """Calculate total cost for current month"""
        now = datetime.now(timezone.utc)
        start_of_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        
        result = await self.db.execute(
            select(func.sum(UsageLog.cost))
            .where(
                UsageLog.user_id == uuid.UUID(user_id),
                UsageLog.created_at >= start_of_month
            )
        )
        return float(result.scalar_one() or 0)

    async def check_rate_limit(self, user_id: str, current_minute_requests: int) -> bool:
        """Check if user has exceeded rate limit"""
        subscription = await self.subscription_service.get_user_subscription(user_id)
        if not subscription or not subscription.plan:
            # Default to FREE plan limits if no subscription or plan
            return current_minute_requests <= 30
        
        # Check if subscription is active
        if subscription.status not in ['active', 'trialing']:
            return False
            
        return current_minute_requests <= subscription.plan.rate_limit_per_minute

    async def check_usage_limits(
        self, 
        user_id: str, 
        usage_type: UsageType,  # Fixed: should be UsageType enum
        cost: float = 0.0
    ) -> Tuple[bool, Optional[str]]:  # Fixed: import Tuple
        """
        Check if the usage is within limits
        Returns: (is_allowed, warning_message)
        """
        # Get user's current plan
        subscription = await self.subscription_service.get_user_subscription(user_id)
        if not subscription:
            # Try to assign free plan
            subscription = await self.subscription_service.assign_free_plan(user_id)
            if not subscription:
                return False, "No active subscription found and couldn't assign free plan"
                
        # Check if subscription is active    
        if subscription.status not in [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIALING]:
            return False, f"Subscription is not active (status: {subscription.status})"

        plan = subscription.plan
        current_usage = await self.get_current_monthly_usage(user_id, usage_type)
        current_cost = await self.get_monthly_cost(user_id)

        # Map usage types to proper checking
        if usage_type == UsageType.api:  # Fixed: use enum values
            if plan.api_calls_limit and current_usage >= plan.api_calls_limit:
                return False, f"API calls limit ({plan.api_calls_limit}) exceeded"
            elif plan.api_calls_limit and current_usage >= plan.api_calls_limit * 0.9:  # 90% warning
                return True, f"Warning: Approaching API calls limit ({current_usage}/{plan.api_calls_limit})"

        elif usage_type == UsageType.webapp:  # Fixed: use enum values
            if plan.webapp_usage_limit and current_usage >= plan.webapp_usage_limit:
                return False, f"Web app usage limit ({plan.webapp_usage_limit}) exceeded"
            elif plan.webapp_usage_limit and current_usage >= plan.webapp_usage_limit * 0.9:  # 90% warning
                return True, f"Warning: Approaching web app usage limit ({current_usage}/{plan.webapp_usage_limit})"

        # Check cost limit
        if plan.monthly_cost_limit:
            new_total_cost = current_cost + cost
            if new_total_cost > float(plan.monthly_cost_limit):
                return False, f"Monthly cost limit (${plan.monthly_cost_limit}) exceeded"
            elif new_total_cost >= float(plan.monthly_cost_limit) * 0.9:  # 90% warning
                return True, f"Warning: Approaching monthly cost limit (${new_total_cost:.2f}/${plan.monthly_cost_limit})"

        return True, None

    async def validate_usage(
        self,
        user_id: str,
        usage_type: UsageType,  # Fixed: should be UsageType enum
        cost: float = 0.0,
        raise_exception: bool = True
    ) -> Tuple[bool, Optional[str]]:  # Fixed: import Tuple
        """
        Validate if usage is allowed and handle limits
        If raise_exception is True, raises UsageLimitExceeded instead of returning False
        """
        is_allowed, message = await self.check_usage_limits(user_id, usage_type, cost)
        
        if not is_allowed and raise_exception:
            raise UsageLimitExceeded(message)
            
        return is_allowed, message