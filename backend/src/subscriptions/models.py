import uuid
import enum
from enum import StrEnum
from typing import TYPE_CHECKING, Optional
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import String, ForeignKey, DateTime, Boolean, Float, Integer, func, Enum, DECIMAL, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import Base


class PlanType(enum.Enum):
    FREE = "free"
    BASIC = "basic" 
    PRO = "pro"
    ENTERPRISE = "enterprise"
    

class BillingInterval(enum.Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"
    

class SubscriptionStatus(enum.Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"
    

class Plan(Base):
    __tablename__ = "plans"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    plan_type: Mapped[PlanType] = mapped_column(Enum(PlanType), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Pricing
    price_monthly: Mapped[Decimal] = mapped_column(DECIMAL(10, 2), default=0)
    price_yearly: Mapped[Decimal] = mapped_column(DECIMAL(10, 2), default=0)
    
    # Usage Limits
    api_calls_limit: Mapped[int] = mapped_column(Integer, nullable=True)  # null = unlimited
    webapp_usage_limit: Mapped[int] = mapped_column(Integer, nullable=True)  # null = unlimited
    monthly_cost_limit: Mapped[Decimal] = mapped_column(DECIMAL(10, 2), nullable=True)  # USD
    
    # Infrastructure Limits
    api_keys_limit: Mapped[int] = mapped_column(Integer, default=1)
    rate_limit_per_minute: Mapped[int] = mapped_column(Integer, default=60)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

class UserSubscription(Base):
    __tablename__ = "user_subscriptions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("plans.id"), nullable=False)
    
    # Subscription details
    status: Mapped[SubscriptionStatus] = mapped_column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)
    billing_interval: Mapped[BillingInterval] = mapped_column(Enum(BillingInterval), default=BillingInterval.MONTHLY)
    
    # Dates
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    current_period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    current_period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    cancelled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Trial
    trial_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    trial_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Auto-renewal
    auto_renew: Mapped[bool] = mapped_column(Boolean, default=True)