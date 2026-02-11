import json
from typing import Any, Dict, List

from openai import OpenAI
from app.config import OPENAI_API_KEY

DEFAULT_TEXT_MODEL = "gpt-4o-mini"


def _client() -> OpenAI:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is missing in .env")
    return OpenAI(api_key=OPENAI_API_KEY)


def chat_json(
    messages: List[Dict[str, str]],
    model: str = DEFAULT_TEXT_MODEL,
    temperature: float = 0.9,
    max_tokens: int = 700,
) -> Dict[str, Any]:
    """
    Text generation ONLY.
    Uses OpenAI (GPT).
    Returns parsed JSON.
    """
    client = _client()

    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=temperature,
        max_tokens=max_tokens,
    )

    content = resp.choices[0].message.content
    return json.loads(content)
