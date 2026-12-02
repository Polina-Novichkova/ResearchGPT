from agents.report_agent import create_report_prompt
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary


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