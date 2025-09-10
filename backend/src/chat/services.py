from openai import AsyncOpenAI
from typing import AsyncGenerator, Dict, List, Optional
from uuid import uuid4

from src.core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def get_ai_response_streaming(chat_history: List[Dict[str, str]],
                                    model: str = "gpt-4o-mini",
                                    openai_attachments: Optional[List[Dict]] = None) -> AsyncGenerator[str, None]:
    # input_payload = [{"role": msg["role"], "content": msg["content"]} for msg in chat_history]
    input_payload = []
    input_payload.extend({"role": m["role"], "content": m["content"]} for m in chat_history)
    input_payload.insert(0, {
        "role": "system",
        "content": (
            "You are a helpful assistant. If the user's question may be answered "
            "by the conversation's attached files, use the file_search tool with the connected vector store."
        ),
    })

    file_ids: List[str] = []

    if openai_attachments:
        for item in openai_attachments:
            if isinstance(item, dict) and item.get("file_id"):
                file_ids.append(item["file_id"])

    vector_store_id: Optional[str] = None

    if file_ids:
        vs = await client.vector_stores.create(
            name=f"conv-session-{uuid4()}",
            expires_after={"anchor": "last_active_at", "days": 1},
        )
        vector_store_id = vs.id

        await client.vector_stores.file_batches.create_and_poll(
            vector_store_id=vector_store_id,
            file_ids=file_ids,
        )

    tools = None
    if vector_store_id:
        tools = [{"type": "file_search", "vector_store_ids": [vector_store_id]}]

    try:
        stream = await client.responses.create(
            model=model,
            input=input_payload,
            temperature=0.6,
            tools=tools,
            tool_choice="auto",
            stream=True,
        )
        async with stream as events:
            async for event in events:
                if event.type == "response.output_text.delta":
                    yield event.delta
                elif event.type == "response.error":
                    yield f"Error from AI service: {event.error.type}: {event.error.message}"
    except Exception as e:
        print(f"Error in get_ai_response_streaming: {e}")
        yield f"Error from AI service: {e}"