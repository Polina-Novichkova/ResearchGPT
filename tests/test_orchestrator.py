from core.orchestrator import run_research


def test_run_research():
    result = run_research(
        "Влияние искусственного интеллекта на образование"
    )

    assert result['report']
    assert isinstance(result['report'], str)