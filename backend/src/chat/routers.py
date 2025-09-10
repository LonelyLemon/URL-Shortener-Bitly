import json, uuid, re, io, asyncio

from openai import AsyncOpenAI
from datetime import datetime, timezone
from fastapi import (
    APIRouter, 
    Form,
    UploadFile,
    File,
    Query,
    Response, 
    Depends, 
    status, 
    )
from fastapi.responses import StreamingResponse
from typing import Annotated, AsyncGenerator, List, Dict
from sqlalchemy.future import select
from sqlalchemy.sql import func, text
from sqlalchemy import desc, or_, and_

from src.core.database import SessionDep
from src.core.exceptions import InvalidConversation, EmptyQueryException
from src.core.config import settings
from src.auth.dependencies import get_current_user
from src.users.models import User

from src.chat.models import Conversation, Message, Attachment
from src.chat.services import get_ai_response_streaming
from src.chat.schemas import (
    ConversationCreate,
    ConversationResponse, 
    MessageResponse,
    AttachmentResponse
    )


chat_router = APIRouter(
    tags=["Chat"],
    prefix="/chats"
)


@chat_router.post("/createConversation", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_new_conversation(conversation_create: ConversationCreate,
                                  db: SessionDep,
                                  current_user: User = Depends(get_current_user)):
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
async def get_conversations(db: SessionDep,
                            current_user: User = Depends(get_current_user)):
    result = await db.execute(
        select(Conversation).where(Conversation.user_id == current_user.id).order_by(desc(Conversation.created_at))
    )
    conversations = result.scalars().all()

    return [ConversationResponse.model_validate(conv) for conv in conversations]


@chat_router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages(conversation_id: uuid.UUID,
                                    db: SessionDep,
                                    current_user: User = Depends(get_current_user)):
    conversation_query = await db.execute(select(Conversation)
                                          .where(Conversation.id == conversation_id, 
                                                 Conversation.user_id == current_user.id))
    
    conversation = conversation_query.scalar_one_or_none()
    
    if not conversation:
        raise InvalidConversation()
    messages_query = await db.execute(select(Message)
                                      .where(Message.conversation_id == conversation_id)
                                      .order_by(desc(Message.created_at)))
    messages = messages_query.scalars().all()

    return [MessageResponse.model_validate(msg) for msg in messages]


@chat_router.post("/{conversation_id}/files", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_file_to_conversation(conversation_id: uuid.UUID,
                                      db: SessionDep,
                                      current_user: User = Depends(get_current_user),
                                      file: UploadFile = File(...)):
    conv = (await db.execute(select(Conversation)
                             .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id))
            ).scalar_one_or_none()
    
    if not conv:
        raise InvalidConversation()
    
    oai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    # Upload to OpenAI for File Search
    raw = await file.read()
    buf = io.BytesIO(raw)

    # The SDK infers filename from the 'name' attribute on the file-like object
    buf.name = file.filename
    up = await oai.files.create(file=buf, purpose="assistants")
    att = Attachment(conversation_id=conversation_id,
                     openai_file_id=up.id,
                     filename=getattr(up, "filename", file.filename),
                     mime_type=file.content_type,
                     size_bytes=getattr(up, "bytes", getattr(up, "size", None)))
    db.add(att)
    await db.commit(); await db.refresh(att)
    return AttachmentResponse.model_validate(att)


@chat_router.get("/{conversation_id}/files", response_model=List[AttachmentResponse])
async def list_conversation_files(conversation_id: uuid.UUID,
                                  db: SessionDep,
                                  current_user: User = Depends(get_current_user)):
    conv = (await db.execute(select(Conversation)
                             .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id))
            ).scalar_one_or_none()
    
    if not conv:
        raise InvalidConversation()
    
    rows = (await db.execute(select(Attachment)
                             .where(Attachment.conversation_id == conversation_id)
                             .order_by(desc(Attachment.created_at)))
            ).scalars().all()
    return [AttachmentResponse.model_validate(x) for x in rows]


@chat_router.delete("/{conversation_id}/files/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation_file(conversation_id: uuid.UUID,
                                   attachment_id: uuid.UUID,
                                   db: SessionDep,
                                   current_user: User = Depends(get_current_user)):
    conv = (await db.execute(select(Conversation)
                             .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id))
            ).scalar_one_or_none()
    
    if not conv:
        raise InvalidConversation()
    
    att = (await db.execute(select(Attachment)
                            .where(Attachment.id == attachment_id, Attachment.conversation_id == conversation_id))
            ).scalar_one_or_none()
    
    if not att:
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    # Try remote delete; ignore failures
    try:
        from openai import AsyncOpenAI
        from src.core.config import settings
        oai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        await oai.files.delete(att.openai_file_id)
    except Exception:
        pass

    await db.delete(att); await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@chat_router.post("/{conversation_id}/completion", response_class=StreamingResponse, response_model=None )
async def send_chat_message_and_get_completion(conversation_id: uuid.UUID,
                                               user_input: Annotated[str, Form()], 
                                               db: SessionDep,
                                               current_user: User = Depends(get_current_user)) -> StreamingResponse:
    # 1. Verify ownership of the conversation
    conversation_query = await db.execute(select(Conversation)
                                          .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id))
    conversation = conversation_query.scalar_one_or_none()

    if not conversation:
        raise InvalidConversation()

    # 2. Load the full chat history from the database for this conversation to provide AI context
    messages_query = await db.execute(select(Message)
                                      .where(Message.conversation_id == conversation_id)
                                      .order_by(Message.created_at))
    
    db_messages = messages_query.scalars().all()

    # 3. Add the new user message to the database
    new_user_msg = Message(
        conversation_id=conversation_id,
        sender_type="user",
        content_text=user_input
    )

    db.add(new_user_msg)
    await db.commit() 
    await db.refresh(new_user_msg) 

    # 4. Prepare chat history for the AI service
    ai_chat_history: List[Dict[str, str]] = [
        {"role": "system", "content": "You are a helpful assistant."}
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
            # Attach any OpenAI files belonging to this conversation (enable File Search)
            att_rows = (await db.execute(
                select(Attachment).where(Attachment.conversation_id == conversation_id)
                )).scalars().all()
            openai_attachments = [
                {"file_id": a.openai_file_id, "tools": [{"type": "file_search"}]}
                for a in att_rows
            ] if att_rows else None

            # Call the AI service with the prepared chat history
            async for chunk in get_ai_response_streaming(
                chat_history=ai_chat_history,
                openai_attachments=openai_attachments
            ): 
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
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    conversation_query = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id, Conversation.user_id == current_user.id )
    )
    conversation = conversation_query.scalar_one_or_none()
    if not conversation:
        raise InvalidConversation()
    
    conversation.title = new_title
    conversation.updated_at = datetime.now(timezone.utc)
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    return conversation
        
        
@chat_router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: uuid.UUID,
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    conversation_query = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = conversation_query.scalar_one_or_none()
    if not conversation:
        raise InvalidConversation()
    
    await db.execute(Message.__table__.delete().where(Message.conversation_id == conversation.id))
    
    await db.delete(conversation)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@chat_router.get("/search")
async def search(db: SessionDep,
                 current_user: User = Depends(get_current_user),
                 query: str = Query(..., min_length=1, max_length=100),
                 limit: int = Query(20, ge=1, le=200),
                 offset: int = Query(0, ge=0)
                 ):
    if not query.strip():
        raise EmptyQueryException()
    
    terms = re.findall(r"[A-Za-z0-9_]+", query)

    if not terms:
        raise EmptyQueryException()
    
    tsquery_string = " & ".join(f"{term}:*" for term in terms)
    tsquery = func.to_tsquery('english', tsquery_string)

    conv_like = or_(*[func.lower(Conversation.title).ilike(f"%{term.lower()}%") for term in terms])
    msg_like  = or_(*[func.lower(Message.content_text).ilike(f"%{term.lower()}%") for term in terms])

    conv_query = select(Conversation, func.ts_rank(Conversation.search_vector, tsquery).label('rank')
                        ).where(Conversation.user_id == current_user.id, or_(Conversation.search_vector.op('@@')(tsquery), conv_like)
                        ).order_by(text('rank DESC')).offset(offset).limit(limit)
    conv_rows = (await db.execute(conv_query)).all()

    mess_query = select(Message, func.ts_rank(Message.search_vector, tsquery).label('rank')
                        ).join(Conversation, Conversation.id == Message.conversation_id
                        ).where(Conversation.user_id == current_user.id, or_(Message.search_vector.op('@@')(tsquery), msg_like)
                        ).order_by(text('rank DESC')).offset(offset).limit(limit)
    mess_rows = (await db.execute(mess_query)).all()

    conversations = [
        {"conversation": ConversationResponse.model_validate(row[0]), "rank": float(row[1] or 0)}
        for row in conv_rows
    ]

    messages = [
        {"message": MessageResponse.model_validate(row[0]), "rank": float(row[1] or 0)}
        for row in mess_rows
    ]
    
    return {
        "conversations": conversations, 
        "messages": messages
    }