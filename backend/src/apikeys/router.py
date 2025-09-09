import uuid
import secrets
from typing import List, AsyncGenerator, Dict
from datetime import datetime, timezone

from fastapi import (
    APIRouter, Depends, Request, Form, Query, Response, status
)
from fastapi.responses import StreamingResponse
from sqlalchemy.future import select
from sqlalchemy import func, desc

from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.apikeys.models import APIKey, APIUsageLog
from src.apikeys.dependencies import get_api_key
from src.apikeys.services import get_ai_response_streaming_with_usage
from src.apikeys.schemas import (
    APIKeyCreateResponse,
    APIKeyListResponse,
    APIKeyStatusResponse,
    APIKeyDeleteResponse
)
apikey_router = APIRouter(
    prefix="/apikeys",
    tags=["API Keys"]
)

# ===================== API KEY MANAGEMENT ======================

@apikey_router.post("/", response_model=APIKeyCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    raw_key = secrets.token_urlsafe(32)
    new_key = APIKey(user_id=current_user.id, key=raw_key)
    db.add(new_key)
    await db.commit()
    await db.refresh(new_key)
    return APIKeyCreateResponse(
        id=new_key.id,
        api_key=raw_key
    )

@apikey_router.get("/", response_model=list[APIKeyListResponse])
async def list_api_keys(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(APIKey).where(APIKey.user_id == current_user.id))
    keys = result.scalars().all()
    return keys

@apikey_router.delete("/{api_key_id}", response_model=APIKeyDeleteResponse)
async def delete_api_key(
    api_key_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(APIKey).where(APIKey.id == api_key_id, APIKey.user_id == current_user.id))
    api_key = result.scalar_one_or_none()
    if not api_key:
        return Response(status_code=status.HTTP_404_NOT_FOUND,detail="API key not found")
    await db.delete(api_key)
    await db.commit()
    return APIKeyDeleteResponse(id = api_key_id, message="API key deleted successfully")


# ===================== CHAT USING API KEY ======================

@apikey_router.post("/chat/stream")
async def chat_with_api_key_stream(
    request: Request,
    prompt: str = Form(...),
    api_key: APIKey = Depends(get_api_key)
):
    chat_history = [{"role": "user", "content": prompt}]
    stream, usage_info = await get_ai_response_streaming_with_usage(chat_history)

    async def generate():
        full_text = ""
        async for chunk in stream:
            full_text += chunk
            yield chunk
        # log usage khi stream xong
        if usage_info and usage_info["total_tokens"] > 0:
            await request.app.state.arq_pool.enqueue_job(
                "log_api_usage",
                user_id=str(api_key.user_id),
                api_key_id=str(api_key.id),
                model="gpt-4o-mini",
                usage=usage_info,
                cost=usage_info["cost"],
            )

    return StreamingResponse(generate(), media_type="text/event-stream")


@apikey_router.post("/chat/completion")
async def chat_with_api_key_completion(
    request: Request,
    prompt: str = Form(...),
    api_key: APIKey = Depends(get_api_key)
):
    chat_history = [{"role": "user", "content": prompt}]
    stream, usage_info = await get_ai_response_streaming_with_usage(chat_history)

    full_text = ""
    async for chunk in stream:
        full_text += chunk

    if usage_info and usage_info["total_tokens"] > 0:
        await request.app.state.arq_pool.enqueue_job(
            "log_api_usage",
            user_id=str(api_key.user_id),
            api_key_id=str(api_key.id),
            model="gpt-4o-mini",
            usage=usage_info,
            cost=usage_info["cost"],
        )

    return {"response": full_text, "usage": usage_info}


# ===================== USAGE & COST ======================

@apikey_router.get("/{api_key_id}/usage-history")
async def get_usage_history(
    api_key_id: uuid.UUID,
    db: SessionDep,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    result = await db.execute(
        select(APIUsageLog)
        .where(APIUsageLog.api_key_id == api_key_id)
        .order_by(desc(APIUsageLog.created_at))
        .limit(limit)
        .offset(offset)
    )
    logs = result.scalars().all()
    return [
        {
            "id": str(log.id),
            "model": log.model,
            "prompt_tokens": log.prompt_tokens,
            "completion_tokens": log.completion_tokens,
            "total_tokens": log.total_tokens,
            "cost": log.cost,
            "created_at": log.created_at,
        }
        for log in logs
    ]


@apikey_router.get("/usage-summary")
async def get_usage_summary(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(
            func.sum(APIUsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(APIUsageLog.completion_tokens).label("completion_tokens"),
            func.sum(APIUsageLog.total_tokens).label("total_tokens"),
            func.sum(APIUsageLog.cost).label("cost")
        ).where(APIUsageLog.user_id == current_user.id)
    )
    row = result.mappings().first()
    return {
        "prompt_tokens": row["prompt_tokens"] or 0,
        "completion_tokens": row["completion_tokens"] or 0,
        "total_tokens": row["total_tokens"] or 0,
        "cost": row["cost"] or 0.0,
    }
