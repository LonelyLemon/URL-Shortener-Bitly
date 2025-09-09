from openai import AsyncOpenAI
from typing import AsyncGenerator, Dict, List

from src.core.config import settings
import asyncio

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def get_ai_response_streaming(
    chat_history: List[Dict[str, str]],
    model: str = "gpt-4o-mini"
) -> AsyncGenerator[str, None]:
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
        async for chunk in stream:
            content = ""
            if chunk.choices and len(chunk.choices) > 0:
                choice = chunk.choices[0]
                if choice.delta and choice.delta.content is not None:
                    content = str(choice.delta.content)
            yield content
    except Exception as e:
        print(f"Error in get_ai_response_streaming: {e}")
        yield f"Error from AI service: {e}"