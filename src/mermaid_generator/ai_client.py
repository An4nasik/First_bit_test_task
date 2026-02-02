import re
from functools import lru_cache
from typing import Any

import openai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from .config import get_settings
from .exceptions import AIGenerationError
from .logging import get_logger
from .renderer import validate_mermaid

log = get_logger(__name__)


ChatMessage = dict[str, Any]

SYSTEM_PROMPT = """Ты — эксперт по созданию Mermaid-диаграмм.

ПРАВИЛА:
- Отвечай ТОЛЬКО кодом Mermaid, без пояснений
- НЕ оборачивай в markdown-блоки
- Используй названия на языке запроса"""


def _clean_code(text: str) -> str:
    text = text.strip()
    match = re.search(r"```(?:mermaid)?\s*([\s\S]*?)```", text)
    return match.group(1).strip() if match else text


@lru_cache
def _get_client() -> openai.OpenAI:
    settings = get_settings()
    log.debug("creating_openai_client", model=settings.openai_model)
    return openai.OpenAI(
        api_key=settings.openai_api_key.get_secret_value(),
        base_url=settings.openai_base_url,
    )


def clear_client_cache() -> None:
    _get_client.cache_clear()


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(openai.RateLimitError),
    before_sleep=lambda retry_state: get_logger().warning(
        "rate_limit_retry", attempt=retry_state.attempt_number
    ),
)
def _call_ai(messages: list[ChatMessage]) -> str:
    settings = get_settings()
    log.debug("calling_ai", message_count=len(messages))

    try:
        response = _get_client().chat.completions.create(
            model=settings.openai_model,
            messages=messages,
        )
    except openai.APIConnectionError as e:
        log.error("api_connection_error", error=str(e))
        raise AIGenerationError(f"Connection error: {e}") from e
    except openai.RateLimitError:
        raise
    except openai.APIStatusError as e:
        log.error("api_status_error", status_code=e.status_code, message=e.message)
        raise AIGenerationError(f"API error: {e.status_code} - {e.message}") from e

    content = response.choices[0].message.content
    if not content:
        log.error("empty_ai_response")
        raise AIGenerationError("Empty response from AI")

    log.debug("ai_response_received", chars=len(content))
    return content


def generate_mermaid(description: str) -> str:
    log.info("generating_diagram", description=description[:100])
    messages: list[ChatMessage] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": description},
    ]

    error = ""
    for attempt in range(2):
        raw_code = _call_ai(messages)
        code = _clean_code(raw_code)
        is_valid, error = validate_mermaid(code)

        if is_valid:
            log.info("generated_valid_code", attempt=attempt + 1)
            return code

        log.warning("invalid_code_attempt", attempt=attempt + 1, error=error)
        if attempt == 0:
            messages.extend([
                {"role": "assistant", "content": raw_code},
                {"role": "user", "content": f"Код невалидный: {error}. Исправь."},
            ])

    log.error("generation_failed", error=error)
    raise AIGenerationError(f"Failed after retry: {error}")
