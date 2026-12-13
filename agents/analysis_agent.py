from pydantic import BaseModel, Field
from typing import Literal
from services.llm import generate_response

MAX_DOCUMENT_CHARS = 2500
MAX_DOCUMENTS = 5

class Fact(BaseModel):
    statement: str = Field(min_length = 1)
    evidence: str = Field(min_length = 1)
    source_url: str = ''
    event_context: str = ''

class FactGroup(BaseModel):
    statement: str = Field(min_length = 1)
    facts: list[Fact]
    source_urls: list[str]
    event_context: str = ''

class NumericData(BaseModel):
    value: str = Field(min_length = 1)
    description: str = Field(min_length = 1)
    evidence: str = Field(min_length = 1)
    source_url: str = ''

class Relevance(BaseModel):
    status: Literal[
        'relevant',
        'partially_relevant',
        'not_relevant'
    ]
    explanation: str

class AnalysisResult(BaseModel):
    title: str
    summary: str
    key_points: list[str]
    facts: list[Fact]
    numbers: list[NumericData]
    relevance: Relevance
    source_url: str = ""
class MultiDocumentAnalysis(BaseModel):
    analyses: list[AnalysisResult]

class CombineAnalysis(BaseModel):
    summaries: list[str]
    key_points: list[str]
    facts: list[Fact]
    numbers: list[NumericData]
    processed_urls: list[str] = Field(default_factory=list)
    source_urls: list[str]
    relevance_status: Literal[
        'relevant',
        'partially_relevant',
        'not_relevant',
        'analysis_failed',
        'no_sources'
    ] = 'not_relevant'
    fact_groups: list[FactGroup] = Field(default_factory = list)

def create_analysis_prompt(documents: list[dict], subquestions: list[str]) -> str:
    questions_text = "\n".join(
        f"- {question}" for question in subquestions
    )
    documents_text = ""
    for index, document in enumerate(documents, start = 1):
        content = document.get('content', '')[:MAX_DOCUMENT_CHARS]
        documents_text += f"""
ДОКУМЕНТ {index}
Заголовок: {document.get('title', '')}
URL: {document.get('url', '')}

ТЕКСТ СТАТЬИ:
{content}
"""
    return f"""
Ты - Analysis Agent аналитической системы ResearchGPT

ВОПРОС ИССЛЕДОВАНИЯ:
{questions_text}

Проанализируй каждый документ отдельно
{documents_text}

Для каждого документа сформируй отдельный результат

Ограничения на объём ответа:
- summary: не более 2 предложений;
- key_points: не более 3 пунктов;
- facts: не более 3 фактов;
- numbers: не более 2 числовых значений;
- explanation: не более 1 предложения

Не объединяй факты из разных документов
Используй только информацию из соответствующей статьи
Не придумывай факты, числа и цитаты

Для каждого факта укажи:
- statement - краткая формулировка факта;
- evidence - точная цитата из документа;
- source_url - URL документа;
- event_context - контекст события, к которому относится факт.

Для каждого числового значения укажи:
- value - значение;
- description - что оно обозначает;
- evidence - точная цитата из документа;
- source_url - URL документа.

Если документ не относится к исследовательскому вопросу,
укажи relevance.status = "not_relevant"

Верни только корректный JSON следующей структуры:

{{
    "analyses": [
        {{
            "title": "Заголовок документа",
            "summary": "Краткое содержание",
            "key_points": [],
            "facts": [
                {{
                    "statement": "Формулировка факта",
                    "evidence": "Точная цитата",
                    "source_url": "URL документа",
                    "event_context": "Контекст события"
                }}
            ],
            "numbers": [
                {{
                    "value": "Значение",
                    "description": "Описание",
                    "evidence": "Точная цитата",
                    "source_url": "URL документа"
                }}
            ],
            "relevance": {{
                "status": "relevant",
                "explanation": "Объяснение релевантности"
            }},
            "source_url": "URL документа"
        }}
    ]
}}

В массиве analyses должен быть отдельный результат для каждого документа
Не добавляй Markdown-разметку и пояснения за пределами JSON
"""

def remove_dupl(items, fields: tuple[str, ...]):
    unique_items = []
    seen = set()

    for item in items:
        norm = tuple(
            " ".join(
                str(getattr(item, field) or "").lower().split()
            )
            for field in fields
        )

        if norm not in seen:
            seen.add(norm)
            unique_items.append(item)

    return unique_items

def validate_evidence(items, source_text: str):
    valid_items = []

    normalized_text = " ".join(source_text.lower().split())

    for item in items:
        normalized_evidence = " ".join(item.evidence.lower().split())

        if normalized_evidence and normalized_evidence in normalized_text:
            valid_items.append(item)

    return valid_items


def analyze_documents(
    documents: list[dict],
    subquestions: list[str]
) -> list[AnalysisResult]:

    results = []

    for document in documents:
        try:
            prompt = create_analysis_prompt([document], subquestions)

            print("Размер промпта:", len(prompt), "символов")

            response = generate_response(prompt)

            parsed = MultiDocumentAnalysis.model_validate_json(response)

            if not parsed.analyses:
                print("Модель не вернула результат для документа")
                continue

            result = parsed.analyses[0]

            source_url = document.get('url', '')
            result.source_url = source_url

            for fact in result.facts:
                fact.source_url = source_url
                fact.event_context = " ".join(fact.event_context.split())

            for number in result.numbers:
                number.source_url = source_url

            source_text = document.get('content', '')[:MAX_DOCUMENT_CHARS]

            result.facts = validate_evidence(result.facts, source_text)
            result.numbers = validate_evidence(result.numbers, source_text)

            result.facts = remove_dupl(
                result.facts,
                ('statement', 'source_url', 'event_context')
            )

            result.numbers = remove_dupl(
                result.numbers,
                ('value', 'description', 'source_url')
            )

            results.append(result)

        except Exception as error:
            print(
                f"Ошибка анализа документа "
                f"{document.get('url', '')}: {error}"
            )
            continue

    return results

def run_analysis_agent(documents: list[dict], subquestions: list[str]) -> CombineAnalysis:
    summaries = []
    key_points = []
    facts = []
    numbers = []
    source_urls = []
    relevance_statuses = []

    if not documents:
        results = []
    else:
        try:
            results = analyze_documents(
                documents[:MAX_DOCUMENTS],
                subquestions
            )
        except Exception as error:
            print(f"Ошибка анализа документов: {error}")
            results = []

    processed_urls = [
        result.source_url
        for result in results
        if result.source_url
    ]

    for result in results:
        relevance_statuses.append(result.relevance.status)

        if result.relevance.status == 'not_relevant':
            continue

        if result.summary:
            summaries.append(result.summary)

        key_points.extend(result.key_points)
        facts.extend(result.facts)
        numbers.extend(result.numbers)

        if result.source_url and result.source_url not in source_urls:
            source_urls.append(result.source_url)

    facts = remove_dupl(facts, ('statement', 'source_url', 'event_context'))
    numbers = remove_dupl(numbers, ('value', 'description', 'source_url'))

    unique_key_points = []
    seen_key_points = set()

    for point in key_points:
        normalized_point = " ".join(point.lower().split())

        if normalized_point not in seen_key_points:
            seen_key_points.add(normalized_point)
            unique_key_points.append(point)

    key_points = unique_key_points

    if not documents:
        overall_relevance = 'no_sources'

    elif not relevance_statuses:
        overall_relevance = 'analysis_failed'

    elif 'relevant' in relevance_statuses:
        overall_relevance = 'relevant'

    elif 'partially_relevant' in relevance_statuses:
        overall_relevance = 'partially_relevant'

    else:
        overall_relevance = 'not_relevant'

    from services.embedding_service import create_fact_groups

    fact_groups = create_fact_groups(facts)

    return CombineAnalysis(
        summaries = summaries,
        key_points = key_points,
        facts = facts,
        numbers = numbers,
        source_urls = source_urls,
        processed_urls=processed_urls,
        relevance_status=overall_relevance,
        fact_groups = fact_groups
    )
