import time

from google import genai
from google.genai import types, errors

from core.config import GEMINI_API_KEY, GEMINI_MODEL


def get_llm_client():
    if not GEMINI_API_KEY:
        raise ValueError("Не задан GEMINI_API_KEY в файле .env")

    return genai.Client(api_key=GEMINI_API_KEY)


def get_model_name() -> str:
    return GEMINI_MODEL


def generate_response(
    prompt: str,
    json_mode: bool = True,
    num_predict: int = 1200
) -> str:
    client = get_llm_client()

    print("Отправляем запрос в Gemini...")

    start_time = time.perf_counter()

    config = types.GenerateContentConfig(
        max_output_tokens=num_predict,
        response_mime_type="application/json" if json_mode else "text/plain",
        thinking_config=types.ThinkingConfig(thinking_level="LOW")
    )

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=get_model_name(),
                contents=prompt,
                config=config
            )
            break

        except errors.APIError as error:
            if error.code != 503 or attempt == 2:
                raise

            delay = 2 * (attempt + 1)
            print(
                f"Gemini перегружен. "
                f"Повторная попытка через {delay} сек. "
                f"({attempt + 1}/2)"
            )
            time.sleep(delay)

    duration = time.perf_counter() - start_time
    content = response.text or ""

    print(f"Общее время: {duration:.2f} сек.")
    print("Длина основного ответа:", len(content))

    usage = response.usage_metadata

    prompt_tokens = usage.prompt_token_count if usage else 0
    generated_tokens = (
        (usage.candidates_token_count or 0) if usage else 0
    )

    print("\n--- Производительность модели ---")
    print(f"Токенов во входном запросе: {prompt_tokens}")
    print(f"Токенов в ответе: {generated_tokens}")

    if duration > 0:
        print(
            f"Средняя скорость с учётом обработки: "
            f"{generated_tokens / duration:.2f} токенов/сек."
        )

    return content