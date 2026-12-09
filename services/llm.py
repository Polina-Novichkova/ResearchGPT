import ollama
import time
from core.config import OLLAMA_MODEL, OLLAMA_BASE_URL


def get_llm_client():
    return ollama.Client(
        host=OLLAMA_BASE_URL
    )


def get_model_name() -> str:
    return OLLAMA_MODEL


def generate_response(prompt: str, json_mode: bool = True, num_predict: int = 1200) -> str:
    client = get_llm_client()

    print("Отправляем запрос в Ollama...")

    start_time = time.perf_counter()

    params = {
        "model": get_model_name(),
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "think": False,
        "options": {
            "num_predict": num_predict,
            "repeat_penalty": 1.1,
            "repeat_last_n": 128
        }
    }

    if json_mode:
        params["format"] = "json"

    response = client.chat(**params)

    duration = time.perf_counter() - start_time

    message = response["message"]
    content = message.get("content", "")
    thinking = message.get("thinking") or ""

    print(f"Общее время: {duration:.2f} сек.")
    print("Длина основного ответа:", len(content))
    print("Длина thinking:", len(thinking))
    print("Завершение:", response.get("done_reason"))

    # Диагностика производительности
    prompt_tokens = response.get("prompt_eval_count", 0)
    generated_tokens = response.get("eval_count", 0)

    prompt_duration = response.get("prompt_eval_duration", 0) / 1e9
    generation_duration = response.get("eval_duration", 0) / 1e9
    load_duration = response.get("load_duration", 0) / 1e9

    print("\n--- Производительность модели ---")
    print(f"Токенов во входном запросе: {prompt_tokens}")
    print(f"Токенов в ответе: {generated_tokens}")
    print(f"Обработка запроса: {prompt_duration:.2f} сек.")
    print(f"Генерация ответа: {generation_duration:.2f} сек.")
    print(f"Загрузка модели: {load_duration:.2f} сек.")

    if generation_duration > 0:
        speed = generated_tokens / generation_duration
        print(f"Скорость генерации: {speed:.2f} токенов/сек.")

    return content