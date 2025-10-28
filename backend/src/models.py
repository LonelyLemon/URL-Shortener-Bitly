from src.core.base_model import Base
from src.users.models import User
from src.apikeys.models import APIKey
from src.chat.models import Conversation, Attachment, Message
from src.usage.models import UsageLog

from sqlalchemy.orm import relationship, Mapped

# Gán relationship cho từng class
User.api_keys = relationship("APIKey", back_populates="user")
User.conversations = relationship("Conversation", back_populates="user")
User.usage_logs = relationship("UsageLog", back_populates="user")

APIKey.user = relationship("User", back_populates="api_keys")
APIKey.usage_logs = relationship("UsageLog", back_populates="api_key")

Conversation.user = relationship("User", back_populates="conversations")
Conversation.messages = relationship("Message", back_populates="conversation", order_by="Message.created_at")
Conversation.usage_logs = relationship("UsageLog", back_populates="conversation")

Message.conversation = relationship("Conversation", back_populates="messages")

UsageLog.user = relationship("User", back_populates="usage_logs")
UsageLog.api_key = relationship("APIKey", back_populates="usage_logs", passive_deletes=True)
UsageLog.conversation = relationship("Conversation", back_populates="usage_logs", passive_deletes=True)
