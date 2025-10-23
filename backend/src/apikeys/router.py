import uuid
import secrets
from typing import List, AsyncGenerator, Dict
from datetime import datetime, timezone

from fastapi import (
    APIRouter, 
    Depends, 
    Request, 
    Form, 
    Query, 
    Response, 
    status
)
from fastapi.responses import StreamingResponse
from sqlalchemy.future import select
from sqlalchemy import func, desc

from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.usage.models import UsageType, UsageLog, UsageFeature
from src.apikeys.models import APIKey
from src.apikeys.dependencies import get_api_key
from src.apikeys.services import get_ai_response_streaming_with_usage
from src.apikeys.exceptions import APIKeyNotFound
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
        raise APIKeyNotFound()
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
        async for chunk in stream:
            yield f"data: {chunk}\n\n"
        # log usage khi stream xong
        if usage_info and usage_info["total_tokens"] > 0:
            await request.app.state.arq_pool.enqueue_job(
                "log_usage",
                user_id=str(api_key.user_id),
                api_key_id=str(api_key.id),
                model="gpt-4o-mini",
                usage=usage_info,
                cost=usage_info["cost"],
                usage_type = UsageType.api.value,
                usage_feature=UsageFeature.responses.value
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
            "log_usage",
            user_id=str(api_key.user_id),
            api_key_id=str(api_key.id),
            model="gpt-4o-mini",
            usage=usage_info,
            cost=usage_info["cost"],
            usage_type = UsageType.api.value,
            usage_feature=UsageFeature.responses.value
        )

    return {"response": full_text, "usage": usage_info}
