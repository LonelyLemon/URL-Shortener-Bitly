import uuid

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from src.core.exceptions import UsageLimitExceeded
from src.usage.models import UsageLog, UsageType


@dataclass(frozen=True)
class UsageLimitsConfig:
    rate_limit_per_minute: Optional[int] = 60
    api_calls_limit: Optional[int] = 1000
    webapp_usage_limit: Optional[int] = 5000
    monthly_cost_limit: Optional[float] = 100.0


DEFAULT_USAGE_LIMITS = UsageLimitsConfig()


class UsageLimitService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self._limits = DEFAULT_USAGE_LIMITS

    def get_limits(self) -> UsageLimitsConfig:
        return self._limits

    async def get_current_monthly_usage(self, user_id: str, usage_type: UsageType) -> int:
        """Get current month's usage for a specific type"""
        now = datetime.now(timezone.utc)
        start_of_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        
        result = await self.db.execute(
            select(func.count(UsageLog.id)).where(
                UsageLog.user_id == uuid.UUID(user_id),
                UsageLog.usage_type == usage_type,
                UsageLog.created_at >= start_of_month,
            )
        )
        return result.scalar_one() or 0

    async def get_monthly_cost(self, user_id: str) -> float:
        """Calculate total cost for the current month."""
        now = datetime.now(timezone.utc)
        start_of_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        
        result = await self.db.execute(
            select(func.sum(UsageLog.cost)).where(
                UsageLog.user_id == uuid.UUID(user_id),
                UsageLog.created_at >= start_of_month
            )
        )
        return float(result.scalar_one() or 0)

    async def check_rate_limit(self, user_id: str, current_minute_requests: int) -> bool:
        """Check if the per-minute rate limit has been exceeded."""
        limit = self._limits.rate_limit_per_minute
        if limit is None:
            return True
        return current_minute_requests <= limit

    async def check_usage_limits(
        self,
        user_id: str,
        usage_type: UsageType,
        cost: float = 0.0,
    ) -> Tuple[bool, Optional[str]]:
        """Check if the usage is within configured limits."""
        plan = self._limits
        current_usage = await self.get_current_monthly_usage(user_id, usage_type)
        current_cost = await self.get_monthly_cost(user_id)

        if usage_type == UsageType.api:
            if plan.api_calls_limit and current_usage >= plan.api_calls_limit:
                return False, f"API calls limit ({plan.api_calls_limit}) exceeded"
            if plan.api_calls_limit and current_usage >= plan.api_calls_limit * 0.9:
                return True, (
                    "Warning: Approaching API calls limit "
                    f"({current_usage}/{plan.api_calls_limit})"
                )

        elif usage_type == UsageType.webapp:
            if plan.webapp_usage_limit and current_usage >= plan.webapp_usage_limit:
                return False, f"Web app usage limit ({plan.webapp_usage_limit}) exceeded"
            if plan.webapp_usage_limit and current_usage >= plan.webapp_usage_limit * 0.9:
                return True, (
                    "Warning: Approaching web app usage limit "
                    f"({current_usage}/{plan.webapp_usage_limit})"
                )

        if plan.monthly_cost_limit:
            new_total_cost = current_cost + cost
            if new_total_cost > float(plan.monthly_cost_limit):
                return False, f"Monthly cost limit (${plan.monthly_cost_limit}) exceeded"
            if new_total_cost >= float(plan.monthly_cost_limit) * 0.9:
                return True, (
                    "Warning: Approaching monthly cost limit "
                    f"(${new_total_cost:.2f}/${plan.monthly_cost_limit})"
                )

        return True, None

    async def validate_usage(
        self,
        user_id: str,
        usage_type: UsageType,
        cost: float = 0.0,
        raise_exception: bool = True
    ) -> Tuple[bool, Optional[str]]:
        """Validate usage and optionally raise an exception when limits are exceeded."""
        is_allowed, message = await self.check_usage_limits(user_id, usage_type, cost)
        
        if not is_allowed and raise_exception:
            raise UsageLimitExceeded(message)
            
        return is_allowed, message