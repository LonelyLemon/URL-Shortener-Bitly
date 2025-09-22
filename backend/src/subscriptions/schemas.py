import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field

from src.subscriptions.models import PlanType, BillingInterval, SubscriptionStatus

class PlanResponse(BaseModel):
    id: uuid.UUID
    name: str
    plan_type: PlanType
    description: Optional[str] = None
    
    # Pricing
    price_monthly: Decimal
    price_yearly: Decimal
    
    # Limits
    api_calls_limit: Optional[int] = None
    webapp_usage_limit: Optional[int] = None
    monthly_cost_limit: Optional[Decimal] = None
    api_keys_limit: int
    rate_limit_per_minute: int
    
    # Status
    is_active: bool
    sort_order: int
    
    class Config:
        from_attributes = True

class UserSubscriptionResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    plan_id: uuid.UUID
    
    status: SubscriptionStatus
    billing_interval: BillingInterval
    
    started_at: datetime
    current_period_start: datetime
    current_period_end: datetime
    cancelled_at: Optional[datetime] = None
    
    trial_start: Optional[datetime] = None
    trial_end: Optional[datetime] = None
    
    auto_renew: bool
    
    # Include plan details
    plan: PlanResponse
    
    class Config:
        from_attributes = True