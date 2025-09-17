from openai import AsyncOpenAI
from typing import AsyncGenerator, Dict, List, Tuple
from src.core.config import settings
import tiktoken

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

# giá model (USD / 1M tokens)
PRICING_API = {
    "gpt-4o-mini": {"prompt": 0.2 / 1_000_000, "completion": 0.80 / 1_000_000},
    # "gpt-4o": {"prompt": 6.00 / 1_000_000, "completion": 18.00 / 1_000_000},
}

def count_tokens(messages: List[Dict[str, str]], model: str) -> int:
    """Đếm token bằng tiktoken"""
    try:
        enc = tiktoken.encoding_for_model(model)
    except Exception:
        enc = tiktoken.get_encoding("cl100k_base")

    total_tokens = 0
    for msg in messages:
        total_tokens += len(enc.encode(msg["content"]))
    return total_tokens

async def get_ai_response_streaming_with_usage(
    chat_history: List[Dict[str, str]],
    model: str = "gpt-4o-mini"
) -> Tuple[AsyncGenerator[str, None], dict]:

    messages_payload = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in chat_history
    ]

    try:
        stream = await client.chat.completions.create(
            model=model,
            messages=messages_payload,
            temperature=0.6,
            stream=True
        )

        usage_info = {
            "prompt_tokens": count_tokens(messages_payload, model),
            "completion_tokens": 0,
            "total_tokens": 0,
            "cost": 0.0
        }

        async def generator():
            nonlocal usage_info
            full_output = ""

            async for chunk in stream:
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if delta and delta.content:
                        text = delta.content
                        full_output += text
                        yield text

            # Sau khi stream xong -> đếm completion tokens
            usage_info["completion_tokens"] = count_tokens([{"role": "assistant", "content": full_output}], model)
            usage_info["total_tokens"] = usage_info["prompt_tokens"] + usage_info["completion_tokens"]

            price = PRICING_API.get(model, PRICING_API["gpt-4o-mini"])
            usage_info["cost"] = (
                usage_info["prompt_tokens"] * price["prompt"]
                + usage_info["completion_tokens"] * price["completion"]
            )

        return generator(), usage_info

    except Exception as e:
        print(f"Error in get_ai_response_streaming_with_usage: {e}")
        async def error_gen():
            yield f"Error from AI service: {e}"
        return error_gen(), {}
