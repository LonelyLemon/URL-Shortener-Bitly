from openai import AsyncOpenAI
from typing import AsyncGenerator, Dict, List, Tuple

from src.core.config import settings
import asyncio

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def get_ai_response_streaming(
    chat_history: List[Dict[str, str]],
    model: str = "gpt-4o-mini"
) -> Tuple[AsyncGenerator[str, None], dict]:
    messages_payload=[]
    for msg in chat_history:
        messages_payload.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    try:
        stream = await client.chat.completions.create(
            model=model,
            messages=messages_payload,
            temperature=0.6,
            stream=True
        )
        async def stream_generator():
            async for chunk in stream:
                content = ""
                if chunk.choices and len(chunk.choices) > 0:
                    choice = chunk.choices[0]
                if choice.delta and choice.delta.content is not None:
                    content = str(choice.delta.content)
            yield content
        
        completion = await client.chat.completions.create(
            model = model,
            messages = messages_payload,
            temperature=0.6,
            stream = False
        )

        if hasattr(completion, 'usage') and completion.usage:
            usage = completion.usage
            usage_info = {
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens
            }
            # cost (ví dụ cho gpt-4o-mini, bạn có thể thêm dict price riêng cho từng model)
            cost = (
                usage.prompt_tokens * 0.00015 / 1000
                + usage.completion_tokens * 0.00060 / 1000
            )
            usage_info["cost"] = cost
    except Exception as e:
        print(f"Error in get_ai_response_streaming: {e}")
        async def error_stream():
            yield f"Error from AI service: {e}"

        return error_stream(), usage_info

    return stream_generator(), usage_info