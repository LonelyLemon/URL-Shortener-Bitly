from openai import AsyncOpenAI
from typing import AsyncGenerator, Dict, List, Tuple

from src.core.config import settings
import tiktoken
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

PRICING_WEBAPP = {
    "gpt-4o-mini": {"prompt": 0.15 / 1_000_000, "completion": 0.60 / 1_000_000},
    # "gpt-4o": {"prompt": 5.00 / 1_000_000, "completion": 15.00 / 1_000_000},
}

def count_tokens(messages: List[Dict[str, str]], model: str) -> int:
    try:
        enc = tiktoken.encoding_for_model(model)
    except Exception:
        enc = tiktoken.get_encoding("cl100k_base")
    total_tokens = 0
    for msg in messages:
        total_tokens += len(enc.encode(msg["content"]))
    return total_tokens

async def get_ai_response_streaming(
    chat_history: List[Dict[str, str]],
    model: str = "gpt-4o-mini"
) -> Tuple[AsyncGenerator[str, None], dict]:
    messages_payload = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in chat_history
    ]
    usage_info = {
        "prompt_tokens": count_tokens(messages_payload, model),
        "completion_tokens": 0,
        "total_tokens": 0,
        "cost": 0.0
    }

    stream = await client.chat.completions.create(
        model=model,
        messages=messages_payload,
        temperature=0.6,
        stream=True
    )

    async def generator():
        nonlocal usage_info
        full_output = ""
        async for chunk in stream:
            content = ""
            if chunk.choices and len(chunk.choices) > 0:
                choice = chunk.choices[0]
                if choice.delta and choice.delta.content is not None:
                    content = str(choice.delta.content)
                    full_output += content
                    yield content
        # Đếm completion tokens sau khi stream xong
        usage_info["completion_tokens"] = count_tokens([{"role": "assistant", "content": full_output}], model)
        usage_info["total_tokens"] = usage_info["prompt_tokens"] + usage_info["completion_tokens"]
        price = PRICING_WEBAPP.get(model, PRICING_WEBAPP["gpt-4o-mini"])
        usage_info["cost"] = (
            usage_info["prompt_tokens"] * price["prompt"] +
            usage_info["completion_tokens"] * price["completion"]
        )

    return generator(), usage_info