from datetime import datetime, timezone

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import func
from sqlalchemy.future import select

from src.core.exceptions import APIKeyInvalid
from src.core.database import SessionDep
from src.apikeys.models import APIKey 
from src.usage.models import UsageLog 

async def get_api_key(db: SessionDep, x_api_key: str = Header(...)) -> APIKey:
    if x_api_key.startswith("Bearer "):
        x_api_key = x_api_key.split(" ")[1]

    result = await db.execute(select(APIKey).where(APIKey.key == x_api_key, APIKey.is_active == True))
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise APIKeyInvalid()

    if api_key.monthly_limit_usd:
        result = await db.execute(
            select(func.sum(UsageLog.cost))
            .where(UsageLog.api_key_id == api_key.id)
            .where(func.date_trunc("month", UsageLog.created_at) == func.date_trunc("month", func.now()))
        )
        total_cost = result.scalar() or 0
        if total_cost >= api_key.monthly_limit_usd:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="API key quota exceeded"
            )

    api_key.usage_count += 1
    api_key.updated_at = datetime.now(timezone.utc)
    db.add(api_key)
    await db.commit()

    return api_key
