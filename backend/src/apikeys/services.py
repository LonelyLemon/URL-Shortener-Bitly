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


def estimate_usage(messages_payload, full_output, model, pricing):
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


async def get_ai_response_streaming_with_usage(
    chat_history: List[Dict[str, str]],
    model: str = "gpt-4o-mini"
) -> Tuple[AsyncGenerator[str, None], dict]:

    PRICING_API = {
        "gpt-4o-mini": {"prompt": 0.2 / 1_000_000, "completion": 0.80 / 1_000_000},
    }

    messages_payload = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in chat_history
    ]

    if not messages_payload or messages_payload[0].get("role") != "system":
        messages_payload.insert(0, {
            "role": "system",
            "content": (
                "You are a helpful assistant."
            ),
        })
    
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
                input=messages_payload,
                temperature=0.6,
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
                            price = PRICING_API.get(model, PRICING_API["gpt-4o-mini"])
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
                pt, ct, tt, c = estimate_usage(messages_payload, full_output, model, PRICING_API)
                usage_info.update({
                    "prompt_tokens": pt,
                    "completion_tokens": ct,
                    "total_tokens": tt,
                    "cost": c
                })
                
    return generator(), usage_info
