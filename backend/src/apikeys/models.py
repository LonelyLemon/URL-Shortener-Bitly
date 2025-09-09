import uuid
from typing import TYPE_CHECKING
from datetime import datetime

from sqlalchemy import String, ForeignKey, DateTime, Boolean, Float, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import Base
from src.users.models import User

class APIKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    monthly_limit_usd: Mapped[float] = mapped_column(Float, default=10.0)
    
    user: Mapped["User"] = relationship("User",back_populates="api_keys")
    usage_logs: Mapped[list["APIUsageLog"]] = relationship("APIUsageLog", back_populates="api_key")


class APIUsageLog(Base):
    __tablename__ = "api_usage_logs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    api_key_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("api_keys.id"), nullable=True)
    conversation_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("conversations.id"), nullable=True)
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    cost: Mapped[float] = mapped_column(Float)
    model: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=func.now())

    api_key: Mapped["APIKey"] = relationship("APIKey", back_populates="usage_logs")