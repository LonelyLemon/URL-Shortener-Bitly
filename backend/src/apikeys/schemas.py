import uuid
from datetime import datetime
from pydantic import BaseModel

class APIKeyBase(BaseModel):
    id: uuid.UUID
    is_active: bool
    usage_count: int
    monthly_limit_usd: float | None = None
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True  

class APIKeyCreateResponse(BaseModel):
    id: uuid.UUID
    api_key: str  

class APIKeyListResponse(APIKeyBase):
    pass 

class APIKeyStatusResponse(BaseModel):
    id: uuid.UUID
    message: str

class APIKeyDeleteResponse(BaseModel):
    id: uuid.UUID
    message: str
