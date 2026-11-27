from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary
from services.llm import generate_response
def create_report_prompt(topic: str, analyses: list[CombineAnalysis], verification: VerificationSummary) -> str:
    return f"""
    Ты — эксперт по подготовке аналитических исследовательских отчётов

    Тема исследования:
    {topic}

    Результаты анализа:
    {analyses}

    Результаты проверки фактов:
    {verification}

    Подготовь структурированный отчёт в формате Markdown

    Структура отчёта:
    1. Введение
    2. Основные результаты исследования
    3. Анализ по каждому направлению
    4. Проверка достоверности фактов
    5. Ограничения исследования
    6. Источники
    7. Заключение

    Используй только информацию из предоставленных результатов
    Не придумывай факты и источники
    
    Верни только готовый Markdown-отчёт
    """

def run_report_agent(
    topic: str,
    analyses: list[CombineAnalysis],
    verification: VerificationSummary
) -> str:
    prompt = create_report_prompt(topic, analyses, verification)
    report = generate_response(prompt)
    return report