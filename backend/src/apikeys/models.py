import uuid

from typing import TYPE_CHECKING
from datetime import datetime, timezone

from sqlalchemy import String, ForeignKey, DateTime, Boolean, Float, Integer, func, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import Base
from src.users.models import User
# from src.usage.models import UsageLog

class APIKey(Base):
    __tablename__ = "api_keys"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    monthly_limit_usd: Mapped[float] = mapped_column(Float, default=5.0)
    
    # user: Mapped["User"] = relationship("User", back_populates="api_keys")
    # usage_logs: Mapped[list["UsageLog"]] = relationship("UsageLog", back_populates="api_key")


