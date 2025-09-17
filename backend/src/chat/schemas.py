import uuid

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

class ChatCompletionMessageBase(BaseModel):
    content: str
    
    class Config:
        json_schema_extra = {
            "example": {"role": "user", "content": "Hello Chatbot"}
        }
        
class ChatCompletionPayload(BaseModel):
    messages: list[ChatCompletionMessageBase]
    class Config:
        json_schema_extra = {
            "example": {
                "messages": [
                    {"role": "user", "content": "Hello Chatbot"},
                ],
            }
        }

class ConversationBase(BaseModel):
    title: str = Field("New Chat", description="Title of the conversation")
    status: str = Field("active", description="Status of the conversation(archived)")

class ConversationCreate(ConversationBase):
    pass

class ConversationResponse(ConversationBase):
    id: uuid.UUID = Field(description="Unique identifier for the conversation")
    user_id: uuid.UUID = Field(description="ID of the user who owns the conversation")
    created_at: datetime = Field(description="Timestamp when the conversation was created")
    updated_at: datetime = Field(description="Timestamp when the conversation was last updated")
    
    class Config:
        from_attributes = True
        
class MessageBase(BaseModel):
    content_text: str | None = Field(None, description="Text content of the message")
    sender_type: str | None = Field(None, description="Type of the sender (user or AI)")
    # file_url: str | None = Field(None, description="URL of the file attached to the message")
    # file_type: str | None = Field(None, description="Type of the file attached to the message")

class MessageCreate(MessageBase):
    pass

class MessageResponse(MessageBase):
    id: uuid.UUID = Field(description="Unique identifier for the message")
    conversation_id: uuid.UUID = Field(description="ID of the conversation the message belongs to")
    created_at: datetime = Field(description="Timestamp when the message was created")
    updated_at: datetime = Field(description="Timestamp when the message was last updated")

    class Config:
        from_attributes = True

class AttachmentResponse(BaseModel):
    id: uuid.UUID = Field(description="Attachment id")
    conversation_id: uuid.UUID
    openai_file_id: str
    filename: str
    mime_type: Optional[str] = None
    size_bytes: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True