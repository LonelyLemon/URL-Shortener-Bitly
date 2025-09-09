from src.apikeys.models import APIUsageLog
from src.core.database import SessionLocal

async def log_api_usage(ctx, user_id, api_key_id=None, conversation_id=None, model:str=None, usage:dict=None, cost:float=0.0):
    async with SessionLocal() as db:
        usage_log = APIUsageLog(
            user_id = user_id,
            api_key_id = api_key_id,
            conversation_id = conversation_id,
            prompt_tokens = usage.get("prompt_tokens", 0) if usage else 0,
            completion_tokens = usage.get("completion_tokens", 0) if usage else 0,
            total_tokens = usage.get("total_tokens", 0) if usage else 0,
            cost = cost,
            model=model,
        )
        db.add(usage_log)
        await db.commit()

 