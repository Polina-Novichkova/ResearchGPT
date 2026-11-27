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
    Ты - эксперт по оценке полноты научного исследования
    
    Подвопросы исследования: {subquestions}
    
    Результат анализа: {analyses}
    
    Резкльтаты проверки фактов: {verification}
    
    Оцени каждый подвопрос отдельно.

    Критерии оценки:
    1. Есть ли источники и факты по подвопросу?
    2. Достаточно ли информации для аналитического вывода?
    3. Подтверждаются ли ключевые утверждения?
    4. Есть ли существенные противоречия?
    5. Какие сведения ещё необходимо найти?

    Если информации достаточно:
    - status = "sufficient"
    - missing_information = []
    - additional_queries = []

    Если информации недостаточно:
    - status = "insufficient"
    - укажи недостающую информацию
    - сформируй дополнительные поисковые запросы

    is_complete должен быть True только тогда,
    когда все подвопросы имеют статус "sufficient"

    Верни результат в соответствии со структурой ResearchEvaluation
    Верни только корректный JSON без Markdown-разметки и дополнительных пояснений.
    """

def evaluate_research(
    subquestions: list[str],
    analyses: list[CombineAnalysis],
    verification: VerificationSummary
) -> ResearchEvaluation:
    prompt = create_evaluation_prompt(subquestions, analyses, verification)
    response = generate_response(prompt)
    data = json.loads(response)
    evaluation = ResearchEvaluation.model_validate(data)
    return evaluation