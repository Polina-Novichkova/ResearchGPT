from agents.report_agent import create_report_prompt
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary
from agents.analysis_agent import Fact, NumericData
from agents.verification_agent import VerificationResult, VerificationEvidence

def test_create_report_prompt_contains_all_sections():
    prompt = create_report_prompt(
        topic="Почему трава зелёная?",
        analyses=[],
        verification=VerificationSummary()
    )

    assert "# 1. Введение" in prompt
    assert "# 2. Основные результаты исследования" in prompt
    assert "# 3. Анализ по каждому направлению" in prompt
    assert "# 4. Проверка достоверности фактов" in prompt
    assert "# 5. Ограничения исследования" in prompt
    assert "# 6. Источники" in prompt
    assert "# 7. Заключение" in prompt


def test_create_report_prompt_contains_topic():
    prompt = create_report_prompt(
        topic="Почему трава зелёная?",
        analyses=[],
        verification=VerificationSummary()
    )

    assert "Почему трава зелёная?" in prompt


def test_create_report_prompt_contains_analysis_data():
    analysis = CombineAnalysis(
        summaries=["Хлорофилл влияет на цвет травы."],
        key_points=["Трава имеет зелёный цвет."],
        facts=[],
        numbers=[],
        source_urls=[],
        relevance_status="relevant"
    )

    prompt = create_report_prompt(
        topic="Почему трава зелёная?",
        analyses=[analysis],
        verification=VerificationSummary()
    )

    assert "Хлорофилл влияет на цвет травы." in prompt
    assert "Трава имеет зелёный цвет." in prompt
    assert "relevant" in prompt


def test_create_report_prompt_contains_verification_status():
    prompt = create_report_prompt(
        topic="Почему трава зелёная?",
        analyses=[],
        verification=VerificationSummary()
    )

    assert "ДАННЫЕ ПРОВЕРКИ" in prompt

def test_create_report_prompt_contains_facts_and_numbers():
    analysis = CombineAnalysis(
        summaries=['Итоги исследования'],
        key_points=['Основной вывод'],
        facts=[
            Fact(
                statement='Численность населения выросла.',
                evidence='По данным исследования рост составил 10%.',
                source_url='https://example.com/facts',
                event_context='Исследование населения'
            )
        ],
        numbers=[
            NumericData(
                value='10%',
                description='Рост численности населения',
                evidence='Статистические данные',
                source_url='https://example.com/numbers'
            )
        ],
        source_urls=['https://example.com']
    )

    prompt = create_report_prompt(
        topic='Исследование населения',
        analyses=[analysis],
        verification=VerificationSummary()
    )

    assert 'Численность населения выросла.' in prompt
    assert 'По данным исследования рост составил 10%.' in prompt
    assert '10%' in prompt
    assert 'Рост численности населения' in prompt
    assert 'https://example.com/facts' in prompt
    assert 'https://example.com/numbers' in prompt


def test_create_report_prompt_contains_verification_details():
    verification = VerificationSummary(
        results=[
            VerificationResult(
                original_statement='Численность населения выросла.',
                status='partially_verified',
                explanation='Найдено частичное подтверждение.',
                evidence=[
                    VerificationEvidence(
                        statement='Рост составил 10%.',
                        evidence='Приведены статистические данные.',
                        source_url='https://example.com/verification',
                        supports_claim=True
                    )
                ],
                supporting_sources=['https://example.com/verification'],
                contradicting_sources=[]
            )
        ],
        total_facts=1,
        partially_verified_count=1
    )

    prompt = create_report_prompt(
        topic='Исследование населения',
        analyses=[],
        verification=verification
    )

    assert 'Численность населения выросла.' in prompt
    assert 'partially_verified' in prompt
    assert 'Найдено частичное подтверждение.' in prompt
    assert 'Рост составил 10%.' in prompt
    assert 'Приведены статистические данные.' in prompt
    assert 'https://example.com/verification' in prompt


def test_create_report_prompt_handles_empty_verification():
    prompt = create_report_prompt(
        topic='Тестовая тема',
        analyses=[],
        verification=VerificationSummary()
    )

    assert 'Результаты проверки достоверности фактов отсутствуют.' in prompt

def test_run_report_agent(monkeypatch):
    import agents.report_agent as report_agent

    expected_report = '# 1. Введение\n\nТестовый отчёт.'
    captured = {}

    def fake_generate_response(prompt, **kwargs):
        captured['prompt'] = prompt
        captured['kwargs'] = kwargs
        return expected_report

    monkeypatch.setattr(
        report_agent,
        'generate_response',
        fake_generate_response
    )

    result = report_agent.run_report_agent(
        topic='Тестовая тема',
        analyses=[],
        verification=VerificationSummary()
    )

    assert result == expected_report
    assert 'Тестовая тема' in captured['prompt']
    assert captured['kwargs'] == {
        'json_mode': False,
        'num_predict': 2500
    }