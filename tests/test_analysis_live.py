from agents.analysis_agent import run_analysis_agent

documents = [
    {
        "title": "Почему трава зелёная",
        "url": "https://example.com/grass",
        "content": """
        Хлорофилл — зелёный пигмент, содержащийся в хлоропластах
        растений. Он поглощает преимущественно красный и синий
        свет, отражая и пропуская большую часть зелёного света.
        Благодаря этому листья растений выглядят зелёными.
        """
    },
    {
        "title": "Фотосинтез растений",
        "url": "https://example.com/photosynthesis",
        "content": """
        Хлорофилл играет важную роль в фотосинтезе.
        Он поглощает световую энергию, которая используется
        растением для преобразования углекислого газа и воды
        в органические вещества.
        """
    }
]

subquestions = [
    "Какую роль играет хлорофилл в окраске растений?",
    "Почему листья отражают зелёный свет?",
    "Как хлорофилл участвует в фотосинтезе?"
]

result = run_analysis_agent(documents, subquestions)

print("\n--- РЕЗУЛЬТАТ АНАЛИЗА ---")
print("Релевантность:", result.relevance_status)
print("Количество кратких выводов:", len(result.summaries))
print("Количество ключевых пунктов:", len(result.key_points))
print("Количество фактов:", len(result.facts))
print("Количество числовых данных:", len(result.numbers))
print("Источники:", result.source_urls)