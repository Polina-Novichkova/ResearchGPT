import pytest
from pydantic import ValidationError

from agents.planner_agent import ResearchPlan


def test_research_plan_accepts_valid_data():
    plan = ResearchPlan(
        topic='Искусственный интеллект',
        subquestions=[
            'Как развивается искусственный интеллект?',
            'Где применяется искусственный интеллект?',
            'Какие риски связаны с искусственным интеллектом?'
        ]
    )

    assert plan.topic == 'Искусственный интеллект'
    assert len(plan.subquestions) == 3


def test_research_plan_strips_topic_and_questions():
    plan = ResearchPlan(
        topic='  Искусственный интеллект  ',
        subquestions=[
            '  Как развивается искусственный интеллект?  ',
            ' Где применяется искусственный интеллект? ',
            ' Какие риски существуют? '
        ]
    )

    assert plan.topic == 'Искусственный интеллект'
    assert plan.subquestions[0] == 'Как развивается искусственный интеллект?'


@pytest.mark.parametrize('topic', ['', '   '])
def test_research_plan_rejects_empty_topic(topic):
    with pytest.raises(ValidationError):
        ResearchPlan(
            topic=topic,
            subquestions=['Вопрос 1', 'Вопрос 2', 'Вопрос 3']
        )


@pytest.mark.parametrize('questions', [
    ['Вопрос 1', 'Вопрос 2'],
    ['Вопрос 1', 'Вопрос 2', 'Вопрос 3', 'Вопрос 4', 'Вопрос 5', 'Вопрос 6']
])
def test_research_plan_rejects_invalid_question_count(questions):
    with pytest.raises(ValidationError):
        ResearchPlan(
            topic='Тестовая тема',
            subquestions=questions
        )


def test_research_plan_rejects_empty_question():
    with pytest.raises(ValidationError):
        ResearchPlan(
            topic='Тестовая тема',
            subquestions=['Вопрос 1', '   ', 'Вопрос 3']
        )


def test_research_plan_rejects_duplicate_questions():
    with pytest.raises(ValidationError):
        ResearchPlan(
            topic='Тестовая тема',
            subquestions=[
                'Как развивается ИИ?',
                'Где применяется ИИ?',
                ' как развивается ии? '
            ]
        )

from agents.planner_agent import create_planner_prompt


def test_create_planner_prompt_contains_topic():
    topic = 'Искусственный интеллект в образовании'

    prompt = create_planner_prompt(topic)

    assert topic in prompt


def test_create_planner_prompt_contains_requirements():
    prompt = create_planner_prompt('Тестовая тема')

    assert 'от 3 до 5' in prompt
    assert 'JSON' in prompt
    assert 'Не повторяй' in prompt
    assert 'Верни только JSON' in prompt

import agents.planner_agent as planner_agent


def test_generate_research_plan(monkeypatch):
    response = '''
    {
        "topic": "Искусственный интеллект",
        "subquestions": [
            "Как развивается искусственный интеллект?",
            "Где применяется искусственный интеллект?",
            "Какие риски связаны с искусственным интеллектом?"
        ]
    }
    '''

    monkeypatch.setattr(
        planner_agent,
        'generate_response',
        lambda prompt: response
    )

    plan = planner_agent.generate_research_plan('Искусственный интеллект')

    assert isinstance(plan, ResearchPlan)
    assert plan.topic == 'Искусственный интеллект'
    assert len(plan.subquestions) == 3


def test_generate_research_plan_rejects_invalid_json(monkeypatch):
    monkeypatch.setattr(
        planner_agent,
        'generate_response',
        lambda prompt: 'invalid json'
    )

    with pytest.raises(ValidationError):
        planner_agent.generate_research_plan('Тестовая тема')