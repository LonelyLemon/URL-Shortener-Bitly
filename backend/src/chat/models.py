import uuid 
from sqlalchemy import String, ForeignKey, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TSVECTOR

from src.core.base_model import Base


class Conversation(Base):
    __tablename__ = "conversations"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="New Chat")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")
    search_vector = Column(TSVECTOR)
    
    # messages: Mapped[list["Message"]] = relationship( back_populates="conversation", order_by="Message.created_at")
    
    
class Message(Base):
    __tablename__ = "messages"
    sender_type: Mapped[str] = mapped_column(String(50), nullable=False)
    # user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    conversation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("conversations.id"), nullable=False)
    content_text: Mapped[str] = mapped_column(String, nullable=True)
    search_vector = Column(TSVECTOR)

    # file_url: Mapped[str | None] = mapped_column(String, nullable=True)
    # file_type: Mapped[str | None] = mapped_column(String, nullable=True)
    
    # conversation: Mapped["Conversation"] = relationship(back_populates="messages")