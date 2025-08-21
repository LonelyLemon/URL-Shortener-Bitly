from datetime import datetime, timezone
import json
from fastapi import APIRouter, Request, Form, Response, Depends, status, HTTPException
from fastapi.responses import StreamingResponse
from typing import Annotated, AsyncGenerator, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
import uuid

from src.core.database import get_session
from src.auth.dependencies import get_current_user
from src.users.models import User

from src.chat.models import Conversation, Message
from src.chat.services import get_ai_response_streaming
from src.chat.schemas import ConversationCreate, MessageCreate, ConversationResponse, MessageResponse, ChatCompletionMessageBase, ChatCompletionPayload


chat_router = APIRouter(
    tags=["Chat"],
    prefix="/chats"
)


@chat_router.post("/new", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_new_conversation(
    conversation_create: ConversationCreate,
    db: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    new_conversation = Conversation(
        user_id=current_user.id,
        title=conversation_create.title,
        status=conversation_create.status
    )
    db.add(new_conversation)
    await db.commit()
    await db.refresh(new_conversation)
    return new_conversation


@chat_router.get("/", response_model=List[ConversationResponse])
async def get_conversations(
    db: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Conversation).where(Conversation.user_id == current_user.id).order_by(desc(Conversation.created_at))
    )
    conversations = result.scalars().all()
    return [ConversationResponse.model_validate(conv) for conv in conversations]


@chat_router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    conversation_query = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = conversation_query.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    messages_query = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(desc(Message.created_at))
    )
    messages = messages_query.scalars().all()
    return [MessageResponse.model_validate(msg) for msg in messages]


@chat_router.post(
    "/{conversation_id}/completion",
    response_class=StreamingResponse,
    response_model=None 
)
async def send_chat_message_and_get_completion(
    conversation_id: uuid.UUID,
    user_input: Annotated[str, Form()], # User's message as form data
    db: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> StreamingResponse:
    # 1. Verify ownership of the conversation
    conversation_query = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = conversation_query.scalar_one_or_none()

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found or not owned by user")

    # 2. Load the full chat history from the database for this conversation to provide AI context
    messages_query = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    db_messages = messages_query.scalars().all()

    # 3. Add the new user message to the database
    new_user_msg = Message(
        conversation_id=conversation_id,
        sender_type="user",
        content_text=user_input
    )
    db.add(new_user_msg)
    await db.commit() # Commit the user message immediately
    await db.refresh(new_user_msg) # Refresh to get any DB-generated values (e.g., created_at)

    # 4. Prepare chat history for the AI service
    ai_chat_history: List[Dict[str, str]] = [
        {"role": "system", "content": "You are a python tutor AI, you will help user to write python code and explain it."}
    ]
    for msg in db_messages:
        if msg.content_text:
            role_map = {"user": "user", "ai": "assistant"} 
            ai_chat_history.append(
                {"role": role_map.get(msg.sender_type, "user"), "content": msg.content_text}
            )
    ai_chat_history.append( # Add the new user message
        {"role": "user", "content": new_user_msg.content_text}
    )

    # 5. Define the asynchronous generator to stream AI response and save to database
    async def generate_bot_response_stream() -> AsyncGenerator[str, None]:
        full_bot_response = ""
        try:
            # Call the AI service with the prepared chat history
            async for chunk in get_ai_response_streaming(chat_history=ai_chat_history): 
                full_bot_response += chunk
                yield chunk 

        except Exception as e:
            print(f"Error during AI streaming or saving message: {e}")
            # Yield an error message to the client
            yield f"Error from AI: {e}"
        finally:
            # 6. After the stream completes (or an error occurs), save the full AI response to the database
            new_ai_msg = Message(
                conversation_id=conversation_id,
                sender_type="ai",
                content_text=full_bot_response
            )
            db.add(new_ai_msg)
            await db.commit()
            await db.refresh(new_ai_msg)

            # Update the conversation's `updated_at` timestamp
            conversation.updated_at = datetime.now(timezone.utc)
            db.add(conversation)
            await db.commit()
            await db.refresh(conversation)

    # 7. Return StreamingResponse to the client
    return StreamingResponse(generate_bot_response_stream(), media_type="text/event-stream")

#Endpoint to rename conversation
@chat_router.put("/{conversation_id}/rename", response_model=ConversationResponse)
async def rename_conversation(
    conversation_id: uuid.UUID,
    new_title: Annotated[str, Form()],
    db: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    conversation_query = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id )
    )
    conversation = conversation_query.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail='conversation not found or not owned by user')
    
    conversation.title = new_title
    conversation.updated_at = datetime.now(timezone.utc)
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    return conversation
        
        
@chat_router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    conversation_query = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = conversation_query.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="conversation not found or not owned by user")
    
    await db.execute(Message.__table__.delete().where(Message.conversation_id == Conversation.id))
    
    await db.delete(conversation)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)




    
    
    
    
    
    
    
    