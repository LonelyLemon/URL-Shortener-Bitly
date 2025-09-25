import uuid
from typing import List, Optional
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, desc

from src.subscriptions.models import Plan, UserSubscription, PlanType, SubscriptionStatus
from src.users.models import User
from src.models import UserSubscription

class PlanService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_plans(self, include_inactive: bool = False) -> List[Plan]:
        """Get all subscription plans"""
        query = select(Plan)
        
        if not include_inactive:
            query = query.where(Plan.is_active == True)
            
        query = query.order_by(Plan.sort_order, Plan.price_monthly)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_plan_by_id(self, plan_id: uuid.UUID) -> Optional[Plan]:
        """Get plan by ID"""
        result = await self.db.execute(
            select(Plan).where(Plan.id == plan_id)
        )
        return result.scalar_one_or_none()

    async def get_plan_by_type(self, plan_type: PlanType) -> Optional[Plan]:
        """Get plan by type"""
        result = await self.db.execute(
            select(Plan).where(Plan.plan_type == plan_type)
        )
        return result.scalar_one_or_none()

class SubscriptionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_subscription(self, user_id: uuid.UUID) -> Optional[UserSubscription]:
        """Get user's current subscription"""
        result = await self.db.execute(
            select(UserSubscription)
            .options(selectinload(UserSubscription.plan))
            .where(
                and_(
                    UserSubscription.user_id == user_id,
                    UserSubscription.status.in_([
                        SubscriptionStatus.ACTIVE,
                        SubscriptionStatus.TRIALING
                    ])
                )
            )
            .order_by(desc(UserSubscription.created_at))
        )
        return result.scalar_one_or_none()

    async def assign_free_plan(self, user_id: uuid.UUID) -> Optional[UserSubscription]:
        """Assign free plan to new user"""
        # Check if user already has a subscription
        existing_subscription = await self.get_user_subscription(user_id)
        if existing_subscription:
            return existing_subscription
            
        plan_service = PlanService(self.db)
        free_plan = await plan_service.get_plan_by_type(PlanType.FREE)
        
        if not free_plan:
            raise ValueError("Free plan not configured in database")
            
        now = datetime.now(timezone.utc)
        
        subscription = UserSubscription(
            user_id=user_id,
            plan_id=free_plan.id,
            status=SubscriptionStatus.ACTIVE,
            started_at=now,
            current_period_start=now,
            current_period_end=now + timedelta(days=365),  # Free plan "expires" in 1 year
            auto_renew=True
        )
        
        self.db.add(subscription)
        await self.db.commit()
        await self.db.refresh(subscription)
        
        # Load plan relationship
        await self.db.refresh(subscription, ["plan"])
        return subscription

    async def get_user_current_plan(self, user_id: uuid.UUID) -> Optional[Plan]:
        """Get user's current plan (simplified helper method)"""
        subscription = await self.get_user_subscription(user_id)
        return subscription.plan if subscription else None

    async def is_user_on_plan_type(self, user_id: uuid.UUID, plan_type: PlanType) -> bool:
        """Check if user is on specific plan type"""
        subscription = await self.get_user_subscription(user_id)
        if not subscription:
            return plan_type == PlanType.FREE  # Default to free
        return subscription.plan.plan_type == plan_type