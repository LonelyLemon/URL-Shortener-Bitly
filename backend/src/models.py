from src.core.base_model import Base
from src.users.models import User
from src.apikeys.models import APIKey
from src.chat.models import Conversation, Attachment, Message
from src.usage.models import UsageLog
from src.subscriptions.models import (
    Plan, 
    UserSubscription, 
    SubscriptionPlanChange
)

from sqlalchemy.orm import relationship, Mapped

# Gán relationship cho từng class
User.api_keys = relationship("APIKey", back_populates="user")
User.conversations = relationship("Conversation", back_populates="user")
User.usage_logs = relationship("UsageLog", back_populates="user")
User.subscription = relationship("UserSubscription", back_populates="user", uselist=False)

APIKey.user = relationship("User", back_populates="api_keys")
APIKey.usage_logs = relationship("UsageLog", back_populates="api_key")

Conversation.user = relationship("User", back_populates="conversations")
Conversation.messages = relationship("Message", back_populates="conversation", order_by="Message.created_at")
Conversation.usage_logs = relationship("UsageLog", back_populates="conversation")

Message.conversation = relationship("Conversation", back_populates="messages")

UsageLog.user = relationship("User", back_populates="usage_logs")
UsageLog.api_key = relationship("APIKey", back_populates="usage_logs", passive_deletes=True)
UsageLog.conversation = relationship("Conversation", back_populates="usage_logs", passive_deletes=True)

# Subscription relationships
Plan.subscriptions = relationship("UserSubscription", back_populates="plan")
Plan.subscription_plan_changes_from = relationship(
    "SubscriptionPlanChange",
    foreign_keys="SubscriptionPlanChange.old_plan_id",
    back_populates="old_plan"
)
Plan.subscription_plan_changes_to = relationship(
    "SubscriptionPlanChange",
    foreign_keys="SubscriptionPlanChange.new_plan_id",
    back_populates="new_plan"
)

UserSubscription.user = relationship("User", back_populates="subscription")
UserSubscription.plan = relationship("Plan", back_populates="subscriptions")
UserSubscription.plan_changes = relationship(
    "SubscriptionPlanChange",
    back_populates="subscription",
    order_by="SubscriptionPlanChange.created_at.desc()"
)

# Plan Changes relationships
SubscriptionPlanChange.subscription = relationship(
    "UserSubscription",
    back_populates="plan_changes"
)
SubscriptionPlanChange.old_plan = relationship(
    "Plan",
    foreign_keys="SubscriptionPlanChange.old_plan_id",
    back_populates="subscription_plan_changes_from"
)
SubscriptionPlanChange.new_plan = relationship(
    "Plan",
    foreign_keys="SubscriptionPlanChange.new_plan_id",
    back_populates="subscription_plan_changes_to"
)
