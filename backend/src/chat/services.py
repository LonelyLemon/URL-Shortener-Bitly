import tiktoken
from openai import AsyncOpenAI
from typing import AsyncGenerator, Dict, List, Optional, Tuple
from uuid import uuid4

from src.core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

PRICING_WEBAPP = {
    "gpt-4o-mini": {"prompt": 0.15 / 1_000_000, "completion": 0.60 / 1_000_000},
    # "gpt-4o": {"prompt": 5.00 / 1_000_000, "completion": 15.00 / 1_000_000},
}

def estimate_usage(messages_payload, full_output, model, pricing):
    # rough estimate: content-only; chat overhead not included (see Note below)
    def _count(msgs):
        try:
            enc = tiktoken.encoding_for_model(model)
        except Exception:
            enc = tiktoken.get_encoding("cl100k_base")
        return sum(len(enc.encode(m.get("content") or "")) for m in msgs)

    prompt_tokens = _count(messages_payload)
    completion_tokens = _count([{"role": "assistant", "content": full_output or ""}])
    total = prompt_tokens + completion_tokens
    price = pricing.get(model, pricing["gpt-4o-mini"])
    cost = prompt_tokens * price["prompt"] + completion_tokens * price["completion"]
    return prompt_tokens, completion_tokens, total, cost


async def get_ai_response_streaming(
    chat_history: List[Dict[str, str]],
    model: str = "gpt-4o-mini",
    openai_attachments: Optional[List[Dict]] = None
) -> Tuple[AsyncGenerator[str, None], dict]:
    """
    Returns (async text generator, usage_info).
    The generator yields plain text deltas from the OpenAI Responses streaming API.
    """
    input_payload: List[Dict[str, str]] = []
    input_payload.extend({"role": m["role"], "content": m["content"]} for m in chat_history)
    input_payload.insert(0, {
        "role": "system",
        "content": (
            "You are a helpful assistant. If the user's question may be answered "
            "by the conversation's attached files, use the file_search tool with the connected vector store."
        ),
    })

    # Collect file IDs for vector store (File Search)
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

    usage_info = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "cost": 0.0,
    }

    async def generator() -> AsyncGenerator[str, None]:
        nonlocal usage_info
        full_output = ""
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
                        delta = event.delta or ""
                        full_output += delta
                        yield delta
                    elif event.type == "response.completed":
                        if getattr(event, "response", None) and getattr(event.response, "usage", None):
                            u = event.response.usage
                            input_tokens = getattr(u, "input_tokens", 0) or 0
                            output_tokens = getattr(u, "output_tokens", 0) or 0
                            usage_info["prompt_tokens"] = input_tokens
                            usage_info["completion_tokens"] = output_tokens
                            usage_info["total_tokens"] = input_tokens + output_tokens
                            price = PRICING_WEBAPP.get(model, PRICING_WEBAPP["gpt-4o-mini"])
                            usage_info["cost"] = (
                                input_tokens * price["prompt"] + output_tokens * price["completion"]
                            )
                    elif event.type == "response.error":
                        err = f"Error from AI service: {event.error.type}: {event.error.message}"
                        yield err
        except Exception as e:
            yield f"Error from AI service: {e}"
        finally:
            if usage_info["total_tokens"] == 0:
                pt, ct, tt, c = estimate_usage(input_payload, full_output, model, PRICING_WEBAPP)
                usage_info.update({
                    "prompt_tokens": pt,
                    "completion_tokens": ct,
                    "total_tokens": tt,
                    "cost": c
                })

                
    return generator(), usage_info