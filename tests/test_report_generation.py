from agents.report_agent import run_report_agent, create_report_prompt
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary


def test_report_generation():
    topic = "Почему трава зелёная?"
    analysis = CombineAnalysis(
        summaries=[
            "Зелёный цвет травы связан с наличием хлорофилла."
        ],
        key_points=[
            "Хлорофилл является основным пигментом, связанным с зелёной окраской."
        ],
        facts=[],
        numbers=[],
        source_urls=[
            "https://science.mail.ru/articles/5941-pochemu-trava-zelenaya"
        ],
        relevance_status="relevant"
    )

    analyses = [analysis]
    verification = VerificationSummary()
    prompt = create_report_prompt(topic, analyses, verification)

    print("Длина промпта:", len(prompt), "символов")
    
    report = run_report_agent(
        topic="Почему трава зелёная?",
        analyses=[analysis],
        verification=verification
    )

    print("\nСГЕНЕРИРОВАННЫЙ ОТЧЁТ:\n")
    print(report)

    assert report.lstrip().startswith("# 1. Введение")
    assert "# 7. Заключение" in report
    assert report.rstrip().endswith((".", "!", "?"))
    assert "<think>" not in report
    assert "</think>" not in report