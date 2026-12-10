
import time
from openai import OpenAI

from core.config import (
    OLLAMA_MODEL,
    OLLAMA_BASE_URL,
    USE_HEADROOM,
    HEADROOM_BASE_URL
)


def get_llm_client():
    base_url = (
        HEADROOM_BASE_URL
        if USE_HEADROOM
        else f"{OLLAMA_BASE_URL.rstrip('/')}/v1"
    )

    return OpenAI(
        base_url=base_url,
        api_key="ollama"
    )


def get_model_name() -> str:
    return OLLAMA_MODEL


def generate_response(prompt: str, json_mode: bool = True, num_predict: int = 1200) -> str:
    client = get_llm_client()

    print("Отправляем запрос в Ollama через Headroom..." if USE_HEADROOM else "Отправляем запрос в Ollama...")

    start_time = time.perf_counter()

    params = {
        "model": get_model_name(),
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": num_predict,
        "extra_body": {
            "think": False,
            "options": {
                "repeat_penalty": 1.1,
                "repeat_last_n": 128
            }
        }
    }

    if json_mode:
        params["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**params)

    duration = time.perf_counter() - start_time

    message = response.choices[0].message
    content = message.content or ""

    print(f"Общее время: {duration:.2f} сек.")
    print("Длина основного ответа:", len(content))
    print("Завершение:", response.choices[0].finish_reason)

    usage = response.usage

    prompt_tokens = usage.prompt_tokens if usage else 0
    generated_tokens = usage.completion_tokens if usage else 0

    print("\n--- Производительность модели ---")
    print(f"Токенов во входном запросе: {prompt_tokens}")
    print(f"Токенов в ответе: {generated_tokens}")

    if duration > 0:
        print(f"Средняя скорость с учётом обработки: {generated_tokens / duration:.2f} токенов/сек.")

    return content
