import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from src.usage.models import UsageType, UsageFeature

class UsageSummaryResponse(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0

class UsageLogItem(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    api_key_id: Optional[uuid.UUID] = None
    conversation_id: Optional[uuid.UUID] = None
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    model: Optional[str] = None
    usage_type: UsageType
    usage_feature: UsageFeature
    created_at: datetime

    class Config:
        from_attributes = True

class UsageGroupItem(BaseModel):
    key: str
    requests: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float

class UsageGroupedSummaryResponse(BaseModel):
    items: list[UsageGroupItem]
    total_requests: int
    total_tokens: int
    total_cost: float

class UsageLogListResponse(BaseModel):
    items: list[UsageLogItem]
    total: int