
from agents.report_agent import create_report_prompt
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary


def test_report_prompt_contains_all_sections():
    prompt = create_report_prompt(
        "Почему трава зелёная?",
        [],
        VerificationSummary()
    )

    for section in [
        "# 1. Введение",
        "# 2. Основные результаты исследования",
        "# 3. Анализ по каждому направлению",
        "# 4. Проверка достоверности фактов",
        "# 5. Ограничения исследования",
        "# 6. Источники",
        "# 7. Заключение"
    ]:
        assert section in prompt


def test_report_prompt_contains_analysis_data():
    analysis = CombineAnalysis(
        summaries=["Хлорофилл связан с зелёной окраской травы."],
        key_points=["Хлорофилл является пигментом."],
        facts=[],
        numbers=[],
        source_urls=["https://example.com/article"],
        relevance_status="relevant"
    )

    prompt = create_report_prompt(
        "Почему трава зелёная?",
        [analysis],
        VerificationSummary()
    )

    assert "Почему трава зелёная?" in prompt
    assert "Хлорофилл связан с зелёной окраской травы." in prompt
    assert "Хлорофилл является пигментом." in prompt
    assert "https://example.com/article" in prompt
    assert "Релевантность: relevant" in prompt


def test_report_prompt_without_verification_results():
    prompt = create_report_prompt(
        "Почему трава зелёная?",
        [],
        VerificationSummary()
    )

    assert "Результаты проверки достоверности фактов отсутствуют." in prompt


def test_report_prompt_contains_report_requirements():
    prompt = create_report_prompt(
        "Почему трава зелёная?",
        [],
        VerificationSummary()
    )

    assert "Используй только предоставленные данные" in prompt
    assert "Не придумывай факты" in prompt
    assert "Не изменяй и не переосмысливай эти статусы" in prompt
    assert "500–700 слов" in prompt
