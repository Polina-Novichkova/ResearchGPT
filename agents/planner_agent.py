from pydantic import BaseModel, Field, field_validator
from services.llm import generate_response

class ResearchPlan(BaseModel):
    topic: str = Field(min_length=1)
    subquestions: list[str] = Field(
        min_length=3,
        max_length=5
    )

    @field_validator('topic')
    @classmethod
    def validate_topic(cls, topic):
        topic = topic.strip()

        if not topic:
            raise ValueError('Тема исследования не может быть пустой')

        return topic

    @field_validator('subquestions')
    @classmethod
    def validate_subquestions(cls, questions):
        clean_questions = []
        unique_questions = set()

        for question in questions:
            clean_question = question.strip()

            if not clean_question:
                raise ValueError('Вопрос не может быть пустым')

            normalized_question = clean_question.lower()

            if normalized_question in unique_questions:
                raise ValueError('Вопросы не могут повторяться')

            unique_questions.add(normalized_question)
            clean_questions.append(clean_question)

        return clean_questions

def create_planner_prompt(topic: str) -> str:
    return f"""
    Ты - Planner Agent исследовательской системы

    Твоя задача - составить план исследования по заданной теме

    Тема исследования:
    {topic}

    ТРЕБОВАНИЯ К ПЛАНУ:

    1. Создай от 3 до 5 исследовательских вопросов.
    2. Каждый вопрос должен раскрывать отдельный аспект темы.
    3. Вопросы должны охватывать тему с разных сторон.
    4. Вопросы должны быть конкретными и подходить для самостоятельного
       поиска информации в Интернете.
    5. Не повторяй исходную тему другими словами.
    6. Не создавай вопросы, посвящённые только определению основного понятия.
    7. Избегай смысловых повторов и пересечения вопросов.
    8. Не включай вопросы, на которые нельзя ответить с помощью доступных
       интернет-источников.
    9. Формулируй вопросы ясно и однозначно.

    Перед формированием ответа проверь, что:
    - Каждый вопрос раскрывает отдельный аспект темы;
    - Все вопросы вместе охватывают основные направления исследования;
    - Нет повторяющихся вопросов;
    - Количество вопросов находится в диапазоне от 3 до 5

    ВЕРНИ РЕЗУЛЬТАТ СТРОГО В ФОРМАТЕ JSON:

    {{
        "topic": "Исходная тема исследования",
        "subquestions": [
            "Первый исследовательский вопрос",
            "Второй исследовательский вопрос",
            "Третий исследовательский вопрос"
        ]
    }}

    Верни только JSON без Markdown-разметки и дополнительных пояснений
    """

def generate_research_plan(topic: str) -> ResearchPlan:
    prompt = create_planner_prompt(topic)
    response = generate_response(prompt)
    print("Ответ Planner:")
    print(response)
    return ResearchPlan.model_validate_json(response)

def create_research_plan(topic: str) -> ResearchPlan:
    return generate_research_plan(topic)
