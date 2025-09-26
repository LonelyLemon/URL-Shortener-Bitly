import uuid
from datetime import datetime, timezone

from src.usage.models import UsageLog, UsageType, UsageFeature
from typing import Optional, Tuple
from fastapi import BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.database import SessionLocal
from src.usage.usage_limits import UsageLimitService
from src.usage.notifications import UsageNotificationService

async def check_usage_limits(
    db: AsyncSession,
    user_id: str,
    usage_type: UsageType,
    cost: float = 0.0
) -> Tuple[bool, Optional[str]]:
    """Check if the usage is within limits"""
    limit_service = UsageLimitService(db)
    return await limit_service.check_usage_limits(user_id, usage_type, cost)

async def log_usage(
    ctx,
    user_id: str,
    model: str, 
    usage: dict, 
    cost: float,
    usage_type: UsageType,
    usage_feature: UsageFeature | str,
    api_key_id: str = None,
    conversation_id: str = None,
    background_tasks: Optional[BackgroundTasks] = None,
    check_limits: bool = True
):
    """
    Log usage with optional limit checking and notifications
    """
    if isinstance(usage_type, str):
        usage_type = UsageType(usage_type)
    if isinstance(usage_feature, str):
        usage_feature = UsageFeature(usage_feature)
        
    async with SessionLocal() as db:
        # Check usage limits if required
        if check_limits:
            is_allowed, warning = await check_usage_limits(db, user_id, usage_type, cost)
            if not is_allowed:
                raise ValueError(warning or "Usage limit exceeded")
            
            # Process warning notification if needed
            if warning and background_tasks:
                notification_service = UsageNotificationService(db)
                await notification_service.process_warning(
                    user_id,
                    warning,
                    background_tasks
                )

        # Create and save usage log
        usage_log = UsageLog(
            user_id = uuid.UUID(user_id),
            api_key_id = uuid.UUID(api_key_id) if api_key_id else None,
            conversation_id = uuid.UUID(conversation_id) if conversation_id else None,
            prompt_tokens = usage.get("prompt_tokens", 0) if usage else 0,
            completion_tokens = usage.get("completion_tokens", 0) if usage else 0,
            total_tokens = usage.get("total_tokens", 0) if usage else 0,
            cost = cost,
            model=model,
            usage_type=usage_type,
            usage_feature=usage_feature,
            created_at=datetime.now(timezone.utc)
        )
        db.add(usage_log)
        await db.commit()
        
        return warning if warning else None
