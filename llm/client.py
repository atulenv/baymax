from typing import List, Dict, Any, Optional
import httpx
import config


def call_llm(messages: List[Dict[str, str]], temperature: float = 0.0) -> str:
    """
    Call an OpenAI-compatible /v1/chat/completions endpoint.

    messages: list of {"role": "system" | "user" | "assistant", "content": "..."}
    Returns: assistant's 'content' string.
    """
    headers: Dict[str, str] = {}
    if config.LLM_API_KEY:
        headers["Authorization"] = f"Bearer {config.LLM_API_KEY}"

    payload: Dict[str, Any] = {
        "model": config.LLM_MODEL,
        "messages": messages,
        "temperature": temperature,
    }

    url = config.LLM_BASE_URL.rstrip("/") + "/v1/chat/completions"

    with httpx.Client(timeout=120) as client:
        resp = client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()

    try:
        content: Optional[str] = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"Unexpected LLM response format: {data!r}") from e

    if not isinstance(content, str):
        raise RuntimeError(f"Assistant content is not a string: {content!r}")

    return content
