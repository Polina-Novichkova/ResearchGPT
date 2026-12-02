import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.report_agent import create_report_prompt
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary


def test_prompt_size():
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

    prompt = create_report_prompt(
        topic=topic,
        analyses=[analysis],
        verification=VerificationSummary()
    )

    print("\nРазмер промпта:", len(prompt), "символов")
    print("Количество слов:", len(prompt.split()))


if __name__ == "__main__":
    test_prompt_size()
