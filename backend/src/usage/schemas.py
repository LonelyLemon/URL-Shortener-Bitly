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
    
class UsageSummaryWithLimitsResponse(BaseModel):
    usage: UsageSummaryResponse
    api_calls_limit: Optional[int] = None
    api_calls_remaining: Optional[int] = None
    webapp_usage_limit: Optional[int] = None
    webapp_usage_remaining: Optional[int] = None
    monthly_cost_limit: Optional[float] = None
    monthly_cost_remaining: Optional[float] = None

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

class UsageStatsResponse(BaseModel):
    api_usage_used: int
    api_usage_limit: Optional[int]
    api_usage_remaining: Optional[int]
    total_tokens_used: int
    prompt_tokens_used: int
    completion_tokens_used: int
    monthly_cost_used: float
    monthly_cost_limit: Optional[float]
    monthly_cost_remaining: Optional[float]
    rate_limit_per_minute: Optional[int]
    current_minute_requests: int

class UsageTestResponse(BaseModel):
    success: bool
    message: str
    warnings: list[str]
    cost_incurred: float