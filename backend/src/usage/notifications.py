from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from fastapi import BackgroundTasks

from src.usage.models import UsageLog
from src.core.config import settings
from arq.connections import RedisSettings, create_pool

class UsageNotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_redis(self):
        return await create_pool(RedisSettings(host=settings.REDIS_HOST, port=settings.REDIS_PORT))

    async def should_notify(self, user_id: str, warning_type: str, message: str = None) -> bool:
        """Check if we should send notification (avoid spam)"""
        redis = await self._get_redis()
        key = f"usage_warning:{user_id}:{warning_type}"
        
        # Store warning message in Redis
        await redis.setex(key, 24 * 3600, message or warning_type)
        return True

    async def send_usage_warning(
        self,
        user_id: str,
        warning_type: str,
        message: str,
        background_tasks: BackgroundTasks
    ):
        """Send usage warning notification"""
        if not await self.should_notify(user_id, warning_type):
            return

        
        redis = await self._get_redis()
        await redis.enqueue_job(
            "send_usage_warning_email",
            user_id,
            warning_type,
            message
        )

    async def process_warning(
        self,
        user_id: str,
        warning_message: str,
        background_tasks: BackgroundTasks
    ):
        """Process a usage warning"""
        if "API calls limit" in warning_message:
            await self.send_usage_warning(
                user_id,
                "api_limit",
                warning_message,
                background_tasks
            )
        elif "Web app usage limit" in warning_message:
            await self.send_usage_warning(
                user_id,
                "webapp_limit",
                warning_message,
                background_tasks
            )
        elif "monthly cost limit" in warning_message:
            await self.send_usage_warning(
                user_id,
                "cost_limit",
                warning_message,
                background_tasks
            )