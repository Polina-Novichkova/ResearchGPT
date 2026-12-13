
import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from agents import self_correction_agent


def test_create_evaluation_prompt_contains_research_data():
    subquestions = ['Влияние ИИ на образование']
    analyses = ['Результаты анализа']
    verification = 'Результаты проверки'

    prompt = self_correction_agent.create_evaluation_prompt(
        subquestions,
        analyses,
        verification
    )

    assert 'Влияние ИИ на образование' in prompt
    assert 'Результаты анализа' in prompt
    assert 'Результаты проверки' in prompt
    assert 'additional_queries' in prompt
    assert 'is_complete' in prompt


def test_evaluate_research_returns_research_evaluation(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Влияние ИИ на образование',
                'status': 'sufficient',
                'explanation': 'Информации достаточно',
                'missing_information': [],
                'additional_queries': []
            }
        ],
        'is_complete': True
    }

    captured = {}

    def fake_generate_response(prompt):
        captured['prompt'] = prompt
        return json.dumps(response, ensure_ascii=False)

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        fake_generate_response
    )

    result = self_correction_agent.evaluate_research(
        ['Влияние ИИ на образование'],
        [],
        SimpleNamespace(results=[])
    )

    assert isinstance(result, self_correction_agent.ResearchEvaluation)
    assert result.is_complete is True
    assert len(result.evaluations) == 1
    assert result.evaluations[0].status == 'sufficient'
    assert 'Влияние ИИ на образование' in captured['prompt']

def test_evaluate_research_handles_wrapped_response(monkeypatch):
    response = {
        'ResearchEvaluation': {
            'evaluations': [
                {
                    'subquestion': 'Подвопрос',
                    'status': 'sufficient',
                    'explanation': 'Информации достаточно',
                    'missing_information': [],
                    'additional_queries': []
                }
            ],
            'is_complete': True
        }
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response)
    )

    result = self_correction_agent.evaluate_research(
        ['Подвопрос'],
        [],
        SimpleNamespace(results=[])
    )

    assert isinstance(result, self_correction_agent.ResearchEvaluation)
    assert result.is_complete is True
    assert len(result.evaluations) == 1

def test_evaluate_research_handles_insufficient_information(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Риски использования ИИ',
                'status': 'insufficient',
                'explanation': 'Недостаточно данных',
                'missing_information': ['Долгосрочные последствия'],
                'additional_queries': ['Долгосрочные риски ИИ']
            }
        ],
        'is_complete': False
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response, ensure_ascii=False)
    )

    result = self_correction_agent.evaluate_research(
        ['Риски использования ИИ'],
        [],
        SimpleNamespace(results=[])
    )

    evaluation = result.evaluations[0]

    assert result.is_complete is False
    assert evaluation.status == 'insufficient'
    assert evaluation.missing_information == ['Долгосрочные последствия']
    assert evaluation.additional_queries == ['Долгосрочные риски ИИ']


def test_evaluate_research_raises_error_for_invalid_json(monkeypatch):
    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: 'invalid json'
    )

    with pytest.raises(json.JSONDecodeError):
        self_correction_agent.evaluate_research(
            ['Подвопрос'],
            [],
            SimpleNamespace(results=[])
        )


def test_evaluate_research_raises_error_for_invalid_structure(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Подвопрос',
                'status': 'unknown',
                'explanation': 'Пояснение'
            }
        ],
        'is_complete': True
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response)
    )

    with pytest.raises(ValidationError):
        self_correction_agent.evaluate_research(
            ['Подвопрос'],
            [],
            SimpleNamespace(results=[])
        )

def test_evaluate_research_rejects_missing_evaluations(monkeypatch):
    response = {
        'evaluations': [],
        'is_complete': False
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response)
    )

    with pytest.raises(ValueError):
        self_correction_agent.evaluate_research(
            ['Первый подвопрос', 'Второй подвопрос'],
            [],
            SimpleNamespace(results=[])
        )

def test_evaluate_research_rejects_changed_subquestion(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Изменённая формулировка',
                'status': 'sufficient',
                'explanation': 'Информации достаточно',
                'missing_information': [],
                'additional_queries': []
            }
        ],
        'is_complete': True
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response, ensure_ascii=False)
    )

    with pytest.raises(ValueError):
        self_correction_agent.evaluate_research(
            ['Исходный подвопрос'],
            [],
            SimpleNamespace(results=[])
        )

def test_evaluate_research_rejects_inconsistent_is_complete(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Первый подвопрос',
                'status': 'insufficient',
                'explanation': 'Недостаточно информации',
                'missing_information': ['Дополнительные данные'],
                'additional_queries': ['Дополнительный поиск']
            }
        ],
        'is_complete': True
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response, ensure_ascii=False)
    )

    with pytest.raises(ValueError):
        self_correction_agent.evaluate_research(
            ['Первый подвопрос'],
            [],
            SimpleNamespace(results=[])
        )

def test_evaluate_research_rejects_extra_evaluations(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Первый подвопрос',
                'status': 'sufficient',
                'explanation': 'Информации достаточно',
                'missing_information': [],
                'additional_queries': []
            },
            {
                'subquestion': 'Второй подвопрос',
                'status': 'sufficient',
                'explanation': 'Информации достаточно',
                'missing_information': [],
                'additional_queries': []
            }
        ],
        'is_complete': True
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response, ensure_ascii=False)
    )

    with pytest.raises(ValueError):
        self_correction_agent.evaluate_research(
            ['Первый подвопрос'],
            [],
            SimpleNamespace(results=[])
        )

def test_evaluate_research_rejects_insufficient_without_queries(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Первый подвопрос',
                'status': 'insufficient',
                'explanation': 'Информации недостаточно',
                'missing_information': [],
                'additional_queries': []
            }
        ],
        'is_complete': False
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response, ensure_ascii=False)
    )

    with pytest.raises(ValueError):
        self_correction_agent.evaluate_research(
            ['Первый подвопрос'],
            [],
            SimpleNamespace(results=[])
        )

def test_evaluate_research_rejects_false_is_complete(monkeypatch):
    response = {
        'evaluations': [
            {
                'subquestion': 'Первый подвопрос',
                'status': 'sufficient',
                'explanation': 'Информации достаточно',
                'missing_information': [],
                'additional_queries': []
            }
        ],
        'is_complete': False
    }

    monkeypatch.setattr(
        self_correction_agent,
        'generate_response',
        lambda prompt: json.dumps(response, ensure_ascii=False)
    )

    with pytest.raises(ValueError):
        self_correction_agent.evaluate_research(
            ['Первый подвопрос'],
            [],
            SimpleNamespace(results=[])
        )