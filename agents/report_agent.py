from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary
from services.llm import generate_response



def create_report_prompt(
    topic: str,
    analyses: list[CombineAnalysis],
    verification: VerificationSummary
) -> str:

    analysis_text = ''

    for index, analysis in enumerate(analyses, start=1):
        analysis_text += f"""
ГРУППА РЕЗУЛЬТАТОВ АНАЛИЗА {index}

Релевантность: {analysis.relevance_status}
Краткие выводы: {analysis.summaries}
Основные результаты: {analysis.key_points}

Факты:
"""

        for fact in analysis.facts:
            analysis_text += f"""
- Утверждение: {fact.statement}
  Доказательство: {fact.evidence}
  Источник: {fact.source_url}
  Контекст: {fact.event_context}
"""

        analysis_text += "\nЧисловые данные:\n"

        for number in analysis.numbers:
            analysis_text += f"""
- Значение: {number.value}
  Описание: {number.description}
  Доказательство: {number.evidence}
  Источник: {number.source_url}
"""

        analysis_text += f"\nИсточники: {analysis.source_urls}\n"

    verification_text = ''

    if not verification.results:
        verification_text = (
            'Результаты проверки достоверности фактов отсутствуют.'
        )

    for result in verification.results:
        verification_text += f"""
Исходное утверждение: {result.original_statement}
Статус проверки: {result.status}
Объяснение: {result.explanation}

Доказательства:
"""

        for evidence in result.evidence:
            verification_text += f"""
- Проверяемая часть: {evidence.statement}
  Цитата: {evidence.evidence}
  Источник: {evidence.source_url}
  Поддерживает утверждение: {evidence.supports_claim}
"""

        verification_text += f"""
Подтверждающие источники: {result.supporting_sources}
Противоречащие источники: {result.contradicting_sources}
"""

    return f"""
Ты — Report Agent исследовательской системы.

Подготовь аналитический отчёт по теме: {topic}.

ДАННЫЕ АНАЛИЗА:
{analysis_text}

ДАННЫЕ ПРОВЕРКИ:
{verification_text}

СТРУКТУРА ОТЧЁТА:

# 1. Введение
# 2. Основные результаты исследования
# 3. Анализ по каждому направлению
# 4. Проверка достоверности фактов
# 5. Ограничения исследования
# 6. Источники
# 7. Заключение

ТРЕБОВАНИЯ К ОТЧЁТУ:

1. Используй только предоставленные данные. Не придумывай факты,
   доказательства, результаты проверки и источники.
   Не используй формулировки «подтверждается данными»,
   «доказано исследованием» и аналогичные, если соответствующие
   результаты проверки отсутствуют.
2. Статус relevant характеризует только тематическую релевантность
   информации и не подтверждает достоверность фактов.
3. В разделе 4 используй исключительно ДАННЫЕ ПРОВЕРКИ.
   Не выводи достоверность фактов из результатов анализа.
4. Сохраняй исходные статусы проверки:
   - unverified — факт не подтверждён;
   - contradicted — обнаружено противоречие.
   Не изменяй и не переосмысливай эти статусы.
5. Если результаты проверки отсутствуют, прямо укажи:
   «Результаты проверки достоверности фактов отсутствуют».
   Не утверждай, что факты прошли проверку.
6. Если информации для какого-либо раздела недостаточно,
   укажи это.
7. В разделе ограничений указывай только ограничения,
   непосредственно следующие из переданных данных:
   - количество обработанных результатов анализа;
   - количество источников;
   - количество проверенных фактов;
   - наличие непроверенных или противоречащих утверждений.
   Не утверждай, что внешние источники не использовались,
   если URL источников присутствуют в данных.
   Не называй отсутствие числовых данных недостатком,
   если числовые значения не требуются для раскрытия темы.
8. В разделе 3 отдельно опиши каждый переданный результат анализа.
   Не называй группы результатов отдельными направлениями
   исследования, если соответствующие вопросы не переданы.
   Не создавай отсутствующие направления самостоятельно.
   Если результатов анализа несколько, не объединяй их без необходимости.
9. В разделе источников перечисли только предоставленные URL.
10. Пиши научным, последовательным и понятным языком.
   Избегай повторов.
11. Не делай выводов, которые нельзя обосновать
    предоставленными данными. Не превращай общие знания модели
    в результаты проведённого исследования.
12. Используй Markdown. Объём отчёта — примерно 500–700 слов.

ВЕРНИ ТОЛЬКО ГОТОВЫЙ ОТЧЁТ:
- Начни непосредственно с # 1. Введение.
- Последовательно напиши все семь разделов.
- Не добавляй вступлений перед отчётом и комментариев после заключения.
- Не показывай ход рассуждений.
"""

def run_report_agent(
    topic: str,
    analyses: list[CombineAnalysis],
    verification: VerificationSummary
) -> str:
    prompt = create_report_prompt(
        topic,
        analyses,
        verification
    )

    report = generate_response(prompt, json_mode = False, num_predict = 2500)
    return report
