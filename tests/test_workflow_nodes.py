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

    app = build_workflow()
    graph = app.get_graph()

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
    assert ('correction_search', 'extraction') in edges
    assert ('report', '__end__') in edges

    assert (
        'self_correction',
        'report'
    ) in edges

    assert (
        'self_correction',
        'correction_search'
    ) in edges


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


def test_self_correction_node(monkeypatch):
    from core import workflow
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )
    from types import SimpleNamespace

    expected_evaluation = ResearchEvaluation(
        evaluations=[
            SubquestionEvaluation(
                subquestion='Влияние ИИ на образование',
                status='sufficient',
                explanation='Информации достаточно'
            )
        ],
        is_complete=True
    )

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

    state = {
        'plan': SimpleNamespace(
            subquestions=['Влияние ИИ на образование']
        ),
        'analyses': ['analysis'],
        'verification': 'verification'
    }

    result = workflow.self_correction_node(state)

    assert result == {'evaluation': expected_evaluation}
    assert captured['subquestions'] == [
        'Влияние ИИ на образование'
    ]


def test_correction_search_node(monkeypatch):
    from core import workflow
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    evaluation = ResearchEvaluation(
        evaluations=[
            SubquestionEvaluation(
                subquestion='Риски ИИ',
                status='insufficient',
                explanation='Недостаточно информации',
                additional_queries=['Долгосрочные риски ИИ']
            )
        ],
        is_complete=False
    )

    captured = {}

    def fake_search(topic, queries, include_topic=True):
        captured['topic'] = topic
        captured['queries'] = queries
        captured['include_topic'] = include_topic
        return [{'url': 'https://example.com/new'}]

    monkeypatch.setattr(
        workflow,
        'run_search_agent',
        fake_search
    )

    result = workflow.correction_search_node({
        'topic': 'Искусственный интеллект',
        'evaluation': evaluation,
        'iteration_count': 0
    })
    
    assert captured['include_topic'] is False
    assert captured['topic'] == 'Искусственный интеллект'
    assert captured['queries'] == ['Долгосрочные риски ИИ']
    assert result['search_results'] == [
        {'url': 'https://example.com/new'}
    ]
    assert result['iteration_count'] == 1


def test_correction_search_node_removes_duplicate_queries(monkeypatch):
    from core import workflow
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    evaluation = ResearchEvaluation(
        evaluations=[
            SubquestionEvaluation(
                subquestion='Вопрос 1',
                status='insufficient',
                explanation='Недостаточно информации',
                additional_queries=['Запрос 1', 'Запрос 2']
            ),
            SubquestionEvaluation(
                subquestion='Вопрос 2',
                status='insufficient',
                explanation='Недостаточно информации',
                additional_queries=['Запрос 1']
            )
        ],
        is_complete=False
    )

    captured = {}

    def fake_search(topic, queries, include_topic=True):
        captured['queries'] = queries
        captured['include_topic'] = include_topic
        return []

    monkeypatch.setattr(
        workflow,
        'run_search_agent',
        fake_search
    )

    workflow.correction_search_node({
        'topic': 'Тема',
        'evaluation': evaluation,
        'iteration_count': 0
    })

    assert captured['include_topic'] is False
    assert captured['queries'] == ['Запрос 1', 'Запрос 2']


def test_route_after_correction_returns_report_when_complete():
    from core.workflow import route_after_correction
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    state = {
        'evaluation': ResearchEvaluation(
            evaluations=[
                SubquestionEvaluation(
                    subquestion='Вопрос',
                    status='sufficient',
                    explanation='Достаточно'
                )
            ],
            is_complete=True
        ),
        'iteration_count': 0
    }

    assert route_after_correction(state) == 'report'


def test_route_after_correction_returns_search_when_incomplete():
    from core.workflow import route_after_correction
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    state = {
        'evaluation': ResearchEvaluation(
            evaluations=[
                SubquestionEvaluation(
                    subquestion='Вопрос',
                    status='insufficient',
                    explanation='Недостаточно',
                    additional_queries=['Дополнительный запрос']
                )
            ],
            is_complete=False
        ),
        'iteration_count': 0
    }

    assert route_after_correction(state) == 'correction_search'


def test_route_after_correction_stops_at_iteration_limit():
    from core.workflow import (
        route_after_correction,
        MAX_CORRECTION_ITERATIONS
    )
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    state = {
        'evaluation': ResearchEvaluation(
            evaluations=[
                SubquestionEvaluation(
                    subquestion='Вопрос',
                    status='insufficient',
                    explanation='Недостаточно',
                    additional_queries=['Дополнительный запрос']
                )
            ],
            is_complete=False
        ),
        'iteration_count': MAX_CORRECTION_ITERATIONS
    }

    assert route_after_correction(state) == 'report'


def test_route_after_correction_stops_without_additional_queries():
    from core.workflow import route_after_correction
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    state = {
        'evaluation': ResearchEvaluation(
            evaluations=[
                SubquestionEvaluation(
                    subquestion='Вопрос',
                    status='insufficient',
                    explanation='Недостаточно',
                    additional_queries=[]
                )
            ],
            is_complete=False
        ),
        'iteration_count': 0
    }

    assert route_after_correction(state) == 'report'


def test_build_workflow_runs_correction_cycle(monkeypatch):
    from types import SimpleNamespace
    from core import workflow
    from core.state import create_initial_state
    from agents.analysis_agent import Fact
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )
    from agents.verification_agent import (
        VerificationResult,
        VerificationSummary
    )

    search_calls = []
    extraction_calls = []
    analysis_calls = []
    verification_calls = []
    evaluation_calls = []

    def fake_planner(topic):
        return SimpleNamespace(
            subquestions=['Влияние ИИ на образование']
        )

    def fake_search(topic, subquestions, include_topic=True):
        search_calls.append(include_topic)
        number = len(search_calls)
        return [{
            'url': f'https://example.com/article{number}'
        }]

    def fake_extraction(results):
        extraction_calls.append(results)
        return [
            {
                'url': item['url'],
                'text': f'Текст документа {item["url"]}'
            }
            for item in results
        ]

    def fake_analysis(documents, subquestions):
        analysis_calls.extend(
            document['url'] for document in documents
        )
        url = documents[0]['url']
        return SimpleNamespace(
            facts=[
                Fact(
                    statement=f'Факт из {url}',
                    evidence=f'Подтверждение факта из {url}',
                    source_url=url
                )
            ]
        )

    def fake_verification(facts):
        verification_calls.extend(
            fact.statement for fact in facts
        )
        return VerificationSummary(
            results=[
                VerificationResult(
                    original_statement=fact.statement,
                    status='verified',
                    explanation='Факт подтверждён'
                )
                for fact in facts
            ],
            total_facts=len(facts),
            verified_count=len(facts)
        )

    def fake_evaluation(subquestions, analyses, verification):
        evaluation_calls.append(len(analyses))

        if len(evaluation_calls) == 1:
            return ResearchEvaluation(
                evaluations=[
                    SubquestionEvaluation(
                        subquestion=subquestions[0],
                        status='insufficient',
                        explanation='Нужна дополнительная информация',
                        additional_queries=['Дополнительный запрос']
                    )
                ],
                is_complete=False
            )

        return ResearchEvaluation(
            evaluations=[
                SubquestionEvaluation(
                    subquestion=subquestions[0],
                    status='sufficient',
                    explanation='Информации достаточно'
                )
            ],
            is_complete=True
        )

    def fake_report(topic, analyses, verification):
        return '# Итоговый отчёт'

    monkeypatch.setattr(workflow, 'create_research_plan', fake_planner)
    monkeypatch.setattr(workflow, 'run_search_agent', fake_search)
    monkeypatch.setattr(workflow, 'run_extraction_agent', fake_extraction)
    monkeypatch.setattr(workflow, 'run_analysis_agent', fake_analysis)
    monkeypatch.setattr(workflow, 'run_verification_agent', fake_verification)
    monkeypatch.setattr(workflow, 'evaluate_research', fake_evaluation)
    monkeypatch.setattr(workflow, 'run_report_agent', fake_report)

    app = workflow.build_workflow()
    result = app.invoke(create_initial_state('Искусственный интеллект'))

    assert search_calls == [True, False]
    assert len(extraction_calls) == 2
    assert analysis_calls == [
        'https://example.com/article1',
        'https://example.com/article2'
    ]
    assert verification_calls == [
        'Факт из https://example.com/article1',
        'Факт из https://example.com/article2'
    ]
    assert evaluation_calls == [1, 2]

    assert result['iteration_count'] == 1
    assert len(result['documents']) == 2
    assert len(result['analyses']) == 2
    assert result['verification'].total_facts == 2
    assert result['verification'].verified_count == 2
    assert result['report'] == '# Итоговый отчёт'

def test_self_correction_node(monkeypatch):
    from core import workflow
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )
    from types import SimpleNamespace

    expected_evaluation = ResearchEvaluation(
        evaluations=[
            SubquestionEvaluation(
                subquestion='Влияние ИИ',
                status='sufficient',
                explanation='Информации достаточно'
            )
        ],
        is_complete=True
    )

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

    state = {
        'plan': SimpleNamespace(subquestions=['Влияние ИИ']),
        'analyses': ['Результаты анализа'],
        'verification': 'Результаты проверки'
    }

    result = workflow.self_correction_node(state)

    assert captured['subquestions'] == ['Влияние ИИ']
    assert captured['analyses'] == ['Результаты анализа']
    assert captured['verification'] == 'Результаты проверки'
    assert result['evaluation'] == expected_evaluation

def test_correction_search_node(monkeypatch):
    from core import workflow
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    evaluation = ResearchEvaluation(
        evaluations=[
            SubquestionEvaluation(
                subquestion='Первый вопрос',
                status='insufficient',
                explanation='Не хватает данных',
                additional_queries=['Дополнительный поиск', 'Общий запрос']
            ),
            SubquestionEvaluation(
                subquestion='Второй вопрос',
                status='insufficient',
                explanation='Не хватает данных',
                additional_queries=['Общий запрос']
            ),
            SubquestionEvaluation(
                subquestion='Третий вопрос',
                status='sufficient',
                explanation='Данных достаточно',
                additional_queries=['Лишний запрос']
            )
        ],
        is_complete=False
    )

    expected_results = [{'url': 'https://example.com/new'}]
    captured = {}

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

    state = {
        'topic': 'Искусственный интеллект',
        'evaluation': evaluation,
        'iteration_count': 0
    }

    result = workflow.correction_search_node(state)

    assert captured['topic'] == 'Искусственный интеллект'
    assert captured['queries'] == [
        'Дополнительный поиск',
        'Общий запрос'
    ]
    assert captured['include_topic'] is False
    assert result['search_results'] == expected_results
    assert result['iteration_count'] == 1

def test_route_after_correction(monkeypatch):
    from core import workflow
    from agents.self_correction_agent import (
        ResearchEvaluation,
        SubquestionEvaluation
    )

    evaluation = ResearchEvaluation(
        evaluations=[
            SubquestionEvaluation(
                subquestion='Влияние ИИ',
                status='insufficient',
                explanation='Не хватает данных',
                additional_queries=['Дополнительный запрос']
            )
        ],
        is_complete=False
    )

    state = {
        'evaluation': evaluation,
        'iteration_count': 0
    }

    assert workflow.route_after_correction(state) == 'correction_search'

    state['iteration_count'] = workflow.MAX_CORRECTION_ITERATIONS

    assert workflow.route_after_correction(state) == 'report'

    evaluation.is_complete = True
    state['iteration_count'] = 0

    assert workflow.route_after_correction(state) == 'report'