import uuid
import enum
from typing import TYPE_CHECKING
from datetime import datetime, timezone

from sqlalchemy import String, ForeignKey, DateTime, Boolean, Float, Integer, func, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import Base
from src.users.models import User
from src.apikeys.models import APIKey
from src.chat.models import Conversation

class UsageType(enum.Enum):
    webapp = "webapp"
    api = "api"

class UsageFeature(enum.Enum):
    responses = "responses"
    files = "files"

class UsageLog(Base):
    __tablename__ = "usage_logs"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    api_key_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("api_keys.id", ondelete="SET NULL"), nullable=True)
    conversation_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("conversations.id", ondelete="SET NULL"), nullable=True)
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    cost: Mapped[float] = mapped_column(Float)
    model: Mapped[str] = mapped_column(String(100))
    usage_type: Mapped[UsageType] = mapped_column(Enum(UsageType))
    usage_feature: Mapped[UsageFeature] = mapped_column(Enum(UsageFeature), nullable=False, server_default="responses")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())

    
   