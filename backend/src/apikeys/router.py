import secrets
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.apikeys.models import APIKey, APIUsageLog
from src.apikeys.schemas import APIKeyBase, APIKeyCreateResponse, APIKeyDeleteResponse, APIKeyListResponse, APIKeyStatusResponse


apikey_router = APIRouter(prefix="/apikeys", tags=["API Keys"])

@apikey_router.post("/create", response_model=APIKeyCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    new_key = secrets.token_urlsafe(32)

    api_key = APIKey(
        user_id=current_user.id,
        key=new_key,
        is_active=True,
        usage_count=0,
        monthly_limit_usd=10.0,  
        created_at=datetime.utcnow(),
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return {"api_key": api_key.key, "id": api_key.id}


@apikey_router.get("/", response_model=list[APIKeyListResponse])
async def list_api_keys(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(APIKey).where(APIKey.user_id == current_user.id)
    )
    keys = result.scalars().all()
    return keys
    # return [
    #     {
    #         "id": key.id,
    #         "is_active": key.is_active,
    #         "usage_count": key.usage_count,
    #         "monthly_limit_usd": key.monthly_limit_usd,
    #         "created_at": key.created_at,
    #         "last_used_at": key.last_used_at,
    #     }
    #     for key in keys
    # ]


@apikey_router.put("/{key_id}/deactivate", response_model=APIKeyStatusResponse)
async def deactivate_api_key(
    key_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(APIKey).where(APIKey.id == key_id, APIKey.user_id == current_user.id)
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")

    api_key.is_active = False
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return {"id": api_key.id, "message": "API key deactivated"}

@apikey_router.put("/{key_id}/reactivate", response_model=APIKeyStatusResponse)
async def reactivate_api_key(
    key_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(APIKey).where(APIKey.id == key_id, APIKey.user_id == current_user.id)
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")

    if api_key.is_active:
        return {"message": "API key is already active", "id": str(api_key.id)}

    api_key.is_active = True
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return {"id": api_key.id, "message": "API key reactivated"}

@apikey_router.delete("/{key_id}", response_model=APIKeyDeleteResponse, status_code=status.HTTP_200_OK)
async def delete_api_key(
    key_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(APIKey).where(APIKey.id == key_id, APIKey.user_id == current_user.id)
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")

    await db.delete(api_key)
    await db.commit()

    return {"id": key_id, "message": "API key deleted"}


# Usage summary theo API key
@apikey_router.get("/{api_key_id}/usage-summary")
async def get_usage_summary_by_api_key(
    api_key_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(
            func.sum(APIUsageLog.prompt_tokens).label("total_prompt_tokens"),
            func.sum(APIUsageLog.completion_tokens).label("total_completion_tokens"),
            func.sum(APIUsageLog.total_tokens).label("total_tokens"),
            func.sum(APIUsageLog.cost).label("cost")
        ).where(APIUsageLog.api_key_id == api_key_id)
    )
    summary = result.mappings().first()
    return {
        "api_key_id": str(api_key_id),
        "prompt_tokens": summary["total_prompt_tokens"] or 0,
        "completion_tokens": summary["total_completion_tokens"] or 0,
        "total_tokens": summary["total_tokens"] or 0,
        "cost": summary["cost"] or 0.0,
    }

# Usage summary theo user (end-user)
@apikey_router.get("/user/{user_id}/usage-summary")
async def get_usage_summary_by_user(
    user_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(
            func.sum(APIUsageLog.prompt_tokens).label("total_prompt_tokens"),
            func.sum(APIUsageLog.completion_tokens).label("total_completion_tokens"),
            func.sum(APIUsageLog.total_tokens).label("total_tokens"),
            func.sum(APIUsageLog.cost).label("cost")
        ).where(APIUsageLog.user_id == user_id, APIUsageLog.api_key_id == None)
    )
    summary = result.mappings().first()
    return {
        "user_id": str(user_id),
        "prompt_tokens": summary["total_prompt_tokens"] or 0,
        "completion_tokens": summary["total_completion_tokens"] or 0,
        "total_tokens": summary["total_tokens"] or 0,
        "cost": summary["cost"] or 0.0,
    }

@apikey_router.get("/{api_key_id}/usage-logs")
async def get_usage_logs(api_key_id: uuid.UUID, db: SessionDep, current_user: User = Depends(get_current_user)):
    result = await db.execute(
        select(APIUsageLog)
        .where(APIUsageLog.api_key_id == api_key_id)
        .order_by(APIUsageLog.created_at.desc())
    )
    logs = result.scalars().all()
    return [
        {
            "id": str(log.id),
            "prompt_tokens": log.prompt_tokens,
            "completion_tokens": log.completion_tokens,
            "total_tokens": log.total_tokens,
            "cost": log.cost,
            "model": log.model,
            "created_at": log.created_at,
        }
        for log in logs
    ]
