from pydantic import BaseModel, Field
from typing import Literal
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary
from services.llm import generate_response
import json

class SubquestionEvaluation(BaseModel):
    subquestion: str
    status: Literal['sufficient', 'insufficient']
    explanation: str
    missing_information: list[str] = Field(default_factory = list)
    additional_queries: list[str] = Field(default_factory = list)

class ResearchEvaluation(BaseModel):
    evaluations: list[SubquestionEvaluation]
    is_complete: bool


def create_evaluation_prompt(
    subquestions: list[str],
    analyses: list[CombineAnalysis],
    verification: VerificationSummary
) -> str:
    return f"""
Ты — эксперт по оценке полноты научного исследования.

Подвопросы исследования:
{subquestions}

Результаты анализа:
{analyses}

Результаты проверки фактов:
{verification}

Оцени каждый подвопрос отдельно.

Критерии оценки:
1. Есть ли источники и факты по подвопросу?
2. Достаточно ли информации для аналитического вывода?
3. Подтверждаются ли ключевые утверждения?
4. Есть ли существенные противоречия?
5. Какие сведения ещё необходимо найти?

Для каждого подвопроса:
- subquestion — точная формулировка подвопроса;
- status — только "sufficient" или "insufficient";
- explanation — объяснение оценки;
- missing_information — список недостающих сведений;
- additional_queries — список дополнительных поисковых запросов.

Если информации достаточно:
- status = "sufficient";
- missing_information = [];
- additional_queries = [].

Если информации недостаточно:
- status = "insufficient";
- укажи недостающие сведения;
- сформируй дополнительные поисковые запросы.

is_complete = true только если все подвопросы имеют статус "sufficient".

Верни JSON строго следующей структуры:
{{
    "evaluations": [
        {{
            "subquestion": "Формулировка подвопроса",
            "status": "sufficient",
            "explanation": "Объяснение оценки",
            "missing_information": [],
            "additional_queries": []
        }}
    ],
    "is_complete": true
}}

Обязательно:
- Ключ верхнего уровня называется evaluations, а не subquestions.
- Для каждого элемента evaluations обязательны все пять полей.
- Количество элементов evaluations должно совпадать с количеством исходных подвопросов.
- Не добавляй никаких других ключей.
- Верни только JSON без Markdown и пояснений.
"""


def evaluate_research(
    subquestions: list[str],
    analyses: list[CombineAnalysis],
    verification: VerificationSummary
) -> ResearchEvaluation:
    prompt = create_evaluation_prompt(subquestions, analyses, verification)
    response = generate_response(prompt)
    data = json.loads(response)
    print("\n--- ОТВЕТ SELF-CORRECTION AGENT ---")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    if isinstance(data.get('ResearchEvaluation'), dict):
        data = data['ResearchEvaluation']

    evaluation = ResearchEvaluation.model_validate(data)
    if len(evaluation.evaluations) != len(subquestions):
        raise ValueError(
            'Количество оценок не совпадает с количеством подвопросов'
        )

    if [item.subquestion for item in evaluation.evaluations] != subquestions:
        raise ValueError(
            'Формулировки оценок не совпадают с исходными подвопросами'
        )

    expected_is_complete = all(
        item.status == 'sufficient'
        for item in evaluation.evaluations
    )

    if evaluation.is_complete != expected_is_complete:
        raise ValueError(
            'is_complete не соответствует статусам оценок'
    )

    for item in evaluation.evaluations:
        if item.status == 'insufficient':
            if not item.missing_information or not item.additional_queries:
                raise ValueError(
                    'Для недостаточного подвопроса необходимо указать '
                    'недостающую информацию и дополнительные запросы'
                )
    return evaluation
