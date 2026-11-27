def test_extraction_node_skips_existing_documents(monkeypatch):
    from core import workflow

    state = {
        'documents': [
            {'url': 'https://example.com/old'}
        ],
        'search_results': [
            {'url': 'https://example.com/old'},
            {'url': 'https://example.com/new'}
        ]
    }

    def fake_extraction(results):
        return [{'url': item['url']} for item in results]

    monkeypatch.setattr(
        workflow,
        'run_extraction_agent',
        fake_extraction
    )

    result = workflow.extraction_node(state)

    assert len(result['documents']) == 2
    assert result['documents'][1]['url'] == 'https://example.com/new' 
    
def test_analysis_node_processes_only_new_documents(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    state = {
        'documents': [
            {'url': 'https://example.com/old'},
            {'url': 'https://example.com/new'}
        ],
        'analyses': ['previous_analysis'],
        'analyzed_documents': ['https://example.com/old'],
        'plan': SimpleNamespace(subquestions=['question'])
    }

    def fake_analysis(documents, subquestion):
        assert len(documents) == 1
        assert documents[0]['url'] == 'https://example.com/new'
        return 'new_analysis'

    monkeypatch.setattr(
        workflow,
        'run_analysis_agent',
        fake_analysis
    )

    result = workflow.analysis_node(state)

    assert result['analyses'] == [
        'previous_analysis',
        'new_analysis'
    ]
    assert 'https://example.com/new' in result['analyzed_documents']  
    
def test_verification_node_skips_verified_facts(monkeypatch):
    from core import workflow
    from agents.analysis_agent import Fact
    from agents.verification_agent import (
        VerificationResult,
        VerificationSummary
    )

    old_fact = Fact(
        statement='Старый факт',
        evidence='Подтверждение старого факта',
        source_url='https://example.com/old'
    )

    new_fact = Fact(
        statement='Новый факт',
        evidence='Подтверждение нового факта',
        source_url='https://example.com/new'
    )

    previous_result = VerificationResult(
        original_statement='Старый факт',
        status='verified',
        explanation='Факт подтверждён'
    )

    previous_verification = VerificationSummary(
        results=[previous_result],
        total_facts=1,
        verified_count=1
    )

    state = {
        'analyses': [
            type('Analysis', (), {'facts': [old_fact, new_fact]})()
        ],
        'verification': previous_verification
    }

    def fake_verification(facts):
        assert len(facts) == 1
        assert facts[0].statement == 'Новый факт'

        return VerificationSummary(
            results=[
                VerificationResult(
                    original_statement='Новый факт',
                    status='partially_verified',
                    explanation='Факт подтверждён частично'
                )
            ],
            total_facts=1,
            partially_verified_count=1
        )

    monkeypatch.setattr(
        workflow,
        'run_verification_agent',
        fake_verification
    )

    result = workflow.verification_node(state)

    verification = result['verification']

    assert verification.total_facts == 2
    assert verification.verified_count == 1
    assert verification.partially_verified_count == 1
    assert len(verification.results) == 2

def test_should_continue_returns_report_when_complete():
    from core.workflow import should_continue
    from types import SimpleNamespace

    state = {
        'evaluation': SimpleNamespace(is_complete=True),
        'iteration_count': 0
    }

    assert should_continue(state) == 'report'

def test_should_continue_stops_after_max_iterations():
    from core.workflow import should_continue, MAX_ITERATIONS
    from types import SimpleNamespace

    state = {
        'evaluation': SimpleNamespace(is_complete=False),
        'iteration_count': MAX_ITERATIONS
    }

    assert should_continue(state) == 'report'

def test_additional_search_node(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    state = {
        'topic': 'Искусственный интеллект',
        'search_results': [
            {'url': 'https://example.com/old'}
        ],
        'iteration_count': 1,
        'evaluation': SimpleNamespace(
            evaluations=[
                SimpleNamespace(
                    status='insufficient',
                    additional_queries=['новый поисковый запрос']
                ),
                SimpleNamespace(
                    status='sufficient',
                    additional_queries=[]
                )
            ]
        )
    }

    def fake_search(topic, queries):
        assert topic == 'Искусственный интеллект'
        assert queries == ['новый поисковый запрос']

        return [{'url': 'https://example.com/new'}]

    monkeypatch.setattr(
        workflow,
        'run_search_agent',
        fake_search
    )

    result = workflow.additional_search_node(state)

    assert len(result['search_results']) == 2
    assert result['search_results'][1]['url'] == 'https://example.com/new'
    assert result['iteration_count'] == 2

def test_self_correction_node(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    state = {
        'plan': SimpleNamespace(subquestions=['Влияние ИИ на образование']),
        'analyses': ['analysis_result'],
        'verification': 'verification_result'
    }

    expected_evaluation = SimpleNamespace(is_complete=True)

    def fake_evaluate(subquestions, analyses, verification):
        assert subquestions == ['Влияние ИИ на образование']
        assert analyses == ['analysis_result']
        assert verification == 'verification_result'

        return expected_evaluation

    monkeypatch.setattr(
        workflow,
        'evaluate_research',
        fake_evaluate
    )

    result = workflow.self_correction_node(state)

    assert result['evaluation'] is expected_evaluation

def test_report_node(monkeypatch):
    from core import workflow

    state = {
        'topic': 'Влияние ИИ на образование',
        'analyses': ['analysis_result'],
        'verification': 'verification_result'
    }

    expected_report = '# Отчёт исследования'

    def fake_report(topic, analyses, verification):
        assert topic == state['topic']
        assert analyses == state['analyses']
        assert verification == state['verification']

        return expected_report

    monkeypatch.setattr(
        workflow,
        'run_report_agent',
        fake_report
    )

    result = workflow.report_node(state)

    assert result['report'] == expected_report