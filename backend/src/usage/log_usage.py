import uuid

from datetime import datetime, timezone

from src.usage.models import UsageLog, UsageType
from src.core.database import SessionLocal

async def log_usage(ctx,
                    user_id: str,
                    model:str, 
                    usage:dict, 
                    cost:float,
                    usage_type: UsageType,
                    api_key_id:str = None,
                    conversation_id: str = None):
    async with SessionLocal() as db:
        usage_log = UsageLog(
            user_id = uuid.UUID(user_id),
            api_key_id=uuid.UUID(api_key_id) if api_key_id else None,
            conversation_id=uuid.UUID(conversation_id) if conversation_id else None,
            prompt_tokens = usage.get("prompt_tokens", 0) if usage else 0,
            completion_tokens = usage.get("completion_tokens", 0) if usage else 0,
            total_tokens = usage.get("total_tokens", 0) if usage else 0,
            cost = cost,
            model=model,
            usage_type=usage_type,
            created_at=datetime.now(timezone.utc)
        )
        db.add(usage_log)
        await db.commit()

 