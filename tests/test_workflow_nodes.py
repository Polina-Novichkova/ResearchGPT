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

        return SimpleNamespace(
            processed_urls=['https://example.com/new']
        )

    monkeypatch.setattr(
        workflow,
        'run_analysis_agent',
        fake_analysis
    )

    result = workflow.analysis_node(state)

    assert result['analyses'][-1].processed_urls == [
        'https://example.com/new'
    ]

    assert 'https://example.com/new' in result['analyzed_documents']
    assert 'https://example.com/old' in result['analyzed_documents']
        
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

def test_planner_node(monkeypatch):
    from core import workflow

    expected_plan = 'research_plan'
    captured_topics = []

    def fake_planner(topic):
        captured_topics.append(topic)
        return expected_plan

    monkeypatch.setattr(
        workflow,
        'create_research_plan',
        fake_planner
    )

    result = workflow.planner_node({
        'topic': 'Искусственный интеллект'
    })

    assert captured_topics == ['Искусственный интеллект']
    assert result == {'plan': expected_plan}

def test_search_node(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    captured_data = {}

    expected_results = [
        {'url': 'https://example.com/article'}
    ]

    def fake_search(topic, subquestions):
        captured_data['topic'] = topic
        captured_data['subquestions'] = subquestions
        return expected_results

    monkeypatch.setattr(
        workflow,
        'run_search_agent',
        fake_search
    )

    state = {
        'topic': 'Искусственный интеллект',
        'plan': SimpleNamespace(
            subquestions=['ИИ в образовании', 'Риски ИИ']
        )
    }

    result = workflow.search_node(state)

    assert captured_data['topic'] == 'Искусственный интеллект'
    assert captured_data['subquestions'] == [
        'ИИ в образовании',
        'Риски ИИ'
    ]
    assert result == {'search_results': expected_results}

def test_extraction_node_returns_empty_when_no_new_results(monkeypatch):
    from core import workflow

    state = {
        'documents': [
            {'url': 'https://example.com/article'}
        ],
        'search_results': [
            {'url': 'https://example.com/article'}
        ]
    }

    def fake_extraction(results):
        raise AssertionError('Extraction agent should not be called')

    monkeypatch.setattr(
        workflow,
        'run_extraction_agent',
        fake_extraction
    )

    result = workflow.extraction_node(state)

    assert result == {}

def test_analysis_node_returns_empty_when_no_new_documents(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    state = {
        'documents': [
            {'url': 'https://example.com/article'}
        ],
        'analyses': ['previous_analysis'],
        'analyzed_documents': [
            'https://example.com/article'
        ],
        'plan': SimpleNamespace(subquestions=['question'])
    }

    def fake_analysis(documents, subquestions):
        raise AssertionError('Analysis agent should not be called')

    monkeypatch.setattr(
        workflow,
        'run_analysis_agent',
        fake_analysis
    )

    result = workflow.analysis_node(state)

    assert result == {}

def test_verification_node_skips_agent_when_no_new_facts(monkeypatch):
    from core import workflow
    from agents.verification_agent import (
        VerificationResult,
        VerificationSummary
    )

    previous_result = VerificationResult(
        original_statement='Проверенный факт',
        status='verified',
        explanation='Факт подтверждён'
    )

    state = {
        'analyses': [
            type(
                'Analysis',
                (),
                {
                    'facts': [
                        type(
                            'Fact',
                            (),
                            {'statement': 'Проверенный факт'}
                        )()
                    ]
                }
            )()
        ],
        'verification': VerificationSummary(
            results=[previous_result],
            total_facts=1,
            verified_count=1
        )
    }

    def fake_verification(facts):
        raise AssertionError('Verification agent should not be called')

    monkeypatch.setattr(
        workflow,
        'run_verification_agent',
        fake_verification
    )

    result = workflow.verification_node(state)

    assert result['verification'].total_facts == 1
    assert result['verification'].verified_count == 1
    assert len(result['verification'].results) == 1



def test_build_workflow():
    from core.workflow import build_workflow

    graph = build_workflow().get_graph()
    node_names = set(graph.nodes.keys())

    assert {
        '__start__',
        'planner',
        'search',
        'extraction',
        'analysis',
        'verification',
        'self_correction',
        'correction_search',
        'report',
        '__end__'
    }.issubset(node_names)

    edges = {
        (edge.source, edge.target)
        for edge in graph.edges
    }

    assert ('__start__', 'planner') in edges
    assert ('planner', 'search') in edges
    assert ('search', 'extraction') in edges
    assert ('extraction', 'analysis') in edges
    assert ('analysis', 'verification') in edges
    assert ('verification', 'self_correction') in edges
    assert ('self_correction', 'report') in edges
    assert ('self_correction', 'correction_search') in edges
    assert ('correction_search', 'extraction') in edges
    assert ('report', '__end__') in edges


def test_self_correction_node(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    state = {
        'plan': SimpleNamespace(subquestions=['Вопрос 1']),
        'analyses': ['analysis'],
        'verification': 'verification'
    }

    expected_evaluation = SimpleNamespace(is_complete=True)
    captured = {}

    def fake_evaluate(subquestions, analyses, verification):
        captured['subquestions'] = subquestions
        captured['analyses'] = analyses
        captured['verification'] = verification
        return expected_evaluation

    monkeypatch.setattr(
        workflow,
        'evaluate_research',
        fake_evaluate
    )

    result = workflow.self_correction_node(state)

    assert captured['subquestions'] == ['Вопрос 1']
    assert captured['analyses'] == ['analysis']
    assert captured['verification'] == 'verification'
    assert result == {'evaluation': expected_evaluation}


def test_correction_search_node(monkeypatch):
    from core import workflow
    from types import SimpleNamespace

    state = {
        'topic': 'Тема исследования',
        'evaluation': SimpleNamespace(
            evaluations=[
                SimpleNamespace(
                    status='sufficient',
                    additional_queries=[]
                ),
                SimpleNamespace(
                    status='insufficient',
                    additional_queries=['Дополнительный запрос 1']
                ),
                SimpleNamespace(
                    status='insufficient',
                    additional_queries=[
                        'Дополнительный запрос 1',
                        'Дополнительный запрос 2'
                    ]
                )
            ]
        ),
        'iteration_count': 0
    }

    captured = {}

    expected_results = [{'url': 'https://example.com/new'}]

    def fake_search(topic, queries, include_topic=True):
        captured['topic'] = topic
        captured['queries'] = queries
        captured['include_topic'] = include_topic
        return expected_results

    monkeypatch.setattr(
        workflow,
        'run_search_agent',
        fake_search
    )

    result = workflow.correction_search_node(state)

    assert captured['topic'] == 'Тема исследования'
    assert captured['queries'] == [
        'Дополнительный запрос 1',
        'Дополнительный запрос 2'
    ]
    assert captured['include_topic'] is False
    assert result == {
        'search_results': expected_results,
        'iteration_count': 1
    }


def test_route_after_self_correction():
    from core.workflow import route_after_self_correction
    from types import SimpleNamespace

    complete_state = {
        'evaluation': SimpleNamespace(is_complete=True),
        'iteration_count': 0
    }

    incomplete_state = {
        'evaluation': SimpleNamespace(is_complete=False),
        'iteration_count': 0
    }

    max_iterations_state = {
        'evaluation': SimpleNamespace(is_complete=False),
        'iteration_count': 2
    }

    assert route_after_self_correction(complete_state) == 'report'
    assert route_after_self_correction(incomplete_state) == 'correction_search'
    assert route_after_self_correction(max_iterations_state) == 'report'



def test_planner_node_propagates_error(monkeypatch):
    from core import workflow

    def fake_planner(topic):
        raise ValueError('Ошибка создания плана')

    monkeypatch.setattr(
        workflow,
        'create_research_plan',
        fake_planner
    )

    import pytest

    with pytest.raises(ValueError, match='Ошибка создания плана'):
        workflow.planner_node({
            'topic': 'Искусственный интеллект'
        })
